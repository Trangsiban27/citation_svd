"""Validate reviewed blind test judgments and export a local draft qrels file."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


LABELS = {"0", "1", "2", "U"}
PROTOCOLS = {"QREL-ONE-HUMAN-AUDIT-v1.1", "QREL-ONE-HUMAN-AUDIT-v1.2"}
REVIEW_OUTCOMES = {"no_issue", "owner_review_needed", "insufficient_evidence"}
QRELS_FIELDS = [
    "pool_id", "qrels_version", "qrels_protocol_version", "query_id",
    "normalized_doi", "blind_item_id", "rel_rater1", "rel_rater2",
    "rel_final", "evidence_source", "annotated_by", "annotated_at",
]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if reader.fieldnames is None:
            raise ValueError(f"CSV không có header: {path}")
        return list(reader), list(reader.fieldnames)


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def unique_index(rows: list[dict[str, str]], key: str, name: str) -> dict[str, dict[str, str]]:
    indexed = {row[key]: row for row in rows}
    if len(indexed) != len(rows):
        raise ValueError(f"{name} có {key} trùng.")
    return indexed


def export_qrels(base_dir: Path, output_dir: Path, qrels_version: str) -> dict[str, Any]:
    base_dir = base_dir.resolve()
    output_dir = output_dir.resolve()
    annotation_dir = base_dir / "owner_annotation"
    paths = {
        "pool": base_dir / "pool.csv",
        "mapping": base_dir / "restricted_mapping" / "blind_item_mapping.csv",
        "blind_manifest": annotation_dir / "blind_manifest.json",
        "screen": annotation_dir / "blind_screen_test.csv",
        "judgments": annotation_dir / "owner_judgments.csv",
        "review_log": annotation_dir / "owner_review_log_blinded.csv",
        "review_manifest": annotation_dir / "owner_review_manifest.json",
    }
    change_log_path = annotation_dir / "owner_change_log_blinded.csv"
    for path in paths.values():
        if not path.is_file():
            raise FileNotFoundError(f"Thiếu artifact cần thiết: {path}")
    if output_dir == annotation_dir or output_dir == base_dir / "restricted_mapping":
        raise ValueError("Qrels unblind phải được lưu ngoài annotation và restricted_mapping.")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục output đã có dữ liệu: {output_dir}")

    blind_manifest = read_json(paths["blind_manifest"])
    review_manifest = read_json(paths["review_manifest"])
    pool_id = blind_manifest["pool_id"]
    if blind_manifest.get("split") != "test":
        raise ValueError("Blind screen không thuộc test split.")
    if review_manifest.get("pool_id") != pool_id or review_manifest.get("qrels_protocol_version") != "QREL-ONE-HUMAN-AUDIT-v1.2":
        raise ValueError("Review manifest không khớp pool/protocol.")
    if review_manifest.get("qrels_version") != qrels_version:
        raise ValueError("qrels_version không khớp review manifest.")
    if review_manifest.get("owner_action_pending_count") != 0:
        raise ValueError("Còn owner action chưa xử lý; chưa được unblind qrels.")
    if review_manifest.get("labels_created_or_changed_by_audit") is not False:
        raise ValueError("Review audit không xác nhận read-only.")
    if review_manifest.get("reviewer_id") != "lsa-reviewer-2":
        raise ValueError("Audit manifest không ghi đúng reviewer đã được chỉ định.")
    if review_manifest.get("accessed_restricted_mapping_or_rankings") is not False:
        raise ValueError("Reviewer đã truy cập dữ liệu bị hạn chế; dừng export.")

    audit_hashes = review_manifest.get("sha256", {})
    judgments_at_audit_hash = review_manifest.get(
        "judgments_sha256_at_audit",
        review_manifest.get("judgments_sha256", audit_hashes.get("owner_judgments.csv")),
    )
    judgments_current_hash = review_manifest.get("current_judgments_sha256", judgments_at_audit_hash)
    review_log_hash = review_manifest.get(
        "review_log_sha256",
        audit_hashes.get("owner_review_log_blinded.csv"),
    )
    source_hashes = {
        "screen": blind_manifest.get("screen_sha256"),
        "mapping": blind_manifest.get("mapping_sha256"),
        "judgments_current": judgments_current_hash,
        "review_log": review_log_hash,
    }
    for key, expected in source_hashes.items():
        path_key = "judgments" if key == "judgments_current" else key
        if not expected or sha256_file(paths[path_key]) != expected:
            raise ValueError(f"SHA-256 {key} không khớp manifest.")
    if change_log_path.is_file():
        expected_change_hash = review_manifest.get("owner_change_log_sha256")
        if not expected_change_hash or sha256_file(change_log_path) != expected_change_hash:
            raise ValueError("SHA-256 change log không khớp manifest.")
        source_hashes["change_log"] = expected_change_hash
    source_hashes["judgments_at_audit"] = judgments_at_audit_hash

    pool, _ = read_csv(paths["pool"])
    mapping, mapping_fields = read_csv(paths["mapping"])
    screen, _ = read_csv(paths["screen"])
    judgments, _ = read_csv(paths["judgments"])
    reviews, _ = read_csv(paths["review_log"])
    changes, change_fields = read_csv(change_log_path) if change_log_path.is_file() else ([], [])
    if "blind_item_id" not in mapping_fields:
        raise ValueError("Mapping thiếu blind_item_id.")
    if changes and not {"change_event_id", "blind_item_id", "field_changed", "old_value", "new_value", "change_reason", "changed_by", "changed_at"}.issubset(change_fields):
        raise ValueError("Change log thiếu trường bắt buộc.")

    screen_by_id = unique_index(screen, "blind_item_id", "Screen")
    mapping_by_id = unique_index(mapping, "blind_item_id", "Mapping")
    judgments_by_id = unique_index(judgments, "blind_item_id", "Judgments")
    reviews_by_id = unique_index(reviews, "blind_item_id", "Review log")
    if not (set(screen_by_id) == set(mapping_by_id) == set(judgments_by_id) == set(reviews_by_id)):
        raise ValueError("Screen, mapping, judgments và review log không khớp blind ID.")
    expected_count = blind_manifest.get("blind_item_count")
    if expected_count != 585 or any(len(rows) != expected_count for rows in (screen, mapping, judgments, reviews)):
        raise ValueError("Cần đủ 585 dòng nhất quán trong screen, mapping, judgments và review log.")
    reviewed_count = review_manifest.get("judgment_count_reviewed", review_manifest.get("rows_audited"))
    if reviewed_count != expected_count:
        raise ValueError("Review manifest chưa bao phủ đủ 585 nhãn.")

    pool_pairs = {(row["query_id"], row["normalized_doi"]) for row in pool}
    mapped_pairs = {(row["query_id"], row["normalized_doi"]) for row in mapping}
    if len(pool_pairs) != len(pool) or len(mapped_pairs) != len(mapping) or pool_pairs != mapped_pairs:
        raise ValueError("Mapping không bao phủ chính xác các cặp query–DOI trong test pool.")
    if any(row["pool_id"] != pool_id for row in mapping):
        raise ValueError("Mapping có pool_id không khớp.")
    if any(row["pool_id"] != pool_id or row["split"] != "test" for row in pool):
        raise ValueError("Pool có pool_id hoặc split không khớp test.")

    outcome_counts = Counter(row["review_outcome"] for row in reviews)
    if set(outcome_counts) - REVIEW_OUTCOMES:
        raise ValueError("Review log có outcome không hợp lệ.")
    flagged = [row for row in reviews if row["review_outcome"] != "no_issue"]
    if any(not row.get("owner_action") for row in flagged):
        raise ValueError("Owner action chưa ghi đủ cho outcome bị gắn cờ.")
    if review_manifest.get("owner_actions_recorded_count") != len(flagged):
        raise ValueError("Owner action count trong manifest không khớp review log.")

    changes_by_id: dict[str, list[dict[str, str]]] = defaultdict(list)
    event_ids: set[str] = set()
    for event in changes:
        if event["change_event_id"] in event_ids:
            raise ValueError("Change log có event ID trùng.")
        event_ids.add(event["change_event_id"])
        if event["field_changed"] != "rel_final" or event["old_value"] not in LABELS or event["new_value"] not in LABELS:
            raise ValueError("Change log có field hoặc nhãn không hợp lệ.")
        if not all(event[field] for field in ("change_reason", "changed_by", "changed_at")):
            raise ValueError("Change log thiếu lý do, người thực hiện hoặc thời điểm.")
        changes_by_id[event["blind_item_id"]].append(event)

    qrels: list[dict[str, str]] = []
    for mapping_row in mapping:
        blind_id = mapping_row["blind_item_id"]
        judgment = judgments_by_id[blind_id]
        if judgment["rel_rater1"] not in LABELS or judgment["rel_final"] not in LABELS:
            raise ValueError(f"Nhãn không hợp lệ: {blind_id}")
        if judgment["rel_rater2"]:
            raise ValueError(f"rel_rater2 phải để trống: {blind_id}")
        if judgment["qrels_protocol_version"] not in PROTOCOLS:
            raise ValueError(f"Protocol không hợp lệ: {blind_id}")
        if judgment["evidence_source"] != "title_clean" or not judgment["annotated_by"] or not judgment["annotated_at"]:
            raise ValueError(f"Thiếu metadata owner/evidence: {blind_id}")
        if judgment["annotated_by"] != "Trangsiban27":
            raise ValueError(f"Người gán nhãn không khớp owner đã xác nhận: {blind_id}")
        if reviews_by_id[blind_id]["review_outcome"] not in REVIEW_OUTCOMES:
            raise ValueError(f"Thiếu outcome audit: {blind_id}")
        record_changes = sorted(changes_by_id.get(blind_id, []), key=lambda row: row["changed_at"])
        previous = judgment["rel_rater1"]
        for event in record_changes:
            if event["old_value"] != previous:
                raise ValueError(f"Change log không nối tiếp nhãn gốc: {blind_id}")
            previous = event["new_value"]
        if judgment["rel_final"] != previous:
            raise ValueError(f"rel_final không khớp change log: {blind_id}")
        qrels.append(
            {
                "pool_id": mapping_row["pool_id"],
                "qrels_version": qrels_version,
                "qrels_protocol_version": judgment["qrels_protocol_version"],
                "query_id": mapping_row["query_id"],
                "normalized_doi": mapping_row["normalized_doi"],
                "blind_item_id": blind_id,
                "rel_rater1": judgment["rel_rater1"],
                "rel_rater2": "",
                "rel_final": judgment["rel_final"],
                "evidence_source": judgment["evidence_source"],
                "annotated_by": judgment["annotated_by"],
                "annotated_at": judgment["annotated_at"],
            }
        )

    qrels.sort(key=lambda row: (row["query_id"], row["normalized_doi"]))
    output_dir.mkdir(parents=True, exist_ok=True)
    qrels_path = output_dir / f"{qrels_version}.csv"
    with qrels_path.open("x", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=QRELS_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(qrels)
    if change_log_path.is_file():
        source_hashes["change_log"] = sha256_file(change_log_path)
    manifest = {
        "qrels_version": qrels_version,
        "qrels_protocol_version": "QREL-ONE-HUMAN-AUDIT-v1.2",
        "query_set_id": blind_manifest["query_set_id"],
        "pool_id": pool_id,
        "split": "test",
        "status": "draft_owner_review_complete_pending_qrels_approval",
        "qrels_file": qrels_path.name,
        "row_count": len(qrels),
        "label_counts": dict(sorted(Counter(row["rel_final"] for row in qrels).items())),
        "owner_action_count": len(flagged),
        "owner_action_pending_count": 0,
        "review_outcome_counts": dict(sorted(outcome_counts.items())),
        "source_sha256": source_hashes,
        "qrels_sha256": sha256_file(qrels_path),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "approved_by": None,
        "approved_at_utc": None,
        "frozen_at_utc": None,
        "metrics_run": False,
        "test_split": True,
        "test_used_for_k_selection": False,
        "notes": [
            "Draft is local and awaits project-owner approval before freezing or metrics.",
            "rel_rater2 is blank for every row; no inter-annotator agreement is available.",
            "Reviewer audit is read-only; reviewer comments are stored separately from qrels.",
            "Record-level qrels and DOI mapping remain local and are not committed to Git.",
        ],
    }
    manifest_path = output_dir / f"{qrels_version}_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"qrels_file": str(qrels_path), "manifest_file": str(manifest_path), **manifest}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-dir", type=Path, default=Path("data_processed/g9_test_pool_current_14_q40_v1"))
    parser.add_argument("--output-dir", type=Path, default=Path("data_processed/g9_test_pool_current_14_q40_v1/unblinded_draft"))
    parser.add_argument("--qrels-version", default="qrels_test_current_14_q40_v1_draft_2026-12-18")
    args = parser.parse_args()
    print(json.dumps(export_qrels(args.base_dir, args.output_dir, args.qrels_version), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
