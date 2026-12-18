"""Tạo corpus Title-only có truy vết từ thẻ title trong dữ liệu GIANT."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from audit_titles import REQUIRED_COLUMNS, extract_title, normalize_doi


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source, strict=True))


def style_key(value: str) -> tuple[int, int | str]:
    normalized = value.strip()
    if re.fullmatch(r"\d+", normalized):
        return (0, int(normalized))
    return (1, normalized)


def candidate_key(row: dict[str, Any], file_order: dict[str, int]) -> tuple[Any, ...]:
    return (
        style_key(str(row["citationStyle"])),
        file_order[str(row["source_file"])],
        int(row["record_number"]),
    )


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_csv(path: Path, rows: list[dict[str, Any]], columns: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build_corpus(input_dir: Path, data_root: Path, output_dir: Path) -> dict[str, Any]:
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục đầu ra đã có dữ liệu: {output_dir}")

    title_rows = read_rows(input_dir / "title_audit.csv")
    doi_rows = read_rows(input_dir / "doi_audit.csv")
    assignments = read_rows(Path("audit/assigned_files.csv"))
    if not assignments:
        raise ValueError("Danh sách tệp được giao rỗng.")
    file_order = {row["file_name"]: index for index, row in enumerate(assignments)}
    if len(file_order) != len(assignments):
        raise ValueError("Danh sách tệp được giao có tên trùng.")

    all_dois = {normalize_doi(row.get("doi_normalized")) for row in doi_rows}
    all_dois.discard("")
    if len(all_dois) != len(doi_rows):
        raise ValueError("doi_audit.csv có DOI rỗng hoặc trùng sau chuẩn hóa.")

    style0_records: dict[str, list[dict[str, Any]]] = defaultdict(list)
    candidates_by_doi: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in title_rows:
        doi = normalize_doi(row.get("doi_normalized"))
        if not doi:
            continue
        record = {
            "normalized_doi": doi,
            "doi_raw": row.get("doi_raw", ""),
            "source_file": row["file_name"],
            "record_number": int(row["record_number"]),
            "citationStyle": row.get("citationStyle", ""),
            "parser_status": row.get("parser_status", ""),
            "extraction_method": row.get("extraction_method", ""),
            "title_raw": row.get("title_extracted", ""),
            "title_clean": row.get("title_normalized", ""),
        }
        style0_records[doi].append(record)
        if record["title_clean"]:
            candidates_by_doi[doi].append(record)

    observed_style0_dois = set(style0_records)
    if observed_style0_dois != all_dois:
        raise ValueError(
            "Tập DOI style 0 không khớp doi_audit.csv: "
            f"style0={len(observed_style0_dois)}, audit={len(all_dois)}"
        )

    missing_style0 = all_dois - set(candidates_by_doi)
    fallback_records_seen = 0
    if missing_style0:
        for assignment in assignments:
            file_name = assignment["file_name"]
            source_path = data_root / file_name
            with source_path.open("r", encoding="utf-8-sig", newline="") as source:
                reader = csv.DictReader(source, strict=True)
                fields = reader.fieldnames or []
                missing_columns = [column for column in REQUIRED_COLUMNS if column not in fields]
                if missing_columns:
                    raise ValueError(f"Thiếu cột {missing_columns} trong {file_name}")
                for record_number, row in enumerate(reader, start=1):
                    doi = normalize_doi(row.get("doi"))
                    if doi not in missing_style0:
                        continue
                    parsed = extract_title(row.get("citationStringAnnotated") or "")
                    if not parsed["title_normalized"]:
                        continue
                    fallback_records_seen += 1
                    candidates_by_doi[doi].append(
                        {
                            "normalized_doi": doi,
                            "doi_raw": row.get("doi", ""),
                            "source_file": file_name,
                            "record_number": record_number,
                            "citationStyle": (row.get("citationStyle") or "").strip(),
                            "parser_status": parsed["parser_status"],
                            "extraction_method": parsed["extraction_method"],
                            "title_raw": parsed["title_extracted"],
                            "title_clean": parsed["title_normalized"],
                        }
                    )

    selected_rows: list[dict[str, Any]] = []
    conflict_rows: list[dict[str, Any]] = []
    selected_status_counts: Counter[str] = Counter()
    next_document_index = 0
    for doi in sorted(all_dois):
        candidates = candidates_by_doi.get(doi, [])
        if candidates:
            candidates.sort(key=lambda item: candidate_key(item, file_order))
            selected = candidates[0]
            variants: dict[str, list[dict[str, Any]]] = defaultdict(list)
            for candidate in candidates:
                variants[candidate["title_clean"]].append(candidate)
            is_conflict = len(variants) > 1
            if is_conflict:
                for variant, records in sorted(variants.items()):
                    for record in records:
                        conflict_rows.append(
                            {
                                "normalized_doi": doi,
                                "title_variant": variant,
                                "source_file": record["source_file"],
                                "record_number": record["record_number"],
                                "citationStyle": record["citationStyle"],
                            }
                        )
        else:
            source_records = sorted(
                style0_records[doi],
                key=lambda item: (file_order[item["source_file"]], item["record_number"]),
            )
            selected = source_records[0]
            is_conflict = False

        has_title = bool(selected["title_clean"])
        selected_status_counts[selected["parser_status"] or "unknown"] += 1
        selected_rows.append(
            {
                "document_index": "" if not has_title else next_document_index,
                "normalized_doi": doi,
                "doi_raw": selected["doi_raw"],
                "title_raw": selected["title_raw"],
                "title_clean": selected["title_clean"],
                "source_file": selected["source_file"],
                "record_number": selected["record_number"],
                "citationStyle": selected["citationStyle"],
                "parser_status": selected["parser_status"],
                "extraction_method": selected["extraction_method"],
                "title_conflict": str(is_conflict).lower(),
                "exclusion_reason": "" if has_title else "no_title_tag_found_in_any_style",
                "title_source": "GIANT_preannotated_title_element",
                "extraction_correctness": "not_independently_evaluated",
            }
        )
        if has_title:
            next_document_index += 1

    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = output_dir / "corpus_manifest.csv"
    columns = [
        "document_index", "normalized_doi", "doi_raw", "title_raw", "title_clean",
        "source_file", "record_number", "citationStyle", "parser_status",
        "extraction_method", "title_conflict", "exclusion_reason", "title_source",
        "extraction_correctness",
    ]
    write_csv(manifest_path, selected_rows, columns)
    write_csv(
        output_dir / "title_conflicts.csv",
        conflict_rows,
        ["normalized_doi", "title_variant", "source_file", "record_number", "citationStyle"],
    )
    title_docs = [row for row in selected_rows if row["title_clean"]]
    doi_list_path = output_dir / "corpus_doi_list.txt"
    doi_list_path.write_text("".join(f"{row['normalized_doi']}\n" for row in title_docs), encoding="utf-8")
    funnel = {
        "dataset_scope": "current_14_files",
        "source_file_count": len(assignments),
        "unique_doi_count": len(all_dois),
        "unique_doi_with_style0_title": len(all_dois - missing_style0),
        "unique_doi_without_style0_title": len(missing_style0),
        "fallback_title_records_found": fallback_records_seen,
        "unique_doi_with_any_title": len(title_docs),
        "unique_doi_excluded_no_title": len(all_dois) - len(title_docs),
        "selected_parser_status_counts": dict(selected_status_counts),
        "title_conflict_doi_count": len({row["normalized_doi"] for row in conflict_rows}),
        "title_conflict_scope": (
            "style0 title candidates for all DOI; other styles were searched only for DOI "
            "without a style0 title, so cross-style conflicts for the remaining DOI are unverified"
        ),
        "title_candidate_correctness": "not_independently_evaluated; owner directed to skip manual gold check",
        "corpus_manifest_sha256": sha256_file(manifest_path),
        "corpus_doi_list_sha256": sha256_file(doi_list_path),
    }
    (output_dir / "corpus_funnel.json").write_text(
        json.dumps(funnel, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return funnel


def main() -> None:
    parser = argparse.ArgumentParser(description="Dựng corpus Title-only có truy vết từ thẻ title GIANT.")
    parser.add_argument("--input-dir", type=Path, default=Path("/data/processed/g1_audit_current_14"))
    parser.add_argument("--data-root", type=Path, default=Path("/data/giant"))
    parser.add_argument("--output-dir", type=Path, default=Path("/data/processed/corpus_title_current_14_v1"))
    args = parser.parse_args()
    result = build_corpus(args.input_dir, args.data_root, args.output_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
