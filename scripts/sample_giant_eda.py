"""Lấy reservoir sample theo bản ghi hợp lệ để mô tả dữ liệu GIANT."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ASSIGNMENT = REPO_ROOT / "audit" / "assigned_files.csv"
DEFAULT_MANIFEST = REPO_ROOT / "audit" / "manifest.csv"
DEFAULT_DATA_ROOT = REPO_ROOT.parent / "1 Billion Citation Dataset"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "data_processed" / "g1_audit_current_14"
REQUIRED_COLUMNS = ("doi", "articleType", "citationStyle", "citationStringAnnotated")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source, strict=True))


def write_csv(path: Path, rows: list[dict[str, Any]], columns: tuple[str, ...]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        destination.flush()
    temporary.replace(path)


def quantile(values: list[int], probability: float) -> int:
    if not values:
        return 0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, math.ceil(len(ordered) * probability) - 1))
    return ordered[index]


def take_sample(
    assignment_path: Path,
    manifest_path: Path,
    data_root: Path,
    output_dir: Path,
    sample_size: int,
    seed: int,
) -> dict[str, Any]:
    assignments = read_csv(assignment_path)
    manifest = {row["file_name"]: row for row in read_csv(manifest_path)}
    if set(manifest) != {row["file_name"] for row in assignments}:
        raise ValueError("Manifest không khớp danh sách tệp được giao.")
    if sample_size < 1:
        raise ValueError("sample_size phải >= 1.")

    rng = random.Random(seed)
    reservoir: list[dict[str, str | int]] = []
    file_rows = Counter()
    invalid_reasons = Counter()
    valid_seen = 0
    invalid_record_count = 0

    for assignment in assignments:
        file_name = assignment["file_name"]
        path = data_root / file_name
        with path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source, strict=True)
            fields = reader.fieldnames or []
            missing = [column for column in REQUIRED_COLUMNS if column not in fields]
            extras = [column for column in fields if column not in REQUIRED_COLUMNS and column != ""]
            if missing or extras:
                raise ValueError(f"Schema không khớp ở {file_name}: missing={missing}, unexpected={extras}")
            extra_headers = [column for column in fields if column == ""]

            for record_number, row in enumerate(reader, start=1):
                file_rows[file_name] += 1
                overflow = row.get(None) or []
                nonempty_extra = any((value or "").strip() for value in overflow)
                nonempty_extra = nonempty_extra or any((row.get(name) or "").strip() for name in extra_headers)
                missing_values = [column for column in REQUIRED_COLUMNS if not (row.get(column) or "").strip()]
                if nonempty_extra:
                    invalid_reasons["nonempty_extra_field"] += 1
                    invalid_record_count += 1
                    continue
                if missing_values:
                    for column in missing_values:
                        invalid_reasons[f"missing_{column}"] += 1
                    invalid_record_count += 1
                    continue

                valid_seen += 1
                item: dict[str, str | int] = {
                    "file_name": file_name,
                    "record_number": record_number,
                    **{column: row.get(column) or "" for column in REQUIRED_COLUMNS},
                }
                if len(reservoir) < sample_size:
                    reservoir.append(item)
                else:
                    replacement = rng.randrange(valid_seen)
                    if replacement < sample_size:
                        reservoir[replacement] = item

    expected_rows = {name: int(row["row_count"]) for name, row in manifest.items()}
    if dict(file_rows) != expected_rows:
        raise ValueError("Số bản ghi đọc được không khớp row_count trong manifest.")
    if len(reservoir) != min(sample_size, valid_seen):
        raise ValueError("Kích thước reservoir không khớp số bản ghi hợp lệ.")

    output_dir.mkdir(parents=True, exist_ok=True)
    sample_path = output_dir / "eda_sample.csv"
    write_csv(
        sample_path,
        reservoir,
        ("file_name", "record_number", *REQUIRED_COLUMNS),
    )

    field_counts: dict[str, Counter[str]] = {
        "citationStyle": Counter(row["citationStyle"] for row in reservoir),
        "articleType": Counter(row["articleType"] for row in reservoir),
        "source_file": Counter(row["file_name"] for row in reservoir),
    }
    lengths = [len(str(row["citationStringAnnotated"])) for row in reservoir]
    aggregate_rows = [
        {"metric": "population_valid_records", "value": valid_seen, "detail": "manifest total row_count"},
        {"metric": "sample_size", "value": len(reservoir), "detail": "reservoir sample without replacement"},
        {"metric": "seed", "value": seed, "detail": "Python random.Random"},
        {"metric": "invalid_records_skipped", "value": invalid_record_count, "detail": json.dumps(dict(invalid_reasons), ensure_ascii=False, sort_keys=True)},
        {"metric": "citation_length_min_chars", "value": min(lengths, default=0), "detail": "Unicode code points"},
        {"metric": "citation_length_median_chars", "value": quantile(lengths, 0.50), "detail": "nearest-rank style index"},
        {"metric": "citation_length_p90_chars", "value": quantile(lengths, 0.90), "detail": "nearest-rank style index"},
        {"metric": "citation_length_p95_chars", "value": quantile(lengths, 0.95), "detail": "nearest-rank style index"},
        {"metric": "citation_length_p99_chars", "value": quantile(lengths, 0.99), "detail": "nearest-rank style index"},
        {"metric": "citation_length_max_chars", "value": max(lengths, default=0), "detail": "Unicode code points"},
    ]
    for field, counter in field_counts.items():
        for value, count in sorted(counter.items()):
            aggregate_rows.append(
                {
                    "metric": f"sample_count:{field}",
                    "value": count,
                    "detail": value,
                }
            )
    write_csv(output_dir / "eda_sample_summary.csv", aggregate_rows, ("metric", "value", "detail"))

    digest = hashlib.sha256()
    with sample_path.open("rb") as source:
        for chunk in iter(lambda: source.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    validation = {
        "files_expected": len(assignments),
        "files_read": len(file_rows),
        "population_valid_records": valid_seen,
        "manifest_total_rows": sum(expected_rows.values()),
        "sample_size_requested": sample_size,
        "sample_size_actual": len(reservoir),
        "seed": seed,
        "sampling_method": "single-pass reservoir; uniform without replacement over valid CSV records",
        "stratified": False,
        "invalid_records_skipped": invalid_record_count,
        "row_counts_match_manifest": dict(file_rows) == expected_rows,
        "sample_sha256": digest.hexdigest(),
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    validation["passed"] = bool(
        validation["row_counts_match_manifest"]
        and validation["sample_size_actual"] == min(sample_size, valid_seen)
        and valid_seen == validation["manifest_total_rows"] - validation["invalid_records_skipped"]
    )
    (output_dir / "eda_sample_validation.json").write_text(
        json.dumps(validation, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    report = [
        "# EDA sample trên GIANT current_14",
        "",
        f"- Thời điểm UTC: `{validation['created_utc']}`.",
        f"- Tổng bản ghi hợp lệ trong manifest: `{valid_seen:,}`; số lấy mẫu: `{len(reservoir):,}`.",
        f"- Phương pháp: reservoir sample một lượt, không hoàn lại, seed `{seed}`; đơn vị lấy mẫu là bản ghi CSV hợp lệ.",
        "- Không phân tầng và không ước lượng tổng thể trong báo cáo này; vì vậy không dùng trọng số. Tần suất style/articleType chỉ mô tả mẫu.",
        f"- Đọc đủ 14 file và đối soát row count theo manifest: `{'PASS' if validation['row_counts_match_manifest'] else 'FAIL'}`.",
        f"- SHA-256 sample nội bộ: `{validation['sample_sha256']}`; sample cấp bản ghi ở `data_processed/g1_audit_current_14/eda_sample.csv` và bị Git bỏ qua.",
        f"- Kết quả thao tác sample: `{'PASS' if validation['passed'] else 'FAIL'}`.",
    ]
    (output_dir / "eda_sample_validation.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    return validation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assignment", type=Path, default=DEFAULT_ASSIGNMENT)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--data-root", type=Path, default=DEFAULT_DATA_ROOT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--sample-size", type=int, default=100_000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    result = take_sample(args.assignment, args.manifest, args.data_root, args.output_dir, args.sample_size, args.seed)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
