"""Chuẩn bị mẫu style 0 để người dùng gán nhãn mù, tách theo DOI."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from audit_titles import normalize_doi


REPO = Path(__file__).resolve().parents[1]
STATUSES = ("missing_or_failed", "recovered", "parse_ok")
SEED = 42
PER_STATUS_SPLIT = 25


def sha256(path: Path) -> str:
    """Tính hash tệp theo luồng để ghi dấu nguồn tạo mẫu."""
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.output_dir.exists():
        raise SystemExit("Thư mục đầu ra đã tồn tại; chọn thư mục mới để tránh ghi đè nhãn.")

    groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    counts: Counter[str] = Counter()
    with args.inventory.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source, strict=True):
            doi, status = row["doi_normalized"], row["parser_status"]
            if not doi or row["citationStyle"] != "0" or status not in STATUSES:
                raise ValueError("Inventory chứa DOI, style hoặc trạng thái không hợp lệ.")
            groups[doi].append(row)
            counts[status] += 1
    if not groups:
        raise ValueError("Inventory rỗng.")
    if any(len({row['parser_status'] for row in rows}) != 1 for rows in groups.values()):
        raise ValueError("Một DOI thuộc nhiều trạng thái; cần chốt quy tắc phân tầng trước.")

    buckets: dict[str, list[str]] = defaultdict(list)
    for doi, rows in groups.items():
        buckets[rows[0]["parser_status"]].append(doi)
    rng = random.Random(SEED)
    selected: list[dict[str, str]] = []
    for status in STATUSES:
        population = sorted(buckets[status])
        if len(population) < 2 * PER_STATUS_SPLIT:
            raise ValueError(f"Không đủ DOI trong tầng {status} để chia mẫu.")
        chosen = rng.sample(population, 2 * PER_STATUS_SPLIT)
        for i, doi in enumerate(chosen):
            # Chọn một bản ghi đại diện ổn định cho mỗi DOI được lấy mẫu.
            row = min(groups[doi], key=lambda r: (r["file_name"], int(r["record_number"])))
            selected.append({"doi": doi, "status": status,
                             "split": "tune" if i < PER_STATUS_SPLIT else "holdout",
                             "file_name": row["file_name"], "record_number": row["record_number"]})
    rng.shuffle(selected)
    for i, item in enumerate(selected, 1):
        item["sample_id"] = f"S0-{i:03d}"
    tune = [item for item in selected if item["split"] == "tune"]
    holdout = [item for item in selected if item["split"] == "holdout"]
    if {r["doi"] for r in tune} & {r["doi"] for r in holdout}:
        raise ValueError("DOI bị trùng giữa hai tập.")

    targets: dict[str, dict[int, dict[str, str]]] = defaultdict(dict)
    for item in tune:
        targets[item["file_name"]][int(item["record_number"])] = item
    raw_by_id: dict[str, str] = {}
    for file_name, records in targets.items():
        with (args.data_root / file_name).open(encoding="utf-8-sig", newline="") as source:
            for number, row in enumerate(csv.DictReader(source, strict=True), 1):
                if number in records:
                    item = records[number]
                    if row["citationStyle"].strip() != "0" or normalize_doi(row["doi"]) != item["doi"]:
                        raise ValueError("DOI/style nguồn không khớp inventory.")
                    raw_by_id[item["sample_id"]] = row["citationStringAnnotated"]
                if number >= max(records):
                    break
    if len(raw_by_id) != len(tune):
        raise ValueError("Không tìm đủ bản ghi nguồn trong tập chỉnh.")

    args.output_dir.mkdir(parents=True, exist_ok=False)
    with (args.output_dir / "nhan_tap_chinh.csv").open("x", encoding="utf-8-sig", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=("ma_mau", "chuoi_trich_dan", "loai_nhan", "tieu_de", "ghi_chu"))
        writer.writeheader()
        for item in tune:
            writer.writerow({"ma_mau": item["sample_id"], "chuoi_trich_dan": raw_by_id[item["sample_id"]],
                             "loai_nhan": "", "tieu_de": "", "ghi_chu": ""})
    private = {"scope": "current_14", "seed": SEED, "per_status_per_split": PER_STATUS_SPLIT,
               "inventory_sha256": sha256(args.inventory), "script_sha256": sha256(Path(__file__)),
               "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "population_rows_by_status": dict(counts),
               "population_unique_doi_by_status": {s: len(buckets[s]) for s in STATUSES},
               "selection": selected}
    (args.output_dir / "phan_chia_noi_bo.json").write_text(json.dumps(private, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"tap_chinh": len(tune), "giu_lai_holdout": len(holdout),
                      "doi_trung_giua_hai_tap": 0, "so_ban_ghi_theo_nhom": dict(counts),
                      "output": str(args.output_dir)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
