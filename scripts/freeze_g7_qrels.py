"""Freeze an owner-approved G7 development qrels draft as a new version."""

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


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if reader.fieldnames != FIELDS:
            raise ValueError(f"Schema qrels không đúng: {reader.fieldnames}")
        return list(reader)


def freeze_qrels(
    draft_path: Path,
    draft_manifest_path: Path,
    output_dir: Path,
    expected_draft_sha256: str,
    approved_by: str,
    approved_at_utc: str,
    frozen_version: str,
) -> dict[str, Any]:
    draft_path = draft_path.resolve()
    draft_manifest_path = draft_manifest_path.resolve()
    output_dir = output_dir.resolve()
    actual_sha256 = sha256_file(draft_path)
    if actual_sha256 != expected_draft_sha256:
        raise ValueError(f"Hash không khớp bản nháp được duyệt: {actual_sha256}")
    draft_manifest = json.loads(draft_manifest_path.read_text(encoding="utf-8"))
    if draft_manifest.get("status") != "draft_owner_review_complete_pending_qrels_approval":
        raise ValueError("Manifest không ở trạng thái qrels draft đang chờ duyệt.")
    if draft_manifest.get("qrels_sha256") != actual_sha256:
        raise ValueError("Hash trong manifest draft không khớp file.")
    if draft_manifest.get("owner_action_pending_count") != 0:
        raise ValueError("Còn owner action chờ xử lý.")
    if not approved_by or not approved_at_utc:
        raise ValueError("Thiếu thông tin phê duyệt của chủ dự án.")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục frozen qrels đã có dữ liệu: {output_dir}")

    rows = read_csv(draft_path)
    if len(rows) != draft_manifest["row_count"]:
        raise ValueError("Số dòng qrels không khớp manifest draft.")
    pairs = {(row["query_id"], row["normalized_doi"]) for row in rows}
    if len(pairs) != len(rows):
        raise ValueError("Qrels draft có cặp query–DOI trùng.")
    for row in rows:
        if row["rel_final"] not in LABELS or row["rel_rater1"] not in LABELS:
            raise ValueError(f"Nhãn không hợp lệ cho {row['blind_item_id']}.")
        if row["rel_rater2"]:
            raise ValueError(f"rel_rater2 phải để trống cho {row['blind_item_id']}.")
        if row["qrels_version"] != draft_manifest["qrels_version"]:
            raise ValueError("Qrels row không đồng nhất phiên bản draft.")

    frozen_rows = [{**row, "qrels_version": frozen_version} for row in rows]
    frozen_at = datetime.now(timezone.utc).isoformat()
    output_dir.mkdir(parents=True, exist_ok=True)
    qrels_path = output_dir / f"{frozen_version}.csv"
    manifest_path = output_dir / f"{frozen_version}_manifest.json"
    with qrels_path.open("x", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(frozen_rows)

    frozen_manifest = {
        "qrels_version": frozen_version,
        "qrels_protocol_version": draft_manifest["qrels_protocol_version"],
        "query_set_id": draft_manifest["query_set_id"],
        "pool_id": draft_manifest["pool_id"],
        "split": "development",
        "status": "approved_frozen",
        "qrels_file": qrels_path.name,
        "row_count": len(frozen_rows),
        "label_counts": dict(sorted(Counter(row["rel_final"] for row in frozen_rows).items())),
        "row_protocol_counts": dict(sorted(Counter(row["qrels_protocol_version"] for row in frozen_rows).items())),
        "parent_draft_qrels_version": draft_manifest["qrels_version"],
        "parent_draft_qrels_sha256": actual_sha256,
        "source_sha256": draft_manifest["source_sha256"],
        "qrels_sha256": sha256_file(qrels_path),
        "approved_by": approved_by,
        "approved_at_utc": approved_at_utc,
        "approval_time_note": "Timestamp recorded when applying the owner's explicit approval; message arrival time was not separately captured.",
        "frozen_by": "Codex, at the project owner's explicit direction",
        "frozen_at_utc": frozen_at,
        "metrics_run": False,
        "test_used": False,
    }
    manifest_path.write_text(json.dumps(frozen_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"qrels_file": str(qrels_path), "manifest_file": str(manifest_path), **frozen_manifest}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft", type=Path, required=True)
    parser.add_argument("--draft-manifest", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--expected-draft-sha256", required=True)
    parser.add_argument("--approved-by", required=True)
    parser.add_argument("--approved-at-utc", required=True)
    parser.add_argument("--frozen-version", required=True)
    args = parser.parse_args()
    print(json.dumps(freeze_qrels(
        args.draft, args.draft_manifest, args.output_dir, args.expected_draft_sha256,
        args.approved_by, args.approved_at_utc, args.frozen_version,
    ), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
