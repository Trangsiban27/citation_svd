"""Freeze the owner-directed test qrels draft as a versioned artifact."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


LABELS = {"0", "1", "2", "U"}
FIELDS = [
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


def freeze_qrels(
    draft_path: Path,
    draft_manifest_path: Path,
    output_dir: Path,
    expected_draft_sha256: str,
    approved_by: str,
    approved_at_utc: str,
    frozen_version: str,
    approval_time_note: str | None = None,
) -> dict[str, Any]:
    draft_path = draft_path.resolve()
    draft_manifest_path = draft_manifest_path.resolve()
    output_dir = output_dir.resolve()
    actual_hash = sha256_file(draft_path)
    if actual_hash != expected_draft_sha256:
        raise ValueError(f"Hash không khớp bản nháp được duyệt: {actual_hash}")
    draft_manifest = json.loads(draft_manifest_path.read_text(encoding="utf-8"))
    if draft_manifest.get("status") != "draft_owner_review_complete_pending_qrels_approval":
        raise ValueError("Qrels draft chưa được audit/hoàn tất owner action.")
    if draft_manifest.get("split") != "test" or draft_manifest.get("pool_id") != "POOL_TEST_current_14_q40_v1_tfidf_lsa_k50_top10":
        raise ValueError("Draft không thuộc test Pool A đã khóa.")
    if draft_manifest.get("qrels_sha256") != actual_hash or draft_manifest.get("row_count") != 585:
        raise ValueError("Hash hoặc số dòng draft không hợp lệ.")
    if draft_manifest.get("owner_action_pending_count") != 0:
        raise ValueError("Còn owner action đang chờ.")
    if draft_manifest.get("metrics_run") is not False or draft_manifest.get("test_used_for_k_selection") is not False:
        raise ValueError("Draft không xác nhận metrics chưa chạy hoặc test không dùng chọn k.")
    if not approved_by or not approved_at_utc or not frozen_version:
        raise ValueError("Thiếu thông tin phê duyệt/phiên bản frozen.")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục frozen qrels đã có dữ liệu: {output_dir}")

    with draft_path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if reader.fieldnames != FIELDS:
            raise ValueError(f"Schema qrels không đúng: {reader.fieldnames}")
        rows = list(reader)
    if len(rows) != 585:
        raise ValueError("Cần đúng 585 qrels rows để đóng băng.")
    pairs = {(row["query_id"], row["normalized_doi"]) for row in rows}
    blind_ids = {row["blind_item_id"] for row in rows}
    if len(pairs) != len(rows) or len(blind_ids) != len(rows):
        raise ValueError("Qrels có cặp query–DOI hoặc blind ID trùng.")
    for row in rows:
        if row["rel_final"] not in LABELS or row["rel_rater1"] not in LABELS:
            raise ValueError(f"Nhãn không hợp lệ: {row['blind_item_id']}")
        if row["rel_rater2"]:
            raise ValueError(f"rel_rater2 phải để trống: {row['blind_item_id']}")
        if row["qrels_version"] != draft_manifest["qrels_version"]:
            raise ValueError("Qrels row không đồng nhất phiên bản draft.")
        if not row["annotated_by"] or not row["annotated_at"] or row["evidence_source"] != "title_clean":
            raise ValueError(f"Metadata owner/evidence không hợp lệ: {row['blind_item_id']}")

    frozen_rows = [{**row, "qrels_version": frozen_version} for row in rows]
    frozen_at = datetime.now(timezone.utc).isoformat()
    output_dir.mkdir(parents=True, exist_ok=True)
    qrels_path = output_dir / f"{frozen_version}.csv"
    manifest_path = output_dir / f"{frozen_version}_manifest.json"
    with qrels_path.open("x", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(frozen_rows)
    manifest = {
        "qrels_version": frozen_version,
        "qrels_protocol_version": draft_manifest["qrels_protocol_version"],
        "query_set_id": draft_manifest["query_set_id"],
        "pool_id": draft_manifest["pool_id"],
        "split": "test",
        "status": "approved_frozen",
        "qrels_file": qrels_path.name,
        "row_count": len(frozen_rows),
        "label_counts": dict(sorted(Counter(row["rel_final"] for row in frozen_rows).items())),
        "row_protocol_counts": dict(sorted(Counter(row["qrels_protocol_version"] for row in frozen_rows).items())),
        "parent_draft_qrels_version": draft_manifest["qrels_version"],
        "parent_draft_qrels_sha256": actual_hash,
        "source_sha256": draft_manifest["source_sha256"],
        "qrels_sha256": sha256_file(qrels_path),
        "approved_by": approved_by,
        "approved_at_utc": approved_at_utc,
        "approval_time_note": approval_time_note or "Timestamp recorded when applying the owner's explicit approval; message arrival time was not separately captured.",
        "frozen_by": "Codex, following the owner's instruction 'Tiếp tục' interpreted as authorization to freeze and proceed",
        "frozen_at_utc": frozen_at,
        "metrics_run": False,
        "test_used_for_k_selection": False,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"qrels_file": str(qrels_path), "manifest_file": str(manifest_path), **manifest}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft", type=Path, required=True)
    parser.add_argument("--draft-manifest", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--expected-draft-sha256", required=True)
    parser.add_argument("--approved-by", required=True)
    parser.add_argument("--approved-at-utc", required=True)
    parser.add_argument("--approval-time-note")
    parser.add_argument("--frozen-version", default="qrels_test_current_14_q40_v1_2026-12-18")
    args = parser.parse_args()
    result = freeze_qrels(
        args.draft, args.draft_manifest, args.output_dir, args.expected_draft_sha256,
        args.approved_by, args.approved_at_utc, args.frozen_version, args.approval_time_note,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
