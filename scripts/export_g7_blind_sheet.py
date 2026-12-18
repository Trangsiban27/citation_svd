"""Export a blinded owner annotation sheet and a separately stored ID mapping."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import secrets
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source, strict=True))


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def export_blind_sheet(
    pool_path: Path,
    query_path: Path,
    output_dir: Path,
    mapping_dir: Path,
    query_set_id: str,
    pool_id: str,
) -> dict[str, Any]:
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục annotation đã có dữ liệu: {output_dir}")
    if mapping_dir.exists() and any(mapping_dir.iterdir()):
        raise FileExistsError(f"Thư mục mapping đã có dữ liệu: {mapping_dir}")
    pool_rows = read_csv(pool_path)
    queries = read_csv(query_path)
    query_map = {row["query_id"]: row for row in queries if row["split"] == "development"}
    if len(query_map) != 10 or {row["query_set_id"] for row in queries} != {query_set_id}:
        raise ValueError("Query CSV không khớp ID hoặc development split đã khóa.")
    if not pool_rows or any(row["split"] != "development" or row["pool_id"] != pool_id for row in pool_rows):
        raise ValueError("Pool phải chỉ chứa DOI development và đúng pool_id.")
    if any(row["query_id"] not in query_map for row in pool_rows):
        raise ValueError("Pool có query không thuộc 10 development query đã khóa.")
    pairs = {(row["query_id"], row["normalized_doi"]) for row in pool_rows}
    if len(pairs) != len(pool_rows):
        raise ValueError("Pool có cặp query–DOI trùng.")

    mapping_rows: list[dict[str, str]] = []
    screen_rows: list[dict[str, str]] = []
    shuffled = list(pool_rows)
    secrets.SystemRandom().shuffle(shuffled)
    for row in shuffled:
        blind_id = f"BI-{uuid.uuid4().hex[:12].upper()}"
        query = query_map[row["query_id"]]
        mapping_rows.append(
            {
                "blind_item_id": blind_id,
                "pool_id": pool_id,
                "query_id": row["query_id"],
                "information_need_id": row["information_need_id"],
                "normalized_doi": row["normalized_doi"],
            }
        )
        screen_rows.append(
            {
                "blind_item_id": blind_id,
                "query_text": query["query_text"],
                "information_need": query["information_need"],
                "title_clean": row["title_clean"],
            }
        )

    sheet_path = output_dir / "blind_screen_development.csv"
    mapping_path = mapping_dir / "blind_item_mapping.csv"
    write_csv(sheet_path, screen_rows,
              ["blind_item_id", "query_text", "information_need", "title_clean"])
    write_csv(mapping_path, mapping_rows,
              ["blind_item_id", "pool_id", "query_id", "information_need_id", "normalized_doi"])
    manifest = {
        "query_set_id": query_set_id,
        "pool_id": pool_id,
        "split": "development",
        "blind_item_count": len(screen_rows),
        "screen_file": sheet_path.name,
        "screen_sha256": sha256_file(sheet_path),
        "mapping_file": "../restricted_mapping/blind_item_mapping.csv",
        "mapping_sha256": sha256_file(mapping_path),
        "randomization": "secrets.SystemRandom.shuffle with UUID4 blind IDs; no deterministic seed",
        "screen_fields": ["blind_item_id", "query_text", "information_need", "title_clean"],
        "hidden_fields": ["query_id", "information_need_id", "normalized_doi", "system_id", "run_id", "rank", "score", "model"],
        "qrels_or_labels_created": False,
        "rel_rater2": "not present in screen; remains blank in official qrels",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "blind_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool", type=Path, required=True)
    parser.add_argument("--queries", type=Path, default=Path("queries/queries_current_14_v1.csv"))
    parser.add_argument("--query-set-id", required=True)
    parser.add_argument("--pool-id", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--mapping-dir", type=Path, required=True)
    args = parser.parse_args()
    result = export_blind_sheet(
        pool_path=args.pool,
        query_path=args.queries,
        output_dir=args.output_dir,
        mapping_dir=args.mapping_dir,
        query_set_id=args.query_set_id,
        pool_id=args.pool_id,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
