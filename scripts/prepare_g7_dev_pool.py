"""Rank approved development queries and create the shared DOI pool (no qrels)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from retrieve_query import retrieve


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
    with path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def prepare_pool(
    query_path: Path,
    index_dir: Path,
    corpus_dir: Path,
    candidate_models: dict[int, Path],
    output_dir: Path,
    query_set_id: str,
    code_commit: str,
    top_k: int = 10,
) -> dict[str, Any]:
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục đầu ra đã có dữ liệu: {output_dir}")
    queries = read_csv(query_path)
    if len(queries) != 40 or {row["query_set_id"] for row in queries} != {query_set_id}:
        raise ValueError("CSV không khớp query_set_id đã khóa hoặc không có đúng 40 query.")
    if any(row["approval_status"] != "approved" or row["review_status"] != "approved" for row in queries):
        raise ValueError("Chỉ nhận query set có approval/review status approved.")
    development = [row for row in queries if row["split"] == "development"]
    test = [row for row in queries if row["split"] == "test"]
    if len(development) != 10 or len(test) != 30:
        raise ValueError("Query set phải có 10 development và 30 test.")
    if sorted(candidate_models) != [25, 50, 100, 200]:
        raise ValueError("Cần đủ và chỉ đủ các ứng viên k=25, 50, 100, 200.")

    index_meta = json.loads((index_dir / "tfidf_metadata.json").read_text(encoding="utf-8"))
    matrix_shape = index_meta["shape_X_document_by_term"]
    for k in candidate_models:
        if k >= min(matrix_shape):
            raise ValueError(f"k={k} không hợp lệ với shape TF-IDF {matrix_shape}.")

    output_dir.mkdir(parents=True, exist_ok=True)
    lsa_dirs = {k: path for k, path in candidate_models.items()}
    ranking_rows: list[dict[str, Any]] = []
    run_rows: list[dict[str, Any]] = []
    query_diag_rows: list[dict[str, Any]] = []
    sources_by_pair: dict[tuple[str, str], list[dict[str, Any]]] = {}
    titles: dict[tuple[str, str], str] = {}
    query_metadata = {
        row["query_id"]: {
            "information_need_id": row["information_need_id"],
            "information_need": row["information_need"],
            "query_text": row["query_text"],
            "category": row["category"],
        }
        for row in development
    }
    systems: list[tuple[str, str, Path | None]] = [("E1_T0", "tfidf", None)]
    systems.extend((f"E1_T1_k{k}", "lsa", lsa_dirs[k]) for k in sorted(lsa_dirs))

    for system_id, method, lsa_dir in systems:
        config_path = None
        k: int | None = None
        if lsa_dir is not None:
            k = int(lsa_dir.name.rsplit("k", 1)[-1])
            config_path = Path("config") / f"svd_dev_candidate_k{k}.json"
        run_id = f"{system_id}_dev_{query_set_id}_top{top_k}"
        started = datetime.now(timezone.utc).isoformat()
        for query in development:
            result = retrieve(
                query=query["query_text"],
                method=method,
                top_k=top_k,
                index_dir=index_dir,
                corpus_dir=corpus_dir,
                lsa_dir=lsa_dir or next(iter(lsa_dirs.values())),
            )
            query_diag_rows.append(
                {
                    "run_id": run_id,
                    "query_id": query["query_id"],
                    "status": result["status"],
                    **result.get("diagnostics", {}),
                }
            )
            for item in result.get("results", []):
                doi = str(item["normalized_doi"])
                key = (query["query_id"], doi)
                title = str(item["title"])
                prior_title = titles.setdefault(key, title)
                if prior_title != title:
                    raise ValueError(f"Title không nhất quán giữa các ranking cho {key}.")
                ranking_rows.append(
                    {
                        "run_id": run_id,
                        "system_id": system_id,
                        "k": k if k is not None else "",
                        "query_id": query["query_id"],
                        "normalized_doi": doi,
                        "rank": int(item["rank"]),
                        "score": float(item["score"]),
                        "title_clean": title,
                    }
                )
                sources_by_pair.setdefault(key, []).append(
                    {"source_run_id": run_id, "source_rank": int(item["rank"])}
                )
        run_rows.append(
            {
                "experiment_id": "E1",
                "run_id": run_id,
                "system_id": system_id,
                "method": method,
                "k": k if k is not None else "",
                "selection_status": "development_candidate_unselected",
                "corpus_id": index_meta["scope"],
                "corpus_doi_sha256": index_meta["corpus_doi_list_sha256"],
                "tfidf_config_sha256": index_meta["tfidf_config_sha256"],
                "svd_config_sha256": sha256_file(config_path) if config_path else "",
                "query_set_id": query_set_id,
                "query_set_sha256": sha256_file(query_path),
                "code_commit": code_commit,
                "top_k": top_k,
                "query_count": len(development),
                "run_utc": started,
            }
        )

    pool_id = f"POOL_DEV_{query_set_id}_tfidf_lsa_k25_50_100_200_top{top_k}"
    pool_rows = []
    source_rows = []
    for (query_id, doi), sources in sorted(sources_by_pair.items()):
        pool_rows.append(
            {
                "pool_id": pool_id,
                "query_set_id": query_set_id,
                "split": "development",
                "query_id": query_id,
                "information_need_id": query_metadata[query_id]["information_need_id"],
                "normalized_doi": doi,
                "title_clean": titles[(query_id, doi)],
                "source_run_count": len(sources),
            }
        )
        for source in sorted(sources, key=lambda row: (row["source_run_id"], row["source_rank"])):
            source_rows.append(
                {
                    "pool_id": pool_id,
                    "query_id": query_id,
                    "normalized_doi": doi,
                    **source,
                }
            )

    write_csv(output_dir / "rankings.csv", ranking_rows,
              ["run_id", "system_id", "k", "query_id", "normalized_doi", "rank", "score", "title_clean"])
    write_csv(output_dir / "runs.csv", run_rows,
              ["experiment_id", "run_id", "system_id", "method", "k", "selection_status", "corpus_id", "corpus_doi_sha256", "tfidf_config_sha256", "svd_config_sha256", "query_set_id", "query_set_sha256", "code_commit", "top_k", "query_count", "run_utc"])
    write_csv(output_dir / "pool.csv", pool_rows,
              ["pool_id", "query_set_id", "split", "query_id", "information_need_id", "normalized_doi", "title_clean", "source_run_count"])
    write_csv(output_dir / "pool_sources.csv", source_rows,
              ["pool_id", "query_id", "normalized_doi", "source_run_id", "source_rank"])
    write_csv(output_dir / "query_diagnostics.csv", query_diag_rows,
              ["run_id", "query_id", "status", "unigram_count", "unigram_oov_count", "unigram_oov_terms", "unigram_coverage", "unique_unigram_count", "unique_unigram_oov_count", "unique_unigram_oov_terms", "unique_unigram_coverage", "feature_count", "feature_oov_count", "feature_oov_terms", "feature_coverage", "tfidf_query_zero", "lsa_query_zero"])
    manifest = {
        "pool_id": pool_id,
        "query_set_id": query_set_id,
        "query_set_sha256": sha256_file(query_path),
        "split": "development",
        "test_queries_used": False,
        "candidate_systems": [row["system_id"] for row in run_rows],
        "candidate_ks": [25, 50, 100, 200],
        "candidate_k_selection": "none; all values remain unselected",
        "top_k": top_k,
        "ranking_rows": len(ranking_rows),
        "unique_query_doi_pairs": len(pool_rows),
        "pool_source_rows": len(source_rows),
        "query_count": len(development),
        "corpus_id": index_meta["scope"],
        "corpus_doi_sha256": index_meta["corpus_doi_list_sha256"],
        "tfidf_matrix_sha256": index_meta["tfidf_matrix_sha256"],
        "code_commit": code_commit,
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "qrels_created": False,
        "relevance_labels_created": False,
        "files": {
            name: sha256_file(output_dir / name)
            for name in ["rankings.csv", "runs.csv", "pool.csv", "pool_sources.csv", "query_diagnostics.csv"]
        },
    }
    (output_dir / "pool_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queries", type=Path, default=Path("queries/queries_current_14_v1.csv"))
    parser.add_argument("--query-set-id", required=True)
    parser.add_argument("--index-dir", type=Path, default=Path("/data/processed/tfidf_current_14_v1_checked"))
    parser.add_argument("--corpus-dir", type=Path, default=Path("/data/processed/corpus_title_current_14_v1"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--code-commit", required=True)
    parser.add_argument("--lsa-k25", type=Path, required=True)
    parser.add_argument("--lsa-k50", type=Path, required=True)
    parser.add_argument("--lsa-k100", type=Path, required=True)
    parser.add_argument("--lsa-k200", type=Path, required=True)
    args = parser.parse_args()
    manifest = prepare_pool(
        query_path=args.queries,
        index_dir=args.index_dir,
        corpus_dir=args.corpus_dir,
        candidate_models={
            25: args.lsa_k25,
            50: args.lsa_k50,
            100: args.lsa_k100,
            200: args.lsa_k200,
        },
        output_dir=args.output_dir,
        query_set_id=args.query_set_id,
        code_commit=args.code_commit,
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
