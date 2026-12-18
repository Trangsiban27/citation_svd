"""Kiểm kê title và lỗi XML trên khối citationStyle=0 đã xác minh."""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import re
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ASSIGNMENT = REPO_ROOT / "audit" / "assigned_files.csv"
DEFAULT_AUDIT_LOG = REPO_ROOT / "audit" / "audit_log.jsonl"
DEFAULT_DATA_ROOT = REPO_ROOT.parent / "1 Billion Citation Dataset"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "data_processed" / "g1_audit_current_14"
REQUIRED_COLUMNS = ("doi", "articleType", "citationStyle", "citationStringAnnotated")
ASCII_LOWER = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")
DTD_ENTITY_PATTERN = re.compile(r"<!\s*(?:DOCTYPE|ENTITY)\b", re.IGNORECASE)
TITLE_PATTERN = re.compile(r"<title\b[^>]*>(.*?)</title\s*>", re.IGNORECASE | re.DOTALL)
XML_DECLARATION_PATTERN = re.compile(r"^\s*<\?xml\s+[^?]*\?>", re.IGNORECASE)
PARSER_VERSION = "title-audit-1.0"


def normalize_doi(raw: str | None) -> str:
    """Tạo khóa DOI ổn định, giữ nguyên doi_raw ở đầu ra."""
    value = (raw or "").strip()
    value = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", value, flags=re.IGNORECASE)
    value = re.sub(r"^doi:\s*", "", value, flags=re.IGNORECASE)
    return value.translate(ASCII_LOWER)


