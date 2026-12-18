"""Giao diện local giúp chủ dự án tự gán nhãn từng mẫu title."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, urlsplit


LABEL_FILE = Path("/data/processed/parser_gold_style0_v1/nhan_tap_chinh.csv")
PAGE = Path(__file__).with_name("label_parser_gold.html")
COLUMNS = ("ma_mau", "chuoi_trich_dan", "loai_nhan", "tieu_de", "ghi_chu")
VALID_LABELS = {"title_text", "not_present", "unrecoverable"}
LOCK = Lock()


def read_labels() -> tuple[list[dict[str, str]], str]:
    """Đọc tệp nhãn, giữ cả những thay đổi đã có và tạo mã phiên bản."""
    content = LABEL_FILE.read_bytes()
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
    if tuple(reader.fieldnames or ()) != COLUMNS:
        raise ValueError("Các cột trong tệp nhãn đã thay đổi.")
    rows = list(reader)
    if not rows or len({row["ma_mau"] for row in rows}) != len(rows):
        raise ValueError("Tệp nhãn rỗng hoặc có mã mẫu trùng.")
    return rows, hashlib.sha256(content).hexdigest()


def save_label(payload: dict[str, str]) -> dict[str, int]:
    """Chỉ lưu nhãn do người dùng cung cấp; từ chối phiên bản tệp đã cũ."""
    label = payload.get("label")
    title = payload.get("title", "")
    note = payload.get("note", "")
    sample_id = payload.get("sample_id")
    version = payload.get("version")
    if not all(isinstance(x, str) for x in (label, title, note, sample_id, version)):
        raise ValueError("Thông tin nhập không hợp lệ.")
    if label not in VALID_LABELS or len(title) > 8000 or len(note) > 8000:
        raise ValueError("Lựa chọn hoặc nội dung không hợp lệ.")
    if label == "title_text" and not title.strip():
        raise ValueError("Hãy điền tên bài viết trước khi lưu.")
    if label != "title_text" and title.strip():
        raise ValueError("Hãy xóa ô tên bài viết nếu bạn chọn không có hoặc chưa chắc.")
    with LOCK:
        rows, current_version = read_labels()
        if version != current_version:
            raise RuntimeError("Tệp đã thay đổi ở nơi khác. Hãy tải lại trang trước khi lưu.")
        matches = [row for row in rows if row["ma_mau"] == sample_id]
        if len(matches) != 1:
            raise ValueError("Không tìm thấy mẫu cần lưu.")
        matches[0].update(loai_nhan=label, tieu_de=title, ghi_chu=note)
        fd, temp_name = tempfile.mkstemp(prefix=".nhan_", suffix=".tmp", dir=LABEL_FILE.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8-sig", newline="") as output:
                writer = csv.DictWriter(output, fieldnames=COLUMNS, lineterminator="\r\n")
                writer.writeheader()
                writer.writerows(rows)
                output.flush()
                os.fsync(output.fileno())
            os.replace(temp_name, LABEL_FILE)
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)
    return {"completed": sum(bool(row["loai_nhan"].strip()) for row in rows), "total": len(rows)}


class Handler(BaseHTTPRequestHandler):
    """Chỉ phục vụ giao diện và tệp nhãn tập chỉnh trên localhost."""

    def log_message(self, format: str, *args: object) -> None:
        """Không ghi nội dung dữ liệu hoặc thao tác nhãn vào log."""

    def send_data(self, code: int, data: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, code: int, data: object) -> None:
        self.send_data(code, json.dumps(data, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def host_allowed(self) -> bool:
        return self.headers.get("Host") == "127.0.0.1:8765"

    def do_GET(self) -> None:
        if not self.host_allowed():
            self.send_error(403)
            return
        url = urlsplit(self.path)
        if url.path == "/":
            self.send_data(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            return
        if url.path != "/api/sample":
            self.send_error(404)
            return
        try:
            with LOCK:
                rows, version = read_labels()
            requested = parse_qs(url.query).get("index", [""])[0]
            index = int(requested) if requested else next(
                (i for i, row in enumerate(rows) if not row["loai_nhan"].strip()), 0
            )
            if not 0 <= index < len(rows):
                raise ValueError("Không có mẫu này.")
            row = rows[index]
            self.send_json(200, {"index": index, "total": len(rows), "version": version,
                                  "completed": sum(bool(r["loai_nhan"].strip()) for r in rows),
                                  "sample": row})
        except (OSError, ValueError, csv.Error):
            self.send_json(400, {"error": "Không đọc được tệp nhãn. Hãy kiểm tra tên cột và định dạng CSV."})

    def do_POST(self) -> None:
        if (not self.host_allowed() or self.path != "/api/save"
                or self.headers.get("Origin") != "http://127.0.0.1:8765"
                or self.headers.get_content_type() != "application/json"):
            self.send_error(403)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 50000:
                raise ValueError("Dữ liệu gửi lên không hợp lệ.")
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError("Dữ liệu gửi lên không hợp lệ.")
            self.send_json(200, save_label(payload))
        except RuntimeError as error:
            self.send_json(409, {"error": str(error)})
        except (ValueError, OSError, csv.Error) as error:
            self.send_json(400, {"error": str(error)})


if __name__ == "__main__":
    read_labels()
    print("Mở http://127.0.0.1:8765 để gán nhãn.", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8765), Handler).serve_forever()
