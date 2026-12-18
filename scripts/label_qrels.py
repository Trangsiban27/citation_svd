"""Local-only blind qrels interface; the DOI mapping is never mounted here."""

from __future__ import annotations

import argparse
import csv
import json
import os
import tempfile
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


LABELS = {"0", "1", "2", "U"}
ANNOTATOR = "Trangsiban27"
PROTOCOL = "QREL-ONE-HUMAN-AUDIT-v1.2"
JUDGMENT_FIELDS = [
    "blind_item_id", "rel_rater1", "rel_rater2", "rel_final", "annotated_by",
    "annotated_at", "qrels_protocol_version", "evidence_source",
]
CHANGE_FIELDS = [
    "change_event_id", "blind_item_id", "field_changed", "old_value", "new_value",
    "change_reason", "evidence_source", "changed_by", "changed_at",
]


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source, strict=True))


def write_csv_atomic(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="", dir=path.parent, delete=False
    )
    try:
        with handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        os.replace(handle.name, path)
    except Exception:
        try:
            os.unlink(handle.name)
        except FileNotFoundError:
            pass
        raise


def append_csv(path: Path, row: dict[str, Any], fields: list[str]) -> None:
    existed = path.exists()
    with path.open("a", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields, lineterminator="\n")
        if not existed or path.stat().st_size == 0:
            writer.writeheader()
        writer.writerow(row)


