"""Audit streaming cho phạm vi GIANT được giao (các mục D-03 đến D-08, D-10, D-13)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import fingerprint_assigned_files


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ASSIGNMENT = REPO_ROOT / "audit" / "assigned_files.csv"
DEFAULT_DATA_ROOT = REPO_ROOT.parent / "1 Billion Citation Dataset"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "data_processed" / "g1_audit_current_14"
DEFAULT_FINGERPRINTS = REPO_ROOT / "audit" / "file_fingerprints.csv"
REQUIRED_COLUMNS = ("doi", "articleType", "citationStyle", "citationStringAnnotated")
ASSIGNMENT_COLUMNS = {
    "file_name",
    "relative_path",
    "record_scope",
    "scope_version",
    "assignment_reported_by",
    "confirmation_date",
    "confirmation_source",
    "notes",
}
ASCII_LOWER = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")
DOI_PATTERN = re.compile(r"10\.\d{4,9}/\S+", flags=re.ASCII)
SEED = 42


def normalize_doi(raw: str | None) -> str:
    """Trim DOI/DOI URL and lowercase ASCII letters without altering doi_raw."""
    value = (raw or "").strip()
    value = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", value, flags=re.IGNORECASE)
    value = re.sub(r"^doi:\s*", "", value, flags=re.IGNORECASE)
    return value.translate(ASCII_LOWER)


def is_valid_doi(value: str) -> bool:
    return DOI_PATTERN.fullmatch(value) is not None


def read_assignment(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        missing = ASSIGNMENT_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Thiếu cột danh sách phân công: {sorted(missing)}")
        rows = list(reader)
    if not rows:
        raise ValueError("Danh sách tệp được giao rỗng.")
    names = [row["file_name"] for row in rows]
    if len(names) != len(set(names)):
        raise ValueError("Danh sách phân công có file_name trùng.")
    if any(row["record_scope"] != "all_csv_records" for row in rows):
        raise ValueError("Audit hiện chỉ hỗ trợ record_scope=all_csv_records.")
    return rows


def write_csv(path: Path, rows: list[dict[str, Any]], columns: tuple[str, ...]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        destination.flush()
    temporary.replace(path)


def audit_file(
    assignment: dict[str, str],
    data_root: Path,
    global_dois: dict[str, dict[str, Any]],
    trace_sample: list[dict[str, Any]],
    rng: random.Random,
    trace_size: int,
    trace_seen: list[int],
) -> dict[str, Any]:
    file_name = assignment["file_name"]
    path = data_root / file_name
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp được giao: {path}")

    summary: dict[str, Any] = {
        "file_name": file_name,
        "file_size_bytes": path.stat().st_size,
        "scope_version": assignment["scope_version"],
        "row_count": 0,
        "valid_row_count": 0,
        "invalid_row_count": 0,
        "empty_trailing_column_rows": 0,
        "nonempty_extra_field_rows": 0,
        "missing_required_value_rows": 0,
        "missing_doi_rows": 0,
        "invalid_doi_rows": 0,
        "valid_doi_rows": 0,
        "unique_valid_doi_count": 0,
        "style_counts": Counter(),
        "article_type_counts": Counter(),
        "style_blocks": [],
    "style_block_count": 0,
    "style_blocks_truncated": False,
        "csv_error": "",
        "schema_error": "",
    }
    file_dois: set[str] = set()
    current_style: str | None = None

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source, strict=True)
            fields = reader.fieldnames or []
            missing_columns = [name for name in REQUIRED_COLUMNS if name not in fields]
            unexpected_columns = [name for name in fields if name not in REQUIRED_COLUMNS and name != ""]
            if missing_columns or unexpected_columns:
                summary["schema_error"] = json.dumps(
                    {"missing": missing_columns, "unexpected": unexpected_columns},
                    ensure_ascii=False,
                )
                return summary
            extra_headers = [name for name in fields if name == ""]

            for row_number, row in enumerate(reader, start=1):
                summary["row_count"] += 1
                overflow = row.get(None) or []
                extra_nonempty = any((value or "").strip() for value in overflow)
                extra_nonempty = extra_nonempty or any((row.get(name) or "").strip() for name in extra_headers)
                if extra_nonempty:
                    summary["nonempty_extra_field_rows"] += 1
                elif overflow or extra_headers:
                    summary["empty_trailing_column_rows"] += 1

                missing_values = [name for name in REQUIRED_COLUMNS if not (row.get(name) or "").strip()]
                if missing_values:
                    summary["missing_required_value_rows"] += 1
                if extra_nonempty or missing_values:
                    summary["invalid_row_count"] += 1
                else:
                    summary["valid_row_count"] += 1

                raw_doi = row.get("doi") or ""
                normalized_doi = normalize_doi(raw_doi)
                if not normalized_doi:
                    summary["missing_doi_rows"] += 1
                elif not is_valid_doi(normalized_doi):
                    summary["invalid_doi_rows"] += 1
                else:
                    summary["valid_doi_rows"] += 1
                    file_dois.add(normalized_doi)
                    item = global_dois.get(normalized_doi)
                    if item is None:
                        item = {
                            "doi_normalized": normalized_doi,
                            "doi_raw": raw_doi,
                            "first_file": file_name,
                            "first_record_number": row_number,
                            "record_count": 0,
                            "files": {file_name},
                        }
                        global_dois[normalized_doi] = item
                        trace_seen[0] += 1
                        if trace_size > 0:
                            trace = {
                                "doi_normalized": normalized_doi,
                                "doi_raw": raw_doi,
                                "file_name": file_name,
                                "record_number": row_number,
                                "citationStringAnnotated": row.get("citationStringAnnotated") or "",
                            }
                            if len(trace_sample) < trace_size:
                                trace_sample.append(trace)
                            else:
                                replacement = rng.randrange(trace_seen[0])
                                if replacement < trace_size:
                                    trace_sample[replacement] = trace
                    item["record_count"] += 1
                    item["files"].add(file_name)

                style = (row.get("citationStyle") or "").strip()
                article_type = (row.get("articleType") or "").strip()
                summary["style_counts"][style or "__EMPTY__"] += 1
                summary["article_type_counts"][article_type or "__EMPTY__"] += 1
                if style != current_style:
                    summary["style_block_count"] += 1
                    if len(summary["style_blocks"]) < 10_000:
                        summary["style_blocks"].append(style or "__EMPTY__")
                    else:
                        summary["style_blocks_truncated"] = True
                    current_style = style
    except csv.Error as error:
        summary["csv_error"] = f"{type(error).__name__}: {error}; physical_line={reader.line_num if 'reader' in locals() else 'unknown'}"

    summary["unique_valid_doi_count"] = len(file_dois)
    return summary


def run_audit(
    assignment_path: Path,
    data_root: Path,
    output_dir: Path,
    trace_size: int,
    fingerprints_path: Path = DEFAULT_FINGERPRINTS,
) -> dict[str, Any]:
    assignments = read_assignment(assignment_path)
    output_names = (
        "manifest.csv", "file_audit.csv", "style_counts.csv", "doi_audit.csv",
        "sample_trace.csv", "audit_log.jsonl", "audit_validation.md",
    )
    existing = [name for name in output_names if (output_dir / name).exists()]
    if existing:
        raise FileExistsError("Thư mục đầu ra đã có kết quả audit; chọn thư mục mới để tránh nhầm hoặc ghi đè.")
    with fingerprints_path.open("r", encoding="utf-8-sig", newline="") as source:
        fingerprint_rows = list(csv.DictReader(source, strict=True))
    fingerprints = {row["file_name"]: row for row in fingerprint_rows}
    assignment_names = {row["file_name"] for row in assignments}
    if len(fingerprints) != len(fingerprint_rows) or set(fingerprints) != assignment_names:
        raise ValueError("Tệp fingerprints bị trùng hoặc không khớp danh sách được giao.")
    if not all(re.fullmatch(r"[0-9a-f]{64}", row.get("sha256", "")) for row in fingerprints.values()):
        raise ValueError("Fingerprint có SHA-256 không hợp lệ.")

    global_dois: dict[str, dict[str, Any]] = {}
    trace_sample: list[dict[str, Any]] = []
    trace_seen = [0]
    rng = random.Random(SEED)
    summaries: list[dict[str, Any]] = []
    styles: Counter[str] = Counter()
    article_types: Counter[str] = Counter()

    for index, assignment in enumerate(assignments, start=1):
        print(json.dumps({"event": "file_started", "file": assignment["file_name"], "index": index, "of": len(assignments)}, ensure_ascii=False), flush=True)
        path = data_root / assignment["file_name"]
        before = path.stat()
        size, actual_hash = fingerprint_assigned_files.fingerprint(path)
        expected = fingerprints[assignment["file_name"]]
        if size != int(expected["file_size_bytes"]) or actual_hash != expected["sha256"]:
            raise ValueError(f"SHA-256 hoặc kích thước không khớp fingerprint: {path.name}")
        after_fingerprint = path.stat()
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
            after_fingerprint.st_dev, after_fingerprint.st_ino, after_fingerprint.st_size, after_fingerprint.st_mtime_ns
        ):
            raise RuntimeError(f"Tệp thay đổi trong lúc tính fingerprint: {path.name}")
        summary = audit_file(assignment, data_root, global_dois, trace_sample, rng, trace_size, trace_seen)
        after_audit = path.stat()
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
            after_audit.st_dev, after_audit.st_ino, after_audit.st_size, after_audit.st_mtime_ns
        ):
            raise RuntimeError(f"Tệp thay đổi trong lúc audit: {path.name}")
        summaries.append(summary)
        styles.update(summary["style_counts"])
        article_types.update(summary["article_type_counts"])
        print(json.dumps({"event": "file_finished", "file": assignment["file_name"], "rows": summary["row_count"], "unique_valid_doi": summary["unique_valid_doi_count"], "csv_error": summary["csv_error"], "schema_error": summary["schema_error"]}, ensure_ascii=False), flush=True)

    total_rows = sum(int(row["row_count"]) for row in summaries)
    total_valid_rows = sum(int(row["valid_row_count"]) for row in summaries)
    total_invalid_rows = sum(int(row["invalid_row_count"]) for row in summaries)
    errors = [row for row in summaries if row["csv_error"] or row["schema_error"]]
    failures = [row["file_name"] for row in summaries if row["nonempty_extra_field_rows"]]
    validation = {
        "files_expected": len(assignments),
        "files_read": len(summaries),
        "total_rows": total_rows,
        "total_valid_rows": total_valid_rows,
        "total_invalid_rows": total_invalid_rows,
        "unique_valid_doi_count": len(global_dois),
        "style_count_total": sum(styles.values()),
        "csv_or_schema_errors": len(errors),
        "files_with_nonempty_extra_fields": failures,
        "style_counts_reconcile": sum(styles.values()) == total_rows,
        "row_counts_reconcile": total_valid_rows + total_invalid_rows == total_rows,
        "passed": not errors and not failures and sum(styles.values()) == total_rows and total_valid_rows + total_invalid_rows == total_rows,
    }

    file_sizes_match = all(
        int(summary["file_size_bytes"]) == int(fingerprints[summary["file_name"]]["file_size_bytes"])
        for summary in summaries
    )
    scan_utc = datetime.now(timezone.utc).isoformat(timespec="seconds")
    script_sha256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    validation["fingerprint_script_sha256"] = hashlib.sha256(
        Path(fingerprint_assigned_files.__file__).read_bytes()
    ).hexdigest()
    manifest_rows: list[dict[str, Any]] = []
    for summary in summaries:
        fingerprint = fingerprints[summary["file_name"]]
        manifest_rows.append(
            {
                "file_name": summary["file_name"],
                "relative_path": fingerprint["relative_path"],
                "file_size_bytes": fingerprint["file_size_bytes"],
                "sha256": fingerprint["sha256"],
                "file_version": fingerprint["file_version"],
                "row_count": summary["row_count"],
                "parse_error_count": int(bool(summary["csv_error"] or summary["schema_error"])),
                "missing_doi_count": summary["missing_doi_rows"],
                "unique_doi_count": summary["unique_valid_doi_count"],
                "distinct_style_count": len(summary["style_counts"]),
                "scan_utc": scan_utc,
                "parser_version": f"audit_giant.py@sha256:{script_sha256}",
            }
        )
    write_csv(
        output_dir / "manifest.csv",
        manifest_rows,
        (
            "file_name", "relative_path", "file_size_bytes", "sha256", "file_version", "row_count",
            "parse_error_count", "missing_doi_count", "unique_doi_count", "distinct_style_count", "scan_utc",
            "parser_version",
        ),
    )
    manifest_row_sum = sum(int(row["row_count"]) for row in manifest_rows)
    validation["manifest_row_count_sum"] = manifest_row_sum
    validation["manifest_row_count_reconciles"] = manifest_row_sum == total_rows
    validation["manifest_fingerprints_match_assignment"] = (
        set(fingerprints) == assignment_names and file_sizes_match
    )
    validation["current_file_sizes_match_fingerprints"] = file_sizes_match
    validation["current_sha256_matches_fingerprints"] = True
    validation["passed"] = bool(
        validation["passed"]
        and validation["manifest_row_count_reconciles"]
        and validation["manifest_fingerprints_match_assignment"]
        and validation["current_file_sizes_match_fingerprints"]
        and validation["current_sha256_matches_fingerprints"]
    )

    file_rows: list[dict[str, Any]] = []
    for summary in summaries:
        row = {key: value for key, value in summary.items() if key not in {"style_counts", "article_type_counts", "style_blocks"}}
        row["style_blocks_json"] = json.dumps(summary["style_blocks"], ensure_ascii=False)
        file_rows.append(row)
    write_csv(
        output_dir / "file_audit.csv",
        file_rows,
        (
            "file_name", "file_size_bytes", "scope_version", "row_count", "valid_row_count", "invalid_row_count",
            "empty_trailing_column_rows", "nonempty_extra_field_rows", "missing_required_value_rows", "missing_doi_rows",
            "invalid_doi_rows", "valid_doi_rows", "unique_valid_doi_count", "style_block_count", "style_blocks_truncated",
            "style_blocks_json", "csv_error", "schema_error",
        ),
    )
    write_csv(
        output_dir / "style_counts.csv",
        [{"field": field, "value": value, "count": count} for field, counter in (("citationStyle", styles), ("articleType", article_types)) for value, count in sorted(counter.items())],
        ("field", "value", "count"),
    )
    doi_rows = [
        {
            "doi_normalized": item["doi_normalized"],
            "doi_raw": item["doi_raw"],
            "first_file": item["first_file"],
            "first_record_number": item["first_record_number"],
            "record_count": item["record_count"],
            "file_count": len(item["files"]),
        }
        for item in sorted(global_dois.values(), key=lambda value: value["doi_normalized"])
    ]
    write_csv(
        output_dir / "doi_audit.csv",
        doi_rows,
        ("doi_normalized", "doi_raw", "first_file", "first_record_number", "record_count", "file_count"),
    )
    write_csv(
        output_dir / "sample_trace.csv",
        trace_sample,
        ("doi_normalized", "doi_raw", "file_name", "record_number", "citationStringAnnotated"),
    )
    log_path = output_dir / "audit_log.jsonl"
    with log_path.open("w", encoding="utf-8", newline="\n") as log:
        for summary in summaries:
            log.write(json.dumps(summary, ensure_ascii=False, default=dict) + "\n")
        log.write(json.dumps({"event": "validation", **validation}, ensure_ascii=False) + "\n")

    validation_path = output_dir / "audit_validation.md"
    lines = [
        "# Kiểm định audit GIANT",
        "",
        f"- Thời điểm UTC: `{datetime.now(timezone.utc).isoformat(timespec='seconds')}`",
        f"- Phạm vi: `{len(assignments)} files`, tổng `{total_rows:,}` bản ghi CSV logic.",
        f"- DOI hợp lệ duy nhất toàn phạm vi: `{len(global_dois):,}`.",
        f"- Dòng hợp lệ: `{total_valid_rows:,}`; dòng lỗi cấu trúc/thiếu trường bắt buộc: `{total_invalid_rows:,}`.",
        f"- Lỗi CSV/schema: `{len(errors)}`; kiểm tra tổng style: `{'PASS' if validation['style_counts_reconcile'] else 'FAIL'}`.",
        f"- Đối soát manifest: `Σ(row_count)={manifest_row_sum:,}` / `total_rows={total_rows:,}` — `{'PASS' if validation['manifest_row_count_reconciles'] else 'FAIL'}`.",
        f"- SHA-256 được tính lại trước khi đọc từng tệp và khớp fingerprint: `{'PASS' if validation['current_sha256_matches_fingerprints'] else 'FAIL'}`; số tệp: `{len(fingerprints)}`.",
        f"- Kích thước tệp tại lượt audit khớp fingerprint: `{'PASS' if validation['current_file_sizes_match_fingerprints'] else 'FAIL'}`.",
        f"- Kết quả mục audit hiện tại: `{'PASS' if validation['passed'] else 'FAIL'}`.",
        "",
        "Đây là thống kê cấu trúc CSV, DOI và style. Chưa đánh giá XML/title, parser gold, vector khác 0 hoặc retrieval.",
    ]
    validation_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return validation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assignment", type=Path, default=DEFAULT_ASSIGNMENT)
    parser.add_argument("--data-root", type=Path, default=DEFAULT_DATA_ROOT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--fingerprints", type=Path, default=DEFAULT_FINGERPRINTS)
    parser.add_argument("--trace-size", type=int, default=30)
    args = parser.parse_args()
    if args.trace_size < 0:
        parser.error("--trace-size phải >= 0.")
    result = run_audit(args.assignment, args.data_root, args.output_dir, args.trace_size, args.fingerprints)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
