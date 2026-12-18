"""Rank the locked E1 systems on approved test queries and build blinded Pool A."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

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
    with path.open("x", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def prepare_test_pool(
    queries_path: Path,
    lock_path: Path,
    index_dir: Path,
    corpus_dir: Path,
    lsa_dir: Path,
    output_dir: Path,
    query_set_id: str,
    code_commit: str,
) -> dict[str, Any]:
    queries_path = queries_path.resolve()
    lock_path = lock_path.resolve()
    index_dir = index_dir.resolve()
    corpus_dir = corpus_dir.resolve()
    lsa_dir = lsa_dir.resolve()
    output_dir = output_dir.resolve()
    for path in (queries_path, lock_path, index_dir / "tfidf_metadata.json", corpus_dir / "corpus_manifest.csv", lsa_dir / "lsa_metadata.json"):
        if not path.is_file():
            raise FileNotFoundError(f"Thiếu input: {path}")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục đầu ra đã có dữ liệu: {output_dir}")

    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    if lock.get("status") != "locked_before_test" or lock.get("test_guard", {}).get("test_metrics_run_at_lock") is not False:
        raise ValueError("Chỉ nhận config lock hợp lệ trước khi chạy test.")
    if lock.get("queries", {}).get("query_set_id") != query_set_id:
        raise ValueError("query_set_id không khớp config lock.")
    if sha256_file(queries_path) != lock["queries"]["sha256"]:
        raise ValueError("Query CSV không khớp hash đã khóa.")
    if sha256_file(Path(lock["svd"]["svd_config_path"])) != lock["svd"]["svd_config_sha256"]:
        raise ValueError("SVD config không khớp hash đã khóa.")

    index_meta = json.loads((index_dir / "tfidf_metadata.json").read_text(encoding="utf-8"))
    if index_meta.get("scope") != lock["corpus"]["corpus_id"]:
        raise ValueError("TF-IDF index không khớp corpus_id đã khóa.")
    for actual, expected, label in (
        (index_meta.get("corpus_doi_list_sha256"), lock["corpus"]["corpus_doi_sha256"], "DOI list"),
        (index_meta.get("tfidf_config_sha256"), lock["tfidf"]["tfidf_config_sha256"], "TF-IDF config"),
        (index_meta.get("tfidf_matrix_sha256"), lock["corpus"]["tfidf_matrix_sha256"], "TF-IDF matrix"),
        (index_meta.get("tfidf_index_map_sha256"), lock["corpus"]["tfidf_index_map_sha256"], "TF-IDF index map"),
    ):
        if actual != expected:
            raise ValueError(f"{label} không khớp config lock.")
    lsa_meta = json.loads((lsa_dir / "lsa_metadata.json").read_text(encoding="utf-8"))
    if lsa_meta.get("config_sha256") != lock["svd"]["svd_config_sha256"] or lsa_meta.get("k") != lock["svd"]["selected_k"]:
        raise ValueError("LSA model không khớp cấu hình đã khóa.")
    if lsa_meta.get("input_matrix_sha256") != lock["corpus"]["tfidf_matrix_sha256"]:
        raise ValueError("LSA model được fit trên ma trận khác với config lock.")

    queries = read_csv(queries_path)
    if len(queries) != 40 or {row["query_set_id"] for row in queries} != {query_set_id}:
        raise ValueError("Query CSV không khớp query set đã khóa.")
    if any(row["approval_status"] != "approved" or row["review_status"] != "approved" for row in queries):
        raise ValueError("Query set chưa được duyệt hoàn toàn.")
    test_queries = [row for row in queries if row["split"] == "test"]
    if len(test_queries) != 30:
        raise ValueError(f"Cần đúng 30 test query, hiện có {len(test_queries)}.")
    if len({row["query_id"] for row in test_queries}) != 30:
        raise ValueError("test query_id bị trùng.")

    run_ids = lock["run_ids"]
    systems = [
        ("E1_T0", "tfidf", run_ids["baseline_test"]),
        ("E1_T1_k50", "lsa", run_ids["lsa_test"]),
    ]
    started = datetime.now(timezone.utc).isoformat()
    ranking_rows: list[dict[str, Any]] = []
    diagnostics_rows: list[dict[str, Any]] = []
    run_rows: list[dict[str, Any]] = []
    sources_by_pair: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    titles_by_pair: dict[tuple[str, str], str] = {}
    query_by_id = {row["query_id"]: row for row in test_queries}

    for system_id, method, run_id in systems:
        for query in test_queries:
            result = retrieve(
                query=query["query_text"],
                method=method,
                top_k=int(lock["pooling"]["top_k_per_system"]),
                index_dir=index_dir,
                corpus_dir=corpus_dir,
                lsa_dir=lsa_dir,
            )
            diagnostics = result.get("diagnostics", {})
            diagnostics_rows.append(
                {
                    "run_id": run_id,
                    "system_id": system_id,
                    "query_id": query["query_id"],
                    "category": query["category"],
                    "status": result["status"],
                    "unigram_count": diagnostics.get("unigram_count", ""),
                    "unigram_oov_count": diagnostics.get("unigram_oov_count", ""),
                    "unigram_oov_terms": json.dumps(diagnostics.get("unigram_oov_terms", []), ensure_ascii=False),
                    "unigram_coverage": diagnostics.get("unigram_coverage", ""),
                    "feature_count": diagnostics.get("feature_count", ""),
                    "feature_oov_count": diagnostics.get("feature_oov_count", ""),
                    "feature_oov_terms": json.dumps(diagnostics.get("feature_oov_terms", []), ensure_ascii=False),
                    "feature_coverage": diagnostics.get("feature_coverage", ""),
                    "tfidf_query_zero": diagnostics.get("tfidf_query_zero", ""),
                    "lsa_query_zero": diagnostics.get("lsa_query_zero", ""),
                }
            )
            for item in result.get("results", []):
                doi = str(item["normalized_doi"])
                key = (query["query_id"], doi)
                title = str(item["title"])
                previous = titles_by_pair.setdefault(key, title)
                if previous != title:
                    raise ValueError(f"Title không nhất quán giữa ranking cho {key}.")
                ranking_rows.append(
                    {
                        "run_id": run_id,
                        "system_id": system_id,
                        "k": 50 if method == "lsa" else "",
                        "query_id": query["query_id"],
                        "normalized_doi": doi,
                        "rank": int(item["rank"]),
                        "score": float(item["score"]),
                        "title_clean": title,
                    }
                )
                sources_by_pair[key].append({"source_run_id": run_id, "source_rank": int(item["rank"])})
        run_rows.append(
            {
                "experiment_id": "E1",
                "run_id": run_id,
                "system_id": system_id,
                "method": method,
                "k": 50 if method == "lsa" else "",
                "selection_status": "locked_for_test",
                "corpus_id": lock["corpus"]["corpus_id"],
                "corpus_doi_sha256": lock["corpus"]["corpus_doi_sha256"],
                "tfidf_config_sha256": lock["tfidf"]["tfidf_config_sha256"],
                "svd_config_sha256": lock["svd"]["svd_config_sha256"] if method == "lsa" else "",
                "query_set_id": query_set_id,
                "query_set_sha256": sha256_file(queries_path),
                "config_lock_sha256": sha256_file(lock_path),
                "code_commit": code_commit,
                "top_k": lock["pooling"]["top_k_per_system"],
                "query_count": len(test_queries),
                "run_utc": started,
            }
        )

    pool_id = lock["pooling"]["pool_id_template"]
    pool_rows: list[dict[str, Any]] = []
    pool_sources: list[dict[str, Any]] = []
    for (query_id, doi), sources in sorted(sources_by_pair.items()):
        query = query_by_id[query_id]
        pool_rows.append(
            {
                "pool_id": pool_id,
                "query_set_id": query_set_id,
                "split": "test",
                "query_id": query_id,
                "category": query["category"],
                "information_need_id": query["information_need_id"],
                "normalized_doi": doi,
                "title_clean": titles_by_pair[(query_id, doi)],
                "source_run_count": len(sources),
            }
        )
        for source in sorted(sources, key=lambda row: (row["source_run_id"], row["source_rank"])):
            pool_sources.append({"pool_id": pool_id, "query_id": query_id, "normalized_doi": doi, **source})

    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "rankings.csv", ranking_rows,
              ["run_id", "system_id", "k", "query_id", "normalized_doi", "rank", "score", "title_clean"])
    write_csv(output_dir / "runs.csv", run_rows,
              ["experiment_id", "run_id", "system_id", "method", "k", "selection_status", "corpus_id", "corpus_doi_sha256", "tfidf_config_sha256", "svd_config_sha256", "query_set_id", "query_set_sha256", "config_lock_sha256", "code_commit", "top_k", "query_count", "run_utc"])
    write_csv(output_dir / "pool.csv", pool_rows,
              ["pool_id", "query_set_id", "split", "query_id", "category", "information_need_id", "normalized_doi", "title_clean", "source_run_count"])
    write_csv(output_dir / "pool_sources.csv", pool_sources,
              ["pool_id", "query_id", "normalized_doi", "source_run_id", "source_rank"])
    write_csv(output_dir / "query_diagnostics.csv", diagnostics_rows,
              ["run_id", "system_id", "query_id", "category", "status", "unigram_count", "unigram_oov_count", "unigram_oov_terms", "unigram_coverage", "feature_count", "feature_oov_count", "feature_oov_terms", "feature_coverage", "tfidf_query_zero", "lsa_query_zero"])
    manifest = {
        "pool_id": pool_id,
        "query_set_id": query_set_id,
        "query_set_sha256": sha256_file(queries_path),
        "config_lock_sha256": sha256_file(lock_path),
        "split": "test",
        "test_queries_used": True,
        "k_was_selected_before_test": True,
        "selected_k": 50,
        "candidate_systems": [row["system_id"] for row in run_rows],
        "top_k": lock["pooling"]["top_k_per_system"],
        "ranking_rows": len(ranking_rows),
        "unique_query_doi_pairs": len(pool_rows),
        "pool_source_rows": len(pool_sources),
        "query_count": len(test_queries),
        "query_count_by_category": {category: sum(row["category"] == category for row in test_queries) for category in ("L", "P", "S")},
        "corpus_id": lock["corpus"]["corpus_id"],
        "corpus_doi_sha256": lock["corpus"]["corpus_doi_sha256"],
        "tfidf_config_sha256": lock["tfidf"]["tfidf_config_sha256"],
        "svd_config_sha256": lock["svd"]["svd_config_sha256"],
        "code_commit": code_commit,
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "qrels_created": False,
        "relevance_labels_created": False,
        "files": {
            name: sha256_file(output_dir / name)
            for name in ("rankings.csv", "runs.csv", "pool.csv", "pool_sources.csv", "query_diagnostics.csv")
        },
    }
    (output_dir / "pool_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queries", type=Path, default=Path("queries/queries_current_14_v1.csv"))
    parser.add_argument("--lock", type=Path, default=Path("config/experiment_config.lock.json"))
    parser.add_argument("--query-set-id", required=True)
    parser.add_argument("--index-dir", type=Path, default=Path("/data/processed/tfidf_current_14_v1_checked"))
    parser.add_argument("--corpus-dir", type=Path, default=Path("/data/processed/corpus_title_current_14_v1"))
    parser.add_argument("--lsa-dir", type=Path, default=Path("/data/processed/lsa_e1_test_locked_k50"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--code-commit", required=True)
    args = parser.parse_args()
    result = prepare_test_pool(
        queries_path=args.queries,
        lock_path=args.lock,
        index_dir=args.index_dir,
        corpus_dir=args.corpus_dir,
        lsa_dir=args.lsa_dir,
        output_dir=args.output_dir,
        query_set_id=args.query_set_id,
        code_commit=args.code_commit,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