class QrelsHandler(BaseHTTPRequestHandler):
    data_dir: Path
    screen_name: str = "blind_screen_development.csv"

    def log_message(self, fmt: str, *args: Any) -> None:
        print("qrels-ui:", fmt % args)

    def send_json(self, status: int, data: Any) -> None:
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/":
            payload = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)
            return
        if path == "/api/items":
            sheet = read_csv(self.data_dir / self.screen_name)
            judgments = {row["blind_item_id"]: row for row in read_csv(self.data_dir / "owner_judgments.csv")}
            items = []
            for item in sheet:
                judgment = judgments.get(item["blind_item_id"], {})
                items.append(
                    {
                        "blind_item_id": item["blind_item_id"],
                        "query_text": item["query_text"],
                        "information_need": item["information_need"],
                        "title_clean": item["title_clean"],
                        "rel_final": judgment.get("rel_final", ""),
                    }
                )
            self.send_json(200, {"items": items, "protocol": PROTOCOL})
            return
        if path == "/api/status":
            sheet = read_csv(self.data_dir / self.screen_name)
            labels = read_csv(self.data_dir / "owner_judgments.csv")
            count = sum(bool(row.get("rel_final")) for row in labels)
            self.send_json(200, {"total": len(sheet), "labeled": count})
            return
        self.send_json(404, {"error": "not_found"})

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/label":
            self.send_json(404, {"error": "not_found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 100_000:
                raise ValueError("Kích thước yêu cầu không hợp lệ.")
            payload = json.loads(self.rfile.read(length))
            blind_id = str(payload.get("blind_item_id", ""))
            label = str(payload.get("label", ""))
            reason = str(payload.get("change_reason", "")).strip()
            screen = read_csv(self.data_dir / self.screen_name)
            if blind_id not in {row["blind_item_id"] for row in screen}:
                raise ValueError("blind_item_id không tồn tại.")
            if label not in LABELS:
                raise ValueError("Nhãn phải là 0, 1, 2 hoặc U.")

            judgments_path = self.data_dir / "owner_judgments.csv"
            judgments = read_csv(judgments_path)
            by_id = {row["blind_item_id"]: row for row in judgments}
            now = datetime.now(timezone.utc).isoformat()
            existing = by_id.get(blind_id)
            if existing is None:
                current = {
                    "blind_item_id": blind_id,
                    "rel_rater1": label,
                    "rel_rater2": "",
                    "rel_final": label,
                    "annotated_by": ANNOTATOR,
                    "annotated_at": now,
                    "qrels_protocol_version": PROTOCOL,
                    "evidence_source": "title_clean",
                }
            else:
                old_value = existing["rel_final"]
                if label == old_value:
                    self.send_json(200, {"saved": True, "blind_item_id": blind_id, "rel_final": label, "rel_rater2": ""})
                    return
                if label != old_value:
                    if not reason:
                        raise ValueError("Khi sửa rel_final, cần ghi lý do thay đổi.")
                    append_csv(
                        self.data_dir / "owner_change_log_blinded.csv",
                        {
                            "change_event_id": f"CHG-{uuid.uuid4().hex}",
                            "blind_item_id": blind_id,
                            "field_changed": "rel_final",
                            "old_value": old_value,
                            "new_value": label,
                            "change_reason": reason,
                            "evidence_source": "title_clean",
                            "changed_by": ANNOTATOR,
                            "changed_at": now,
                        },
                        CHANGE_FIELDS,
                    )
                current = {
                    **existing,
                    "rel_rater1": existing["rel_rater1"],
                    "rel_rater2": "",
                    "rel_final": label,
                    "annotated_by": ANNOTATOR,
                    "annotated_at": now,
                    "qrels_protocol_version": PROTOCOL,
                    "evidence_source": "title_clean",
                }
            by_id[blind_id] = current
            write_csv_atomic(judgments_path, list(by_id.values()), JUDGMENT_FIELDS)
            self.send_json(200, {"saved": True, "blind_item_id": blind_id, "rel_final": label, "rel_rater2": ""})
        except (ValueError, json.JSONDecodeError) as error:
            self.send_json(400, {"error": str(error)})
        except Exception:
            self.send_json(500, {"error": "Không lưu được nhãn; dữ liệu trước đó được giữ nguyên."})


HTML = r"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Chấm mù nhãn relevance</title>
<style>
body{font:16px system-ui,sans-serif;max-width:900px;margin:2rem auto;padding:0 1rem;color:#17202a;background:#f7f8fa}
main{background:white;border:1px solid #d5d9de;border-radius:10px;padding:1.25rem}
.meta{color:#4c5967}.title{font-size:1.25rem;line-height:1.5;border-left:4px solid #4b6bfb;padding:.75rem 1rem;background:#f7f8ff}
.need{padding:.7rem 0}.choices{display:flex;gap:1.5rem;flex-wrap:wrap;margin:1rem 0}.choices label{padding:.45rem .7rem;border:1px solid #ccd2d8;border-radius:7px}
textarea{width:100%;min-height:70px;box-sizing:border-box}button{padding:.6rem 1rem;margin:.35rem;cursor:pointer}#message{min-height:1.4rem;color:#12663a}.bar{display:flex;justify-content:space-between;align-items:center;margin-bottom:1rem}
</style></head>
<body><main><h1>Chấm mù nhãn relevance</h1>
<p>Chỉ dựa vào query, nhu cầu thông tin và title. Không tìm DOI hoặc nguồn ngoài; không có thứ hạng hay tên hệ thống trong màn hình.</p>
<p>Dịch title là tùy chọn. Khi bấm nút, chỉ title đang xem được gửi tới MyMemory. MyMemory cho biết họ lưu segment đã gửi dài hạn và có thể chia sẻ dữ liệu với đối tác dịch máy theo <a href="https://mymemory.translated.net/terms-and-conditions" target="_blank" rel="noopener noreferrer">điều khoản dịch vụ</a>. Hạn mức ẩn danh hiện tại là 5.000 ký tự/ngày; tối đa 500 byte/title. Bản dịch chỉ hỗ trợ đọc; title gốc vẫn là căn cứ.</p>
<div class="bar"><button id="prev">Trước</button><span id="progress"></span><button id="next">Tiếp</button></div>
<section><p class="meta" id="blind"></p><h2>Nhu cầu thông tin</h2><div id="need" class="need"></div><h2>Query</h2><div id="query" class="need"></div><h2>Title gốc</h2><div id="title" class="title"></div><button id="translate-title" type="button">Dịch title sang tiếng Việt</button><p id="translated-title" class="need" aria-live="polite"></p><p id="translation-message" role="status"></p>
<h2>Nhãn relevance</h2><div class="choices" id="choices"></div>
<div id="change-wrap" hidden><label for="change"><strong>Lý do đổi rel_final</strong> (bắt buộc nếu đổi nhãn đã lưu)</label><textarea id="change"></textarea></div>
<button id="save">Lưu nhãn</button><button id="save-next">Lưu và sang dòng tiếp</button><p id="message" role="status"></p></section>
</main><script>
let items=[],index=0; const ids=['0','1','2','U'];
const $=id=>document.getElementById(id);
function selected(){const x=document.querySelector('input[name="label"]:checked');return x?x.value:''}
function clearMessage(){ $('message').textContent=''; }
function render(){if(!items.length)return; const x=items[index]; $('progress').textContent=`${index+1} / ${items.length}`; $('blind').textContent=x.blind_item_id; $('need').textContent=x.information_need; $('query').textContent=x.query_text; $('title').textContent=x.title_clean; $('change').value=''; $('change-wrap').hidden=true;$('translation-message').textContent='';
let savedTranslation='';try{savedTranslation=localStorage.getItem('g7-title-vi:'+x.blind_item_id)||''}catch{} $('translated-title').textContent=savedTranslation?'Bản dịch tham khảo: '+savedTranslation:'';
const root=$('choices');root.replaceChildren(); for(const value of ids){const label=document.createElement('label');const radio=document.createElement('input');radio.type='radio';radio.name='label';radio.value=value;radio.checked=x.rel_final===value;radio.addEventListener('change',()=>{ $('change-wrap').hidden=!(x.rel_final&&x.rel_final!==selected());});label.append(radio,document.createTextNode(' '+value));root.append(label)} clearMessage(); }
async function save(){const x=items[index],label=selected();if(!label){$('message').textContent='Chọn một nhãn 0, 1, 2 hoặc U.';return false}const changed=x.rel_final&&x.rel_final!==label,reason=$('change').value.trim();if(changed&&!reason){$('message').textContent='Ghi lý do đổi rel_final.';return false}
const response=await fetch('/api/label',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({blind_item_id:x.blind_item_id,label,change_reason:reason})});const result=await response.json();if(!response.ok){$('message').textContent=result.error||'Không lưu được.';return false}x.rel_final=label;$('message').textContent='Đã lưu nhãn.';return true}
async function translateTitle(){const x=items[index],button=$('translate-title'),cacheKey='g7-title-vi:'+x.blind_item_id,bytes=new TextEncoder().encode(x.title_clean).length;let cached='';try{cached=localStorage.getItem(cacheKey)||''}catch{}if(cached){$('translated-title').textContent='Bản dịch tham khảo: '+cached;$('translation-message').textContent='Bản dịch chỉ hỗ trợ đọc; title gốc vẫn là căn cứ.';return}if(bytes>500){$('translation-message').textContent='Title dài hơn giới hạn của dịch vụ.';return}button.disabled=true;$('translation-message').textContent='Đang dịch…';try{const params=new URLSearchParams({q:x.title_clean,langpair:'en|vi',mt:'1'});const response=await fetch('https://api.mymemory.translated.net/get?'+params.toString());const data=await response.json();if(!response.ok||Number(data.responseStatus)!==200)throw new Error(data.responseDetails||'Dịch vụ không trả được bản dịch.');const raw=String(data.responseData.translatedText||'').trim();const translated=new DOMParser().parseFromString(raw,'text/html').documentElement.textContent.trim();if(!translated)throw new Error('Bản dịch trống.');$('translated-title').textContent='Bản dịch tham khảo: '+translated;try{localStorage.setItem(cacheKey,translated)}catch{}$('translation-message').textContent='Bản dịch chỉ hỗ trợ đọc; title gốc vẫn là căn cứ.'}catch(e){$('translation-message').textContent='Không dịch được: '+(e.message||'lỗi dịch vụ')}finally{button.disabled=false}}
$('prev').onclick=()=>{index=Math.max(0,index-1);render()};$('next').onclick=()=>{index=Math.min(items.length-1,index+1);render()};$('save').onclick=()=>save();$('save-next').onclick=async()=>{if(await save()){index=Math.min(items.length-1,index+1);render()}};
$('translate-title').onclick=translateTitle;
fetch('/api/items').then(r=>r.json()).then(data=>{items=data.items;render()}).catch(()=>{$('message').textContent='Không tải được biểu mẫu.'});
</script></body></html>"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("/data/annotation"))
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--screen-name", default="blind_screen_development.csv")
    args = parser.parse_args()
    if Path(args.screen_name).name != args.screen_name:
        raise ValueError("screen-name chỉ được là tên file trong data-dir.")
    if not (args.data_dir / args.screen_name).is_file():
        raise FileNotFoundError(f"Thiếu {args.screen_name}; hãy chạy export script trước.")
    QrelsHandler.data_dir = args.data_dir
    QrelsHandler.screen_name = args.screen_name
    server = ThreadingHTTPServer((args.host, args.port), QrelsHandler)
    print(f"Blind qrels UI listening on {args.host}:{args.port}; mapping is not mounted.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
