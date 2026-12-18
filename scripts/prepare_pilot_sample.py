"""Tạo mẫu nhỏ, xác định trước để kiểm tra pipeline GIANT.

Mẫu chỉ dùng cho smoke test; không phải phân vùng chính thức hay mẫu suy luận.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


REQUIRED_COLUMNS = ("doi", "articleType", "citationStyle", "citationStringAnnotated")
REQUIRED_VALUE_COLUMNS = ("articleType", "citationStyle", "citationStringAnnotated")
DEFAULT_INPUT = (
    Path(__file__).resolve().parents[2]
    / "1 Billion Citation Dataset"
    / "1 Billion Citation Dataset, v1 (17).csv"
)
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "data_raw" / "pilot_sample.csv"


def prepare_sample(
    source: Path,
    output: Path,
    sample_size: int,
    max_scan: int,
    style: str,
) -> dict[str, object]:
    if sample_size < 1 or max_scan < sample_size:
        raise ValueError("Cần sample_size >= 1 và max_scan >= sample_size.")

    output.parent.mkdir(parents=True, exist_ok=True)
    rows_scanned = 0
    selected = 0
    empty_doi = 0
    rows_with_empty_trailing_column = 0
    empty_overflow_values = 0
    rows_with_nonempty_extra_fields = 0
    missing_values = 0

    with source.open("r", encoding="utf-8-sig", newline="") as input_file:
        reader = csv.DictReader(input_file)
        fieldnames = reader.fieldnames or []
        missing_columns = [name for name in REQUIRED_COLUMNS if name not in fieldnames]
        if missing_columns:
            raise ValueError(f"Thiếu cột bắt buộc: {missing_columns}")

        extra_headers = [name for name in fieldnames if name not in REQUIRED_COLUMNS]
        if any(name for name in extra_headers):
            raise ValueError(f"Có cột ngoài schema chưa được xác minh: {extra_headers}")

        with output.open("w", encoding="utf-8", newline="") as output_file:
            writer = csv.DictWriter(output_file, fieldnames=REQUIRED_COLUMNS)
            writer.writeheader()

            for row in reader:
                if rows_scanned >= max_scan or selected >= sample_size:
                    break
                rows_scanned += 1

                overflow = row.get(None) or []
                if any(value.strip() for value in overflow):
                    rows_with_nonempty_extra_fields += 1
                    continue
                if overflow:
                    empty_overflow_values += 1

                # DictReader maps the trailing blank header to the empty key.
                if any((row.get(name) or "").strip() for name in extra_headers):
                    rows_with_nonempty_extra_fields += 1
                    continue
                if "" in extra_headers:
                    rows_with_empty_trailing_column += 1
                if not (row.get("doi") or "").strip():
                    empty_doi += 1
                    continue
                if any(not (row.get(name) or "").strip() for name in REQUIRED_VALUE_COLUMNS):
                    missing_values += 1
                    continue
                if (row.get("citationStyle") or "").strip() != style:
                    continue

                writer.writerow({name: row[name] for name in REQUIRED_COLUMNS})
                selected += 1

    if selected == 0:
        output.unlink(missing_ok=True)
        raise ValueError("Không tìm thấy bản ghi phù hợp trong giới hạn quét.")

    sample_hash = hashlib.sha256(output.read_bytes()).hexdigest()
    manifest = {
        "purpose": "sample_pipeline_smoke_test_only",
        "source_file_name": source.name,
        "selection": f"first {sample_size} eligible rows with citationStyle={style}",
        "max_scan_logical_records": max_scan,
        "rows_scanned": rows_scanned,
        "rows_selected": selected,
        "citation_style": style,
        "rows_with_empty_doi_skipped": empty_doi,
        "rows_with_missing_required_values_skipped": missing_values,
        "rows_with_empty_trailing_column": rows_with_empty_trailing_column,
        "empty_overflow_values": empty_overflow_values,
        "rows_with_nonempty_extra_fields_skipped": rows_with_nonempty_extra_fields,
        "sample_sha256": sample_hash,
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "official_corpus": False,
    }
    manifest_path = output.with_suffix(".manifest.json")
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--sample-size", type=int, default=500)
    parser.add_argument("--max-scan", type=int, default=5000)
    parser.add_argument("--style", default="0")
    args = parser.parse_args()

    result = prepare_sample(
        source=args.input,
        output=args.output,
        sample_size=args.sample_size,
        max_scan=args.max_scan,
        style=args.style,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
