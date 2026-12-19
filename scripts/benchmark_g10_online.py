"""Đo latency truy xuất nóng cho 40 query khóa, không tạo nhãn hay lưu ranking mới."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import platform
import resource
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from scipy import sparse

from retrieve_query import query_diagnostics


LOCK_SHA256 = "605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57"
QUERY_SHA256 = "5f284ac6bb81370b1b4766c75384903b8f0660a64cc35b2f849622d37714d7e5"
WARMUP_REPEATS = 5
MEASURE_REPEATS = 30
TOP_K = 10


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if reader.fieldnames is None:
            raise ValueError(f"CSV thiếu header: {path}")
        return list(reader)


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def percentile(values: list[float], probability: float) -> float:
    return float(np.percentile(np.asarray(values, dtype=np.float64), probability, method="linear"))


def read_cgroup_value(paths: list[Path]) -> str | None:
    for path in paths:
        if path.is_file():
            value = path.read_text(encoding="utf-8").strip()
            if value and value != "max":
                return value
    return None


def benchmark(
    lock_path: Path,
    queries_path: Path,
    tfidf_dir: Path,
    corpus_dir: Path,
    lsa_dir: Path,
    dev_dir: Path,
    test_dir: Path,
    output_dir: Path,
    code_commit: str,
) -> dict[str, Any]:
    paths = [lock_path, queries_path, tfidf_dir / "tfidf_matrix.npz",
             tfidf_dir / "tfidf_index_map.csv", tfidf_dir / "tfidf_vectorizer.joblib",
             tfidf_dir / "tfidf_metadata.json", corpus_dir / "corpus_manifest.csv",
             lsa_dir / "lsa_model.joblib", lsa_dir / "lsa_embeddings_l2.npy",
             lsa_dir / "lsa_metadata.json", dev_dir / "rankings.csv", dev_dir / "runs.csv",
             dev_dir / "pool_manifest.json", test_dir / "rankings.csv", test_dir / "runs.csv",
             test_dir / "pool_manifest.json"]
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(f"Thiếu input: {path}")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục benchmark đã có dữ liệu: {output_dir}")
    if sha256_file(lock_path) != LOCK_SHA256 or sha256_file(queries_path) != QUERY_SHA256:
        raise ValueError("Config lock hoặc query set không khớp checksum đã khóa.")

    lock = read_json(lock_path)
    tfidf_meta = read_json(tfidf_dir / "tfidf_metadata.json")
    lsa_meta = read_json(lsa_dir / "lsa_metadata.json")
    if (tfidf_meta.get("tfidf_matrix_sha256") != lock["corpus"]["tfidf_matrix_sha256"]
            or tfidf_meta.get("tfidf_index_map_sha256") != lock["corpus"]["tfidf_index_map_sha256"]
            or lsa_meta.get("config_sha256") != lock["svd"]["svd_config_sha256"]
            or lsa_meta.get("input_matrix_sha256") != lock["corpus"]["tfidf_matrix_sha256"]
            or lsa_meta.get("k") != 50):
        raise ValueError("Index/model không khớp lock G8.")

    vectorizer = joblib.load(tfidf_dir / "tfidf_vectorizer.joblib")
    matrix = sparse.load_npz(tfidf_dir / "tfidf_matrix.npz").tocsr()
    row_map = read_csv(tfidf_dir / "tfidf_index_map.csv")
    dois = np.asarray([row["normalized_doi"] for row in row_map], dtype=str)
    if matrix.shape[0] != len(row_map) or len(set(dois.tolist())) != len(dois):
        raise ValueError("Ma trận TF-IDF và DOI map không khớp.")
    if sha256_file(tfidf_dir / "tfidf_matrix.npz") != lock["corpus"]["tfidf_matrix_sha256"]:
        raise ValueError("Hash ma trận TF-IDF sai.")
    if sha256_file(tfidf_dir / "tfidf_index_map.csv") != lock["corpus"]["tfidf_index_map_sha256"]:
        raise ValueError("Hash DOI map sai.")
    lsa_model = joblib.load(lsa_dir / "lsa_model.joblib")
    embeddings = np.load(lsa_dir / "lsa_embeddings_l2.npy", mmap_mode="r")
    if embeddings.shape != (matrix.shape[0], 50):
        raise ValueError("Kích thước embedding LSA không khớp k=50.")

    query_rows = read_csv(queries_path)
    if len(query_rows) != 40 or len({row["query_id"] for row in query_rows}) != 40:
        raise ValueError("Cần đúng 40 query duy nhất.")
    if any(row["approval_status"] != "approved" or row["review_status"] != "approved"
           for row in query_rows):
        raise ValueError("Query set chưa được duyệt hoàn toàn.")

    runs = {
        "development": read_csv(dev_dir / "runs.csv"),
        "test": read_csv(test_dir / "runs.csv"),
    }
    rankings = {
        "development": read_csv(dev_dir / "rankings.csv"),
        "test": read_csv(test_dir / "rankings.csv"),
    }
    expected_systems = {
        "development": {"E1_T0": "E1_T0_dev_current_14_q40_v1_top10",
                        "E1_T1_k50": "E1_T1_k50_dev_current_14_q40_v1_top10"},
        "test": {"E1_T0": lock["run_ids"]["baseline_test"],
                 "E1_T1_k50": lock["run_ids"]["lsa_test"]},
    }
    expected_top: dict[tuple[str, str], list[str]] = {}
    for split in ("development", "test"):
        for system_id, run_id in expected_systems[split].items():
            run = next((row for row in runs[split] if row["run_id"] == run_id), None)
            if run is None or run["system_id"] != system_id or run["top_k"] != "10":
                raise ValueError(f"Thiếu metadata run gốc {run_id}.")
            for query in (row for row in query_rows if row["split"] == split):
                docs = sorted(
                    (row for row in rankings[split]
                     if row["run_id"] == run_id and row["query_id"] == query["query_id"]),
                    key=lambda row: int(row["rank"]),
                )
                if len(docs) != TOP_K or [int(row["rank"]) for row in docs] != list(range(1, TOP_K + 1)):
                    raise ValueError(f"Ranking gốc thiếu Top-10: {query['query_id']} {system_id}.")
                expected_top[(query["query_id"], system_id)] = [row["normalized_doi"] for row in docs]

    def retrieve_top10(system_id: str, query_text: str) -> list[str]:
        query_vector = vectorizer.transform([query_text]).tocsr()
        query_diagnostics(vectorizer, query_text)
        if query_vector.nnz == 0:
            raise ValueError("Query TF-IDF rỗng khi benchmark; ranking gốc không rỗng.")
        if system_id == "E1_T0":
            scores = np.asarray((matrix @ query_vector.T).toarray()).ravel()
        else:
            projected = np.asarray(lsa_model.transform(query_vector)).ravel()
            norm = float(np.linalg.norm(projected))
            if norm <= 1e-12:
                raise ValueError("Query LSA chiếu về vector 0 khi benchmark.")
            scores = np.asarray(embeddings @ (projected / norm)).ravel()
        order = np.lexsort((dois, -scores))[: min(TOP_K, len(dois))]
        return [dois[int(index)] for index in order]

    samples: dict[str, list[float]] = {"E1_T0": [], "E1_T1": []}
    by_query: dict[str, dict[str, list[float]]] = defaultdict(lambda: {"E1_T0": [], "E1_T1": []})
    top10_match_count = 0
    for query in query_rows:
        qid = query["query_id"]
        query_systems = [("E1_T0", "E1_T0"), ("E1_T1_k50", "E1_T1")]
        for raw, display in query_systems:
            result = retrieve_top10(raw, query["query_text"])
            if result != expected_top[(qid, raw)]:
                raise ValueError(f"Ranking profile không khớp run gốc: {qid} {raw}.")
            top10_match_count += 1

        for _ in range(WARMUP_REPEATS):
            retrieve_top10("E1_T0", query["query_text"])
            retrieve_top10("E1_T1_k50", query["query_text"])
        for repeat in range(MEASURE_REPEATS):
            order = [("E1_T0", "E1_T0"), ("E1_T1_k50", "E1_T1")]
            if repeat % 2:
                order.reverse()
            for raw, display in order:
                started = time.perf_counter_ns()
                retrieve_top10(raw, query["query_text"])
                elapsed_ms = (time.perf_counter_ns() - started) / 1_000_000.0
                samples[display].append(elapsed_ms)
                by_query[qid][display].append(elapsed_ms)

    summary_systems = {}
    for system_id, values in samples.items():
        query_medians = [float(np.median(by_query[qid][system_id])) for qid in sorted(by_query)]
        summary_systems[system_id] = {
            "query_count": len(by_query),
            "warmup_repeats_per_query": WARMUP_REPEATS,
            "measured_repeats_per_query": MEASURE_REPEATS,
            "measured_calls": len(values),
            "latency_ms_per_call_p50": percentile(values, 50),
            "latency_ms_per_call_p95": percentile(values, 95),
            "latency_ms_per_query_median_p50": percentile(query_medians, 50),
            "latency_ms_per_query_median_p95": percentile(query_medians, 95),
            "latency_ms_mean": float(np.mean(values)),
        }

    try:
        process_peak_rss_bytes = int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024)
    except (AttributeError, OSError):
        process_peak_rss_bytes = None
    summary = {
        "evaluation_id": "G10_ONLINE_E1_current_14_q40_v1_k50",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "lock_sha256": LOCK_SHA256,
        "query_sha256": QUERY_SHA256,
        "scope": "hot in-memory end-to-end query preprocessing/diagnostics, transform, scoring and Top-10; excludes one-time model/index load",
        "query_count": len(query_rows),
        "top10_matches_saved_rankings": top10_match_count,
        "systems": summary_systems,
        "environment": {
            "python_version": platform.python_version(),
            "numpy_version": np.__version__,
            "processor": platform.processor(),
            "machine": platform.machine(),
            "cpu_count_visible": os.cpu_count(),
            "cpu_affinity_count": len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
            "cgroup_cpu_max": read_cgroup_value([Path("/sys/fs/cgroup/cpu.max")]),
            "cgroup_memory_limit_bytes": read_cgroup_value([Path("/sys/fs/cgroup/memory.max")]),
            "process_peak_rss_bytes": process_peak_rss_bytes,
            "matrix_dtype": str(matrix.dtype),
            "embedding_dtype": str(embeddings.dtype),
            "matrix_shape": list(matrix.shape),
            "embedding_shape": list(embeddings.shape),
        },
        "input_sha256": {
            str(path): sha256_file(path)
            for path in paths
        },
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    result_path = output_dir / "online_benchmark_summary.json"
    result_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    per_query_path = output_dir / "online_benchmark_per_query.csv"
    with per_query_path.open("x", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=["query_id", "category", "split", "system_id",
                                                         "measured_repeats", "latency_ms_p50", "latency_ms_p95"],
                                lineterminator="\n")
        writer.writeheader()
        for query in query_rows:
            for raw, display in (("E1_T0", "E1_T0"), ("E1_T1_k50", "E1_T1")):
                values = by_query[query["query_id"]][display]
                writer.writerow({
                    "query_id": query["query_id"], "category": query["category"], "split": query["split"],
                    "system_id": display, "measured_repeats": len(values),
                    "latency_ms_p50": percentile(values, 50), "latency_ms_p95": percentile(values, 95),
                })
    manifest = {
        "evaluation_id": summary["evaluation_id"],
        "lock_sha256": LOCK_SHA256,
        "query_sha256": QUERY_SHA256,
        "code_commit": code_commit,
        "input_sha256": summary["input_sha256"],
        "top10_matches_saved_rankings": top10_match_count,
        "summary_sha256": sha256_file(result_path),
        "per_query_sha256": sha256_file(per_query_path),
    }
    (output_dir / "online_benchmark_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", type=Path, default=Path("config/experiment_config.lock.json"))
    parser.add_argument("--queries", type=Path, default=Path("queries/queries_current_14_v1.csv"))
    parser.add_argument("--tfidf-dir", type=Path, default=Path("/data/processed/tfidf_current_14_v1_checked"))
    parser.add_argument("--corpus-dir", type=Path, default=Path("/data/processed/corpus_title_current_14_v1"))
    parser.add_argument("--lsa-dir", type=Path, default=Path("/data/processed/lsa_e1_test_locked_k50"))
    parser.add_argument("--dev-dir", type=Path, default=Path("/data/processed/g7_dev_pool_current_14_q40_v1"))
    parser.add_argument("--test-dir", type=Path, default=Path("/data/processed/g9_test_pool_current_14_q40_v1"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--code-commit", required=True)
    args = parser.parse_args()
    summary = benchmark(args.lock, args.queries, args.tfidf_dir, args.corpus_dir,
                        args.lsa_dir, args.dev_dir, args.test_dir, args.output_dir,
                        args.code_commit)
    print(json.dumps({"systems": summary["systems"], "environment": summary["environment"],
                      "top10_matches_saved_rankings": summary["top10_matches_saved_rankings"]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