def normalize_title(value: str) -> str:
    """Chuẩn hóa Unicode NFC và khoảng trắng cho chuỗi ứng viên."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", value)).strip()


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def extract_title(fragment: str) -> dict[str, Any]:
    """Đọc XML nghiêm ngặt; chỉ dùng fallback cặp title khi XML lỗi."""
    if DTD_ENTITY_PATTERN.search(fragment):
        return {
            "parser_status": "missing_or_failed",
            "extraction_method": "blocked_dtd_or_entity",
            "strict_xml_parse_error": True,
            "title_element_found": False,
            "title_extracted": "",
            "title_normalized": "",
            "parser_error_type": "DTDOrEntityBlocked",
        }

    payload = XML_DECLARATION_PATTERN.sub("", fragment, count=1)
    try:
        root = ET.fromstring(f"<giant_fragment>{payload}</giant_fragment>")
    except ET.ParseError as error:
        match = TITLE_PATTERN.search(fragment)
        if not match:
            return {
                "parser_status": "missing_or_failed",
                "extraction_method": "strict_xml_error_no_title_fallback",
                "strict_xml_parse_error": True,
                "title_element_found": False,
                "title_extracted": "",
                "title_normalized": "",
                "parser_error_type": type(error).__name__,
            }
        extracted = re.sub(r"<[^>]*>", " ", match.group(1))
        extracted = html.unescape(extracted)
        normalized = normalize_title(extracted)
        return {
            "parser_status": "recovered" if normalized else "missing_or_failed",
            "extraction_method": "fallback_title_pair_after_strict_xml_error",
            "strict_xml_parse_error": True,
            "title_element_found": True,
            "title_extracted": extracted,
            "title_normalized": normalized,
            "parser_error_type": type(error).__name__,
        }

    title_nodes = [node for node in root.iter() if isinstance(node.tag, str) and local_name(node.tag) == "title"]
    if not title_nodes:
        return {
            "parser_status": "missing_or_failed",
            "extraction_method": "strict_xml_no_title_element",
            "strict_xml_parse_error": False,
            "title_element_found": False,
            "title_extracted": "",
            "title_normalized": "",
            "parser_error_type": "",
        }

    extracted = "".join(title_nodes[0].itertext())
    normalized = normalize_title(extracted)
    return {
        "parser_status": "parse_ok" if normalized else "missing_or_failed",
        "extraction_method": "strict_xml_title",
        "strict_xml_parse_error": False,
        "title_element_found": True,
        "title_extracted": extracted,
        "title_normalized": normalized,
        "parser_error_type": "" if normalized else "EmptyTitleElement",
    }


def read_assignments(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        rows = list(reader)
    if not rows:
        raise ValueError("Danh sách phân công rỗng.")
    if len({row["file_name"] for row in rows}) != len(rows):
        raise ValueError("Danh sách phân công có file_name trùng.")
    if any(row["record_scope"] != "all_csv_records" for row in rows):
        raise ValueError("Audit title hiện chỉ hỗ trợ record_scope=all_csv_records.")
    return rows


def read_verified_style0_counts(path: Path) -> dict[str, int]:
    counts: dict[str, int] = {}
    with path.open("r", encoding="utf-8-sig") as source:
        for line in source:
            row = json.loads(line)
            if row.get("event") == "validation":
                continue
            file_name = row["file_name"]
            counts[file_name] = int(row["style_counts"].get("0", 0))
    return counts


def write_csv(path: Path, rows: list[dict[str, Any]], columns: tuple[str, ...]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        destination.flush()
    temporary.replace(path)


def audit_titles(assignment_path: Path, audit_log_path: Path, data_root: Path, output_dir: Path) -> dict[str, Any]:
    assignments = read_assignments(assignment_path)
    verified_counts = read_verified_style0_counts(audit_log_path)
    if set(verified_counts) != {row["file_name"] for row in assignments}:
        raise ValueError("Audit log không khớp danh sách tệp được giao.")

    record_rows: list[dict[str, Any]] = []
    file_summaries: list[dict[str, Any]] = []
    all_dois: set[str] = set()
    total_style0_rows = 0

    for assignment in assignments:
        file_name = assignment["file_name"]
        path = data_root / file_name
        summary: Counter[str] = Counter()
        reached_end_of_file = False
        with path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source, strict=True)
            fields = reader.fieldnames or []
            missing = [column for column in REQUIRED_COLUMNS if column not in fields]
            extras = [column for column in fields if column not in REQUIRED_COLUMNS and column != ""]
            if missing or extras:
                raise ValueError(f"Schema không khớp ở {file_name}: missing={missing}, unexpected={extras}")

            for record_number, row in enumerate(reader, start=1):
                style = (row.get("citationStyle") or "").strip()
                if style != "0":
                    reached_end_of_file = True
                    break
                summary["style0_record_count"] += 1
                doi_raw = row.get("doi") or ""
                doi_normalized = normalize_doi(doi_raw)
                if doi_normalized:
                    all_dois.add(doi_normalized)
                parsed = extract_title(row.get("citationStringAnnotated") or "")
                summary["strict_xml_parse_error_count"] += int(parsed["strict_xml_parse_error"])
                summary["title_element_missing_count"] += int(
                    parsed["extraction_method"] == "strict_xml_no_title_element"
                )
                summary["title_element_empty_count"] += int(
                    parsed["extraction_method"] == "strict_xml_title" and not parsed["title_normalized"]
                )
                summary[f"status_{parsed['parser_status']}_count"] += 1
                summary[f"method_{parsed['extraction_method']}_count"] += 1
                summary["title_candidate_count"] += int(bool(parsed["title_normalized"]))
                record_rows.append(
                    {
                        "file_name": file_name,
                        "record_number": record_number,
                        "doi_raw": doi_raw,
                        "doi_normalized": doi_normalized,
                        "citationStyle": style,
                        **parsed,
                        "extraction_correctness": "not_evaluated_without_human_gold",
                    }
                )

        if not reached_end_of_file:
            raise ValueError(f"Không tìm thấy ranh giới kết thúc khối style 0 ở {file_name}.")
        observed = int(summary["style0_record_count"])
        expected = verified_counts[file_name]
        if observed != expected:
            raise ValueError(f"Số dòng style 0 không khớp audit đã xác minh ở {file_name}: {observed} != {expected}")
        summary["strict_xml_parse_success_count"] = observed - int(summary["strict_xml_parse_error_count"])
        summary["extraction_wrong_count"] = "not_evaluated_without_human_gold"
        summary["file_name"] = file_name
        file_summaries.append(dict(summary))
        total_style0_rows += observed

    aggregate: Counter[str] = Counter()
    for summary in file_summaries:
        for key, value in summary.items():
            if key.endswith("_count") and isinstance(value, int):
                aggregate[key] += value
    output_dir.mkdir(parents=True, exist_ok=True)
    records_by_location = {(row["file_name"], str(row["record_number"])): row for row in record_rows}
    trace_rows: list[dict[str, Any]] = []
    with (output_dir / "sample_trace.csv").open("r", encoding="utf-8-sig", newline="") as source:
        for sample in csv.DictReader(source, strict=True):
            key = (sample["file_name"], sample["record_number"])
            title_row = records_by_location.get(key)
            if title_row is None or title_row["doi_normalized"] != sample["doi_normalized"]:
                raise ValueError("Không khớp DOI/vị trí giữa sample_trace và title_audit.")
            trace_rows.append(
                {
                    "doi_normalized": sample["doi_normalized"],
                    "source_file": sample["file_name"],
                    "record_number": sample["record_number"],
                    "citationStringAnnotated": sample["citationStringAnnotated"],
                    "title_extracted": title_row["title_extracted"],
                    "title_normalized": title_row["title_normalized"],
                    "parser_status": title_row["parser_status"],
                    "extraction_method": title_row["extraction_method"],
                    "strict_xml_parse_error": title_row["strict_xml_parse_error"],
                }
            )
    validation = {
        "files_expected": len(assignments),
        "files_read": len(file_summaries),
        "style0_record_count": total_style0_rows,
        "style0_unique_doi_count": len(all_dois),
        "record_counts_reconcile": len(record_rows) == total_style0_rows,
        "file_style0_counts_match_full_csv_audit": True,
        "strict_xml_parse_error_count": aggregate["strict_xml_parse_error_count"],
        "strict_xml_parse_success_count": aggregate["strict_xml_parse_success_count"],
        "parser_status_counts": {
            status: aggregate[f"status_{status}_count"]
            for status in ("parse_ok", "recovered", "missing_or_failed")
        },
        "title_element_missing_count": aggregate["title_element_missing_count"],
        "title_element_empty_count": aggregate["title_element_empty_count"],
        "title_candidate_count": aggregate["title_candidate_count"],
        "extraction_wrong_count": "not_evaluated_without_human_gold",
        "passed_inventory": len(file_summaries) == len(assignments) and len(record_rows) == total_style0_rows,
        "sample_trace_count": len(trace_rows),
        "sample_trace_matches_title_audit": len(trace_rows) == 30,
        "parser_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }

    write_csv(
        output_dir / "title_audit.csv",
        record_rows,
        (
            "file_name", "record_number", "doi_raw", "doi_normalized", "citationStyle", "parser_status",
            "extraction_method", "strict_xml_parse_error", "title_element_found", "title_extracted",
            "title_normalized", "parser_error_type", "extraction_correctness",
        ),
    )
    write_csv(
        output_dir / "title_audit_by_file.csv",
        file_summaries,
        ("file_name", *sorted({key for row in file_summaries for key in row if key != "file_name"})),
    )
    write_csv(
        output_dir / "sample_trace_with_title.csv",
        trace_rows,
        (
            "doi_normalized", "source_file", "record_number", "citationStringAnnotated", "title_extracted",
            "title_normalized", "parser_status", "extraction_method", "strict_xml_parse_error",
        ),
    )
    summary_rows = [
        {"measure": key, "value": json.dumps(value, ensure_ascii=False, sort_keys=True)}
        for key, value in validation.items()
    ]
    write_csv(output_dir / "title_audit_summary.csv", summary_rows, ("measure", "value"))
    report_lines = [
        "# Kiểm kê XML/title trên khối style 0",
        "",
        f"- Thời điểm UTC: `{datetime.now(timezone.utc).isoformat(timespec='seconds')}`.",
        f"- Phạm vi: `{validation['files_read']}/{validation['files_expected']}` tệp; `{total_style0_rows:,}` bản ghi style 0; `{len(all_dois):,}` DOI có khóa chuẩn hóa.",
        f"- XML parse thành công nghiêm ngặt: `{validation['strict_xml_parse_success_count']:,}`; XML parse lỗi/bị chặn DTD: `{validation['strict_xml_parse_error_count']:,}`.",
        f"- Trạng thái parser: `{json.dumps(validation['parser_status_counts'], ensure_ascii=False, sort_keys=True)}`.",
        f"- Không có phần tử title: `{validation['title_element_missing_count']:,}`; title rỗng: `{validation['title_element_empty_count']:,}`; có title ứng viên: `{validation['title_candidate_count']:,}`.",
        "- Số title trích sai: `chưa đo`; cần nhãn gold do người gán. Parser chỉ tạo ứng viên, không tạo nhãn gold.",
        f"- Kiểm tra số dòng style 0 khớp full CSV audit: `{'PASS' if validation['file_style0_counts_match_full_csv_audit'] else 'FAIL'}`; tổng dòng đối soát: `{'PASS' if validation['record_counts_reconcile'] else 'FAIL'}`.",
        f"- Truy vết DOI ngẫu nhiên theo seed 42: `{validation['sample_trace_count']}`; DOI/file/dòng/chuỗi gốc khớp title audit: `{'PASS' if validation['sample_trace_matches_title_audit'] else 'FAIL'}`.",
        f"- Mã parser: `{PARSER_VERSION}`; XML parser chỉ nhận fragment sau khi chặn DTD/entity declarations; fallback chỉ lấy cặp `<title>...</title>` khi strict XML lỗi.",
        f"- SHA-256 mã parser: `{validation['parser_sha256']}`.",
        "",
        "Đây là inventory trên các bản ghi style 0, không phải đánh giá độ chính xác title. Các CSV cấp bản ghi được giữ trong thư mục bị Git bỏ qua.",
    ]
    (output_dir / "title_audit_validation.md").write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    return validation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assignment", type=Path, default=DEFAULT_ASSIGNMENT)
    parser.add_argument("--audit-log", type=Path, default=DEFAULT_AUDIT_LOG)
    parser.add_argument("--data-root", type=Path, default=DEFAULT_DATA_ROOT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()
    result = audit_titles(args.assignment, args.audit_log, args.data_root, args.output_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
