"""Đo độ phủ/OOV của query nháp trước khi xem thứ hạng retrieval."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import joblib
import numpy as np

from retrieve_query import query_diagnostics


REQUIRED_COLUMNS = {
    "query_id",
    "information_need_id",
    "information_need",
    "query_text",
    "category",
    "language",
    "split",
    "author",
    "editor",
    "reviewed_by",
    "reviewed_at",
    "review_status",
    "approval_status",
    "approved_by",
    "approved_at",
    "creation_method",
    "query_set_id",
    "frozen_at",
    "draft_status",
}
EXPECTED_COUNTS = {
    ("development", "L"): 4,
    ("development", "P"): 3,
    ("development", "S"): 3,
    ("test", "L"): 10,
    ("test", "P"): 10,
    ("test", "S"): 10,
}


def read_draft(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        rows = list(reader)
        columns = set(reader.fieldnames or [])
    missing = REQUIRED_COLUMNS - columns
    if missing:
        raise ValueError(f"Thiếu trường trong query draft: {sorted(missing)}")
    return rows


def audit(draft_path: Path, vectorizer_path: Path, lsa_model_path: Path, output_path: Path) -> dict[str, Any]:
    rows = read_draft(draft_path)
    if len(rows) != 40:
        raise ValueError(f"Query draft cần 40 dòng, nhận {len(rows)}.")
    if len({row["query_id"] for row in rows}) != len(rows):
        raise ValueError("query_id bị trùng.")
    if any(row["frozen_at"].strip() or row["draft_status"] != "needs_owner_review" for row in rows):
        raise ValueError("Query draft phải chưa khóa và đang chờ chủ dự án duyệt.")
    if any(
        row["author"] != "Codex (AI-generated draft)"
        or row["editor"] not in {"Codex (AI-assisted draft)", "Codex (AI-assisted revision)"}
        or row["reviewed_by"] != "Trangsiban27"
        or row["review_status"] != "changes_requested"
        or row["approval_status"] != "awaiting_owner_approval"
        or row["approved_by"].strip()
        or row["approved_at"].strip()
        for row in rows
    ):
        raise ValueError("Metadata tác giả, review và phê duyệt chưa phản ánh đúng trạng thái bản nháp.")
    need_splits: dict[str, set[str]] = defaultdict(set)
    counts: Counter[tuple[str, str]] = Counter()
    for row in rows:
        need_splits[row["information_need_id"]].add(row["split"])
        counts[(row["split"], row["category"])] += 1
    if any(len(splits) > 1 for splits in need_splits.values()):
        raise ValueError("Một information_need_id xuất hiện ở nhiều split.")
    if dict(counts) != EXPECTED_COUNTS:
        raise ValueError(f"Phân bổ split/category không khớp v6: {dict(counts)}")

    vectorizer = joblib.load(vectorizer_path)
    svd = joblib.load(lsa_model_path)
    output_rows: list[dict[str, Any]] = []
    tfidf_zero_count = 0
    lsa_zero_count = 0
    coverage_values: list[float] = []
    for row in rows:
        query = row["query_text"]
        query_vector = vectorizer.transform([query]).tocsr()
        details = query_diagnostics(vectorizer, query)
        tfidf_zero = query_vector.nnz == 0
        projected_norm = None
        lsa_zero = None
        if tfidf_zero:
            tfidf_zero_count += 1
        else:
            projected = np.asarray(svd.transform(query_vector)).ravel()
            projected_norm = float(np.linalg.norm(projected))
            lsa_zero = projected_norm <= 1e-12
            lsa_zero_count += int(lsa_zero)
        coverage = details["feature_coverage"]
        if coverage is not None:
            coverage_values.append(float(coverage))
        output_rows.append(
            {
                "query_id": row["query_id"],
                "information_need_id": row["information_need_id"],
                "split": row["split"],
                "category": row["category"],
                "unigram_count": details["unigram_count"],
                "unigram_oov_count": details["unigram_oov_count"],
                "unigram_coverage": details["unigram_coverage"],
                "unique_unigram_count": details["unique_unigram_count"],
                "unique_unigram_oov_count": details["unique_unigram_oov_count"],
                "unique_unigram_coverage": details["unique_unigram_coverage"],
                "feature_count": details["feature_count"],
                "feature_oov_count": details["feature_oov_count"],
                "feature_coverage": details["feature_coverage"],
                "tfidf_query_zero": tfidf_zero,
                "lsa_query_zero": lsa_zero,
                "lsa_projected_query_norm": projected_norm,
                "unigram_oov_terms": "|".join(details["unigram_oov_terms"]),
                "feature_oov_terms": "|".join(details["feature_oov_terms"]),
            }
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=list(output_rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(output_rows)

    summary = {
        "draft_query_count": len(rows),
        "queries_by_split_category": {f"{split}_{category}": count for (split, category), count in sorted(counts.items())},
        "information_need_count": len(need_splits),
        "owner_reviewed_by": "Trangsiban27",
        "review_status": "changes_requested",
        "approval_status": "awaiting_owner_approval",
        "tfidf_query_zero_count": tfidf_zero_count,
        "lsa_query_zero_count_among_nonzero_tfidf": lsa_zero_count,
        "feature_coverage_min": min(coverage_values) if coverage_values else None,
        "feature_coverage_mean": float(np.mean(coverage_values)) if coverage_values else None,
        "feature_coverage_max": max(coverage_values) if coverage_values else None,
        "retrieval_rankings_created": False,
        "relevance_labels_created": False,
        "query_set_frozen": False,
        "output_path": str(output_path),
    }
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Kiểm tra độ phủ query nháp, không tạo ranking hoặc qrels.")
    parser.add_argument("--draft", type=Path, default=Path("queries/queries_draft_current_14.csv"))
    parser.add_argument("--vectorizer", type=Path, default=Path("/data/processed/tfidf_current_14_v1_checked/tfidf_vectorizer.joblib"))
    parser.add_argument("--lsa-model", type=Path, default=Path("/data/processed/lsa_current_14_k100_pilot/lsa_model.joblib"))
    parser.add_argument("--output", type=Path, default=Path("/data/processed/query_draft_diagnostics_current_14_v1.csv"))
    args = parser.parse_args()
    print(json.dumps(audit(args.draft, args.vectorizer, args.lsa_model, args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
