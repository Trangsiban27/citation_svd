"""Validate completed blind owner judgments and export a local draft qrels file."""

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


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    with path.open("x", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def export_qrels(base_dir: Path, output_dir: Path) -> dict[str, Any]:
    base_dir = base_dir.resolve()
    output_dir = output_dir.resolve()
    annotation_dir = base_dir / "owner_annotation"
    paths = {
        "pool": base_dir / "pool.csv",
        "mapping": base_dir / "restricted_mapping" / "blind_item_mapping.csv",
        "blind_manifest": annotation_dir / "blind_manifest.json",
        "screen": annotation_dir / "blind_screen_development.csv",
        "judgments": annotation_dir / "owner_judgments.csv",
        "change_log": annotation_dir / "owner_change_log_blinded.csv",
        "review_log": annotation_dir / "owner_review_log_blinded.csv",
        "review_manifest": annotation_dir / "owner_review_manifest.json",
    }
    for path in paths.values():
        if not path.is_file():
            raise FileNotFoundError(f"Thiếu artifact cần thiết: {path}")
    if output_dir == annotation_dir or output_dir == base_dir / "restricted_mapping":
        raise ValueError("Qrels unblind phải được lưu ngoài annotation và restricted_mapping.")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục output đã có dữ liệu: {output_dir}")

    blind_manifest = read_json(paths["blind_manifest"])
    review_manifest = read_json(paths["review_manifest"])
    expected_blind_hashes = {
        "screen": blind_manifest["screen_sha256"],
        "mapping": blind_manifest["mapping_sha256"],
        "judgments": review_manifest["current_judgments_sha256"],
        "change_log": review_manifest["owner_change_log_sha256"],
        "review_log": review_manifest["review_log_sha256"],
    }
    for key, expected in expected_blind_hashes.items():
        actual = sha256_file(paths[key])
        if actual != expected:
            raise ValueError(f"SHA-256 {key} không khớp manifest: {actual}")

    pool, _ = read_csv(paths["pool"])
    mapping, mapping_fields = read_csv(paths["mapping"])
    screen, _ = read_csv(paths["screen"])
    judgments, _ = read_csv(paths["judgments"])
    changes, _ = read_csv(paths["change_log"])
    reviews, _ = read_csv(paths["review_log"])
    if "blind_item_id" not in mapping_fields:
        raise ValueError("Mapping thiếu blind_item_id.")

    pool_id = blind_manifest["pool_id"]
    query_set_id = blind_manifest["query_set_id"]
    if blind_manifest["split"] != "development":
        raise ValueError("Chỉ được xuất qrels development ở task này.")
    if review_manifest["pool_id"] != pool_id or review_manifest["qrels_protocol_version"] != "QREL-ONE-HUMAN-AUDIT-v1.2":
        raise ValueError("Review manifest không khớp pool/protocol đã duyệt.")
    if review_manifest["owner_action_pending_count"] != 0:
        raise ValueError("Còn owner action chưa xử lý; chưa được unblind qrels.")

    def unique_index(rows: list[dict[str, str]], key: str, name: str) -> dict[str, dict[str, str]]:
        indexed = {row[key]: row for row in rows}
        if len(indexed) != len(rows):
            raise ValueError(f"{name} có {key} trùng.")
        return indexed

    screen_by_id = unique_index(screen, "blind_item_id", "Screen")
    mapping_by_id = unique_index(mapping, "blind_item_id", "Mapping")
    judgments_by_id = unique_index(judgments, "blind_item_id", "Judgments")
    reviews_by_id = unique_index(reviews, "blind_item_id", "Review log")
    if not (set(screen_by_id) == set(mapping_by_id) == set(judgments_by_id) == set(reviews_by_id)):
        raise ValueError("Screen, mapping, judgments và review log không khớp blind ID.")
    if len(mapping) != blind_manifest["blind_item_count"] or len(mapping) != review_manifest["judgment_count_reviewed"]:
        raise ValueError("Số dòng mapping không khớp manifest.")

    pool_pairs = {(row["query_id"], row["normalized_doi"]) for row in pool}
    mapped_pairs = {(row["query_id"], row["normalized_doi"]) for row in mapping}
    if len(pool_pairs) != len(pool) or len(mapped_pairs) != len(mapping):
        raise ValueError("Pool hoặc mapping có cặp query–DOI trùng.")
    if pool_pairs != mapped_pairs or len(pool_pairs) != len(mapping):
        raise ValueError("Mapping không bao phủ chính xác các cặp query–DOI trong pool.")
    if any(row["pool_id"] != pool_id for row in mapping):
        raise ValueError("Mapping có pool_id không khớp.")

    outcome_counts = Counter(row["review_outcome"] for row in reviews)
    flagged = [row for row in reviews if row["review_outcome"] != "no_issue"]
    if len(flagged) != 20 or any(not row["owner_action"] for row in flagged):
        raise ValueError("Owner action chưa ghi đủ cho 20 outcome bị gắn cờ.")
    if review_manifest["owner_actions_recorded_count"] != len(flagged):
        raise ValueError("Owner action count trong manifest không đúng.")

    changes_by_id: dict[str, list[dict[str, str]]] = defaultdict(list)
    change_event_ids: set[str] = set()
    for event in changes:
        if event["change_event_id"] in change_event_ids:
            raise ValueError("Change log có event ID trùng.")
        change_event_ids.add(event["change_event_id"])
        if event["field_changed"] != "rel_final" or event["old_value"] not in LABELS or event["new_value"] not in LABELS:
            raise ValueError("Change log có thay đổi/nhãn không hợp lệ.")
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
                "qrels_version": review_manifest["qrels_version"],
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
    qrels_path = output_dir / "qrels_dev_current_14_q40_v1_draft_2026-12-18.csv"
    write_csv(qrels_path, qrels, QRELS_FIELDS)
    manifest = {
        "qrels_version": review_manifest["qrels_version"],
        "qrels_protocol_version": "QREL-ONE-HUMAN-AUDIT-v1.2",
        "query_set_id": query_set_id,
        "pool_id": pool_id,
        "split": "development",
        "status": "draft_owner_review_complete_pending_qrels_approval",
        "qrels_file": qrels_path.name,
        "row_count": len(qrels),
        "label_counts": dict(sorted(Counter(row["rel_final"] for row in qrels).items())),
        "owner_action_count": len(flagged),
        "owner_action_pending_count": 0,
        "review_outcome_counts": dict(sorted(outcome_counts.items())),
        "source_sha256": {key: sha256_file(path) for key, path in paths.items()},
        "qrels_sha256": sha256_file(qrels_path),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "approved_by": None,
        "approved_at_utc": None,
        "frozen_at_utc": None,
        "metrics_run": False,
        "test_used": False,
        "notes": [
            "Draft unblinded after owner resolved all reviewer-flagged outcomes.",
            "rel_rater2 is blank for every row; no agreement statistic is available.",
            "Record-level qrels and DOI mapping remain local and are not committed to Git.",
        ],
    }
    manifest_path = output_dir / "qrels_dev_current_14_q40_v1_draft_2026-12-18_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"qrels_file": str(qrels_path), "manifest_file": str(manifest_path), **manifest}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path("data_processed/g7_dev_pool_current_14_q40_v1"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data_processed/g7_dev_pool_current_14_q40_v1/unblinded_draft"),
    )
    args = parser.parse_args()
    print(json.dumps(export_qrels(args.base_dir, args.output_dir), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
