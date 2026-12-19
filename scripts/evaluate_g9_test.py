"""Tính metrics test E1 từ qrels frozen và ranking đã khóa ở G8."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


LOCK_SHA256 = "605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57"
POOL_ID = "POOL_TEST_current_14_q40_v1_tfidf_lsa_k50_top10"
QRELS_VERSION = "qrels_test_current_14_q40_v1_2026-12-19"
QUERY_SET_ID = "current_14_q40_v1"
SYSTEM_ALIASES = {"E1_T0": "E1_T0", "E1_T1_k50": "E1_T1"}
LABELS = {"0", "1", "2", "U"}
TOP_K = 10
BOOTSTRAP_REPLICATES = 10_000
BOOTSTRAP_SEED = 42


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


def dcg(labels: list[int]) -> float:
    return math.fsum((2**label - 1) / math.log2(rank + 1) for rank, label in enumerate(labels, 1))


def mean(values: list[float]) -> float:
    return math.fsum(values) / len(values) if values else 0.0


def median(values: list[float]) -> float:
    return statistics.median(values) if values else 0.0


def paired_summary(deltas: list[float]) -> dict[str, Any]:
    wins = sum(value > 1e-12 for value in deltas)
    losses = sum(value < -1e-12 for value in deltas)
    ties = len(deltas) - wins - losses
    return {
        "query_count": len(deltas),
        "mean_delta": mean(deltas),
        "median_delta": median(deltas),
        "wins": wins,
        "ties": ties,
        "losses": losses,
    }


def percentile(values: list[float], probability: float) -> float:
    if not values:
        raise ValueError("Không thể lấy percentile khi không có bootstrap sample.")
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def clustered_bootstrap_ci(
    query_ids: list[str],
    deltas_by_query: dict[str, float],
    cluster_by_query: dict[str, str],
    seed: int,
) -> dict[str, Any]:
    grouped: dict[str, list[str]] = defaultdict(list)
    for query_id in query_ids:
        grouped[cluster_by_query[query_id]].append(query_id)
    clusters = sorted(grouped)
    if not clusters:
        raise ValueError("Không có query để bootstrap.")
    rng = random.Random(seed)
    bootstrap_means: list[float] = []
    for _ in range(BOOTSTRAP_REPLICATES):
        selected = [rng.choice(clusters) for _ in clusters]
        sample = [deltas_by_query[qid] for cluster in selected for qid in grouped[cluster]]
        bootstrap_means.append(mean(sample))
    return {
        "method": "paired percentile bootstrap; resample information_need_id clusters, retaining all member queries",
        "replicates": BOOTSTRAP_REPLICATES,
        "seed": seed,
        "confidence": 0.95,
        "sampling_unit_count": len(clusters),
        "sampling_unit": "information_need_id",
        "interval": [percentile(bootstrap_means, 0.025), percentile(bootstrap_means, 0.975)],
    }


def numeric_label(raw: str, u_assumption: int | None) -> int:
    if raw == "U":
        if u_assumption is None:
            raise ValueError("U xuất hiện trong tập complete-case.")
        return u_assumption
    if raw not in {"0", "1", "2"}:
        raise ValueError(f"Nhãn không hợp lệ: {raw}")
    return int(raw)


def metric_values(
    query_id: str,
    system_id: str,
    rankings: dict[tuple[str, str], list[dict[str, str]]],
    qrels: dict[tuple[str, str], str],
    pool_dois: dict[str, list[str]],
    u_assumption: int | None,
) -> dict[str, Any]:
    pool_labels = [numeric_label(qrels[(query_id, doi)], u_assumption) for doi in pool_dois[query_id]]
    ideal = sorted(pool_labels, reverse=True)[:TOP_K]
    idcg = dcg(ideal)
    ranked = sorted(rankings[(system_id, query_id)], key=lambda row: int(row["rank"]))[:TOP_K]
    ranked_labels = [numeric_label(qrels[(query_id, row["normalized_doi"])], u_assumption) for row in ranked]
    ndcg = dcg(ranked_labels) / idcg if idcg > 0.0 else 0.0
    top5 = ranked_labels[:5]
    precision_at_5 = sum(label > 0 for label in top5) / 5.0
    relevant_ranks = [rank for rank, label in enumerate(ranked_labels, 1) if label > 0]
    reciprocal_rank = 1.0 / relevant_ranks[0] if relevant_ranks else 0.0
    return {
        "ndcg_at_10": ndcg,
        "p_at_5": precision_at_5,
        "mrr_at_10": reciprocal_rank,
        "idcg_zero": idcg == 0.0,
        "idcg_at_10": idcg,
    }


def system_summary(values_by_query: dict[str, dict[str, Any]]) -> dict[str, Any]:
    return {
        "query_count": len(values_by_query),
        "mean_ndcg_at_10": mean([row["ndcg_at_10"] for row in values_by_query.values()]),
        "mean_p_at_5": mean([row["p_at_5"] for row in values_by_query.values()]),
        "mean_mrr_at_10": mean([row["mrr_at_10"] for row in values_by_query.values()]),
        "idcg_zero_query_count": sum(row["idcg_zero"] for row in values_by_query.values()),
    }


def compare_systems(values: dict[str, dict[str, dict[str, Any]]], query_ids: list[str]) -> dict[str, Any]:
    deltas = {
        metric: {
            query_id: values["E1_T1"][query_id][metric] - values["E1_T0"][query_id][metric]
            for query_id in query_ids
        }
        for metric in ("ndcg_at_10", "p_at_5", "mrr_at_10")
    }
    return {
        metric: paired_summary(list(by_query.values()))
        for metric, by_query in deltas.items()
    }


def check_hash(path: Path, expected: str, label: str) -> str:
    actual = sha256_file(path)
    if actual != expected:
        raise ValueError(f"SHA-256 {label} không khớp: kỳ vọng {expected}, thực tế {actual}")
    return actual


def evaluate(
    base_dir: Path,
    config_lock_path: Path,
    queries_path: Path,
    qrels_path: Path,
    qrels_manifest_path: Path,
    output_dir: Path,
    code_commit: str,
) -> dict[str, Any]:
    base_dir = base_dir.resolve()
    config_lock_path = config_lock_path.resolve()
    queries_path = queries_path.resolve()
    qrels_path = qrels_path.resolve()
    qrels_manifest_path = qrels_manifest_path.resolve()
    output_dir = output_dir.resolve()
    pool_path = base_dir / "pool.csv"
    rankings_path = base_dir / "rankings.csv"
    runs_path = base_dir / "runs.csv"
    pool_manifest_path = base_dir / "pool_manifest.json"
    inputs = (pool_path, rankings_path, runs_path, pool_manifest_path, config_lock_path,
              queries_path, qrels_path, qrels_manifest_path)
    for path in inputs:
        if not path.is_file():
            raise FileNotFoundError(f"Thiếu input: {path}")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục kết quả đã có dữ liệu: {output_dir}")

    if sha256_file(config_lock_path) != LOCK_SHA256:
        raise ValueError("Config lock không khớp hash G8 đã khóa.")
    lock = read_json(config_lock_path)
    pool_manifest = read_json(pool_manifest_path)
    qrels_manifest = read_json(qrels_manifest_path)
    if pool_manifest.get("config_lock_sha256") != LOCK_SHA256:
        raise ValueError("Pool manifest không trỏ tới config lock đã khóa.")
    if (pool_manifest.get("pool_id") != POOL_ID or pool_manifest.get("split") != "test"
            or pool_manifest.get("test_queries_used") is not True
            or pool_manifest.get("selected_k") != 50):
        raise ValueError("Pool không thuộc test Pool A đã khóa với k=50.")
    if (lock.get("status") != "locked_before_test" or lock.get("svd", {}).get("selected_k") != 50
            or lock.get("test_guard", {}).get("test_ranking_used_for_k_selection") is not False
            or lock.get("test_guard", {}).get("hypothesis_or_threshold_changed") is not False):
        raise ValueError("Config lock không xác nhận giao thức đã khóa trước test.")
    if lock.get("queries", {}).get("query_set_id") != QUERY_SET_ID:
        raise ValueError("query_set_id trong config lock không đúng.")
    if lock.get("metrics", {}).get("bootstrap", {}).get("replicates") != BOOTSTRAP_REPLICATES:
        raise ValueError("Số bootstrap không đúng giao thức.")
    if lock.get("metrics", {}).get("bootstrap", {}).get("seed") != BOOTSTRAP_SEED:
        raise ValueError("Seed bootstrap không đúng giao thức.")
    if (qrels_manifest.get("status") != "approved_frozen"
            or qrels_manifest.get("qrels_version") != QRELS_VERSION
            or qrels_manifest.get("split") != "test"
            or qrels_manifest.get("pool_id") != POOL_ID
            or qrels_manifest.get("query_set_id") != QUERY_SET_ID
            or qrels_manifest.get("row_count") != 585
            or qrels_manifest.get("metrics_run") is not False
            or qrels_manifest.get("test_used_for_k_selection") is not False):
        raise ValueError("Qrels không phải phiên bản frozen đã duyệt cho test này.")
    check_hash(qrels_path, qrels_manifest.get("qrels_sha256", ""), "qrels frozen")
    if qrels_manifest.get("qrels_file") != qrels_path.name:
        raise ValueError("Tên qrels không khớp manifest frozen.")
    if pool_manifest.get("query_set_sha256") != lock.get("queries", {}).get("sha256"):
        raise ValueError("Pool và config lock không thống nhất checksum query set.")
    check_hash(queries_path, lock["queries"]["sha256"], "query set")
    if (pool_manifest.get("corpus_id") != lock.get("corpus", {}).get("corpus_id")
            or pool_manifest.get("corpus_doi_sha256") != lock.get("corpus", {}).get("corpus_doi_sha256")
            or pool_manifest.get("tfidf_config_sha256") != lock.get("tfidf", {}).get("tfidf_config_sha256")
            or pool_manifest.get("svd_config_sha256") != lock.get("svd", {}).get("svd_config_sha256")):
        raise ValueError("Pool metadata không khớp corpus/TF-IDF/SVD đã khóa.")
    for filename, expected in pool_manifest.get("files", {}).items():
        check_hash(base_dir / filename, expected, filename)

    queries = read_csv(queries_path)
    query_by_id = {row["query_id"]: row for row in queries if row["split"] == "test"}
    if len(query_by_id) != 30 or any(row["query_set_id"] != QUERY_SET_ID for row in query_by_id.values()):
        raise ValueError("Test query set không đủ 30 query hoặc query_set_id sai.")
    if Counter(row["category"] for row in query_by_id.values()) != Counter({"L": 10, "P": 10, "S": 10}):
        raise ValueError("Phân bố test L/P/S không khớp 10/10/10.")

    pool = read_csv(pool_path)
    rankings_rows = read_csv(rankings_path)
    runs = read_csv(runs_path)
    qrels_rows = read_csv(qrels_path)
    if len(pool) != 585 or len(rankings_rows) != 600 or len(qrels_rows) != 585:
        raise ValueError("Số dòng phải là pool=585, ranking=600, qrels=585.")
    if any(row["split"] != "test" or row["pool_id"] != POOL_ID for row in pool):
        raise ValueError("Pool chứa split hoặc pool_id ngoài scope.")
    pool_pairs = {(row["query_id"], row["normalized_doi"]) for row in pool}
    if len(pool_pairs) != 585 or any(qid not in query_by_id for qid, _ in pool_pairs):
        raise ValueError("Pool có cặp trùng hoặc query ngoài test set.")
    pool_dois: dict[str, list[str]] = defaultdict(list)
    category_by_query: dict[str, str] = {}
    cluster_by_query: dict[str, str] = {}
    for row in pool:
        qid = row["query_id"]
        if row["query_set_id"] != QUERY_SET_ID:
            raise ValueError("Pool có query_set_id sai.")
        if row["category"] != query_by_id[qid]["category"]:
            raise ValueError(f"Category sai cho {qid}.")
        if row["information_need_id"] != query_by_id[qid]["information_need_id"]:
            raise ValueError(f"information_need_id sai cho {qid}.")
        pool_dois[qid].append(row["normalized_doi"])
        category_by_query[qid] = row["category"]
        cluster_by_query[qid] = row["information_need_id"] or qid
    if set(pool_dois) != set(query_by_id) or any(not pool_dois[qid] for qid in query_by_id):
        raise ValueError("Mỗi test query phải có pool khác rỗng.")

    runs_by_system = {row["system_id"]: row for row in runs}
    if len(runs_by_system) != len(runs) or set(runs_by_system) != set(SYSTEM_ALIASES):
        raise ValueError("Runs không khớp chính xác E1_T0 và E1_T1 k=50.")
    expected_run_ids = lock["run_ids"]
    expected_runs = {"E1_T0": expected_run_ids["baseline_test"], "E1_T1_k50": expected_run_ids["lsa_test"]}
    for system_id, run in runs_by_system.items():
        if (run["run_id"] != expected_runs[system_id] or run["query_set_id"] != QUERY_SET_ID
                or run["corpus_doi_sha256"] != lock["corpus"]["corpus_doi_sha256"]
                or run["tfidf_config_sha256"] != lock["tfidf"]["tfidf_config_sha256"]
                or run["top_k"] != "10" or run["query_count"] != "30"):
            raise ValueError(f"Metadata run sai: {system_id}.")
        if run["selection_status"] != "locked_for_test":
            raise ValueError(f"Run chưa được khóa cho test: {system_id}.")
        if system_id == "E1_T1_k50" and (run["k"] != "50" or run["svd_config_sha256"] != lock["svd"]["svd_config_sha256"]):
            raise ValueError("Run LSA lệch k hoặc cấu hình SVD đã khóa.")

    rankings: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    seen_rank: set[tuple[str, str, int]] = set()
    seen_doi: set[tuple[str, str, str]] = set()
    for row in rankings_rows:
        qid, system_id, rank = row["query_id"], row["system_id"], int(row["rank"])
        if qid not in query_by_id or system_id not in SYSTEM_ALIASES or not 1 <= rank <= TOP_K:
            raise ValueError("Ranking có query/system/rank ngoài scope.")
        if row["run_id"] != runs_by_system[system_id]["run_id"]:
            raise ValueError("run_id trong ranking không khớp runs.csv.")
        if (qid, row["normalized_doi"]) not in pool_pairs:
            raise ValueError("Ranking chứa DOI ngoài Pool A.")
        rank_key, doi_key = (system_id, qid, rank), (system_id, qid, row["normalized_doi"])
        if rank_key in seen_rank or doi_key in seen_doi:
            raise ValueError("Ranking có rank hoặc DOI trùng trong cùng system/query.")
        seen_rank.add(rank_key)
        seen_doi.add(doi_key)
        rankings[(system_id, qid)].append(row)
    expected_keys = {(system, qid) for system in SYSTEM_ALIASES for qid in query_by_id}
    if set(rankings) != expected_keys or any(
        sorted(int(row["rank"]) for row in rows) != list(range(1, TOP_K + 1))
        for rows in rankings.values()
    ):
        raise ValueError("Mỗi hệ thống phải có rank 1–10 cho cả 30 query.")

    qrels_by_pair = {(row["query_id"], row["normalized_doi"]): row["rel_final"] for row in qrels_rows}
    if len(qrels_by_pair) != 585 or set(qrels_by_pair) != pool_pairs:
        raise ValueError("Qrels không khớp chính xác 585 cặp Pool A.")
    if any(label not in LABELS for label in qrels_by_pair.values()):
        raise ValueError("Qrels có nhãn ngoài 0/1/2/U.")
    for row in qrels_rows:
        if (row["rel_rater2"] or row["qrels_version"] != QRELS_VERSION
                or row["qrels_protocol_version"] != "QREL-ONE-HUMAN-AUDIT-v1.2"
                or row["annotated_by"] != "Trangsiban27"
                or row["evidence_source"] != "title_clean"):
            raise ValueError("Metadata qrels không khớp giao thức single-human.")

    label_counts_by_query: dict[str, Counter[str]] = {}
    eligibility: dict[str, dict[str, Any]] = {}
    for query_id in sorted(query_by_id):
        labels = [qrels_by_pair[(query_id, doi)] for doi in pool_dois[query_id]]
        counts = Counter(labels)
        label_counts_by_query[query_id] = counts
        status = "unresolved_u" if "U" in labels else "complete_case"
        eligibility[query_id] = {
            "category": query_by_id[query_id]["category"],
            "information_need_id": query_by_id[query_id]["information_need_id"],
            "pool_pairs": len(labels),
            "label_counts": dict(sorted(counts.items())),
            "status": status,
        }
    complete_queries = sorted(qid for qid, row in eligibility.items() if row["status"] == "complete_case")
    unresolved_queries = sorted(qid for qid, row in eligibility.items() if row["status"] == "unresolved_u")
    if len(complete_queries) != 7 or len(unresolved_queries) != 23:
        raise ValueError("Eligibility khác draft đã rà: kỳ vọng 7 complete-case và 23 unresolved-U.")

    per_query_rows: list[dict[str, Any]] = []
    scenarios: dict[str, dict[str, Any]] = {}
    paired_deltas_by_scenario: dict[str, dict[str, float]] = {}
    scenario_query_sets: dict[str, list[str]] = {}
    for scenario, u_assumption, query_ids in (
        ("complete_case_primary", None, complete_queries),
        ("U_to_0", 0, sorted(query_by_id)),
        ("U_to_1", 1, sorted(query_by_id)),
        ("U_to_2", 2, sorted(query_by_id)),
    ):
        values: dict[str, dict[str, dict[str, Any]]] = {"E1_T0": {}, "E1_T1": {}}
        for qid in query_ids:
            for raw_system, display_system in SYSTEM_ALIASES.items():
                result = metric_values(qid, raw_system, rankings, qrels_by_pair, pool_dois, u_assumption)
                values[display_system][qid] = result
                per_query_rows.append({
                    "scenario": scenario,
                    "query_id": qid,
                    "category": category_by_query[qid],
                    "information_need_id": cluster_by_query[qid],
                    "eligibility": eligibility[qid]["status"],
                    "system_id": display_system,
                    **result,
                })
        delta_by_query = {
            qid: values["E1_T1"][qid]["ndcg_at_10"] - values["E1_T0"][qid]["ndcg_at_10"]
            for qid in query_ids
        }
        paired_deltas_by_scenario[scenario] = delta_by_query
        scenario_query_sets[scenario] = query_ids
        scenarios[scenario] = {
            "query_count": len(query_ids),
            "systems": {system: system_summary(system_values) for system, system_values in values.items()},
            "paired_differences": compare_systems(values, query_ids),
            "per_category": {},
        }
        for category in ("L", "P", "S"):
            category_queries = [qid for qid in query_ids if category_by_query[qid] == category]
            category_values = {
                system: {qid: values[system][qid] for qid in category_queries}
                for system in ("E1_T0", "E1_T1")
            }
            scenarios[scenario]["per_category"][category] = {
                "query_count": len(category_queries),
                "systems": {system: system_summary(rows) for system, rows in category_values.items()},
                "paired_ndcg": paired_summary([
                    category_values["E1_T1"][qid]["ndcg_at_10"] - category_values["E1_T0"][qid]["ndcg_at_10"]
                    for qid in category_queries
                ]),
            }

    intervals = {}
    for scenario, deltas in paired_deltas_by_scenario.items():
        intervals[scenario] = clustered_bootstrap_ci(
            scenario_query_sets[scenario], deltas, cluster_by_query, BOOTSTRAP_SEED,
        )
    for scenario, interval in intervals.items():
        scenarios[scenario]["paired_ndcg_delta_ci_95"] = interval

    sensitivity_deltas = {
        scenario: scenarios[scenario]["paired_differences"]["ndcg_at_10"]["mean_delta"]
        for scenario in ("U_to_0", "U_to_1", "U_to_2")
    }
    delta_span = max(sensitivity_deltas.values()) - min(sensitivity_deltas.values())
    primary_lower_ci = scenarios["complete_case_primary"]["paired_ndcg_delta_ci_95"]["interval"][0]
    h1_conditions = {
        "at_least_24_of_30_complete_case": len(complete_queries) >= 24,
        "complete_case_ci_lower_bound_above_zero": primary_lower_ci > 0,
        "all_u_scenario_deltas_positive": all(value > 0 for value in sensitivity_deltas.values()),
        "u_scenario_delta_span_at_most_0_02": delta_span <= 0.02,
    }
    h1_supported = all(h1_conditions.values())

    category_eligibility = {}
    for category in ("L", "P", "S"):
        members = [qid for qid in query_by_id if category_by_query[qid] == category]
        category_eligibility[category] = {
            "total": len(members),
            "complete_case": sum(eligibility[qid]["status"] == "complete_case" for qid in members),
            "unresolved_u": sum(eligibility[qid]["status"] == "unresolved_u" for qid in members),
        }

    input_hashes = {
        "config_lock": sha256_file(config_lock_path),
        "pool_manifest": sha256_file(pool_manifest_path),
        "pool": sha256_file(pool_path),
        "rankings": sha256_file(rankings_path),
        "runs": sha256_file(runs_path),
        "queries": sha256_file(queries_path),
        "frozen_qrels": sha256_file(qrels_path),
        "frozen_qrels_manifest": sha256_file(qrels_manifest_path),
    }
    report = {
        "evaluation_id": "G9_TEST_E1_current_14_q40_v1_k50",
        "status": "test_metrics_complete_conditional_labels",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "code_commit": code_commit,
        "corpus_id": pool_manifest["corpus_id"],
        "corpus_doi_sha256": pool_manifest["corpus_doi_sha256"],
        "query_set_id": QUERY_SET_ID,
        "pool_id": POOL_ID,
        "qrels_version": QRELS_VERSION,
        "qrels_sha256": qrels_manifest["qrels_sha256"],
        "config_lock_sha256": LOCK_SHA256,
        "systems": {
            "E1_T0": {"run_id": expected_runs["E1_T0"], "method": "TF-IDF + cosine"},
            "E1_T1": {"run_id": expected_runs["E1_T1_k50"], "method": "TF-IDF + LSA k=50 + cosine"},
        },
        "metric_protocol": {
            "primary": "macro mean per-query pooled nDCG@10 on shared complete-case test queries",
            "gain": "2^rel-1",
            "discount": "log2(rank+1)",
            "idcg_scope": "all query-DOI pairs in the same Pool A under the same U scenario, truncated at 10",
            "p_at_5": "fraction of top-5 labels with rel >= 1",
            "mrr_at_10": "reciprocal rank of first rel >= 1 within top-10; zero if none",
            "u_scenarios": "uniformly map each U on the same query-DOI pair to 0, 1, or 2 in both systems; sensitivity only",
            "bootstrap": {
                "replicates": BOOTSTRAP_REPLICATES,
                "seed": BOOTSTRAP_SEED,
                "confidence": 0.95,
                "interval": "paired percentile",
                "sampling_unit": "information_need_id cluster, retaining all member queries",
                "prng": f"Python random.Random ({sys.version.split()[0]})",
            },
        },
        "eligibility": {
            "query_count": len(query_by_id),
            "pool_pair_count": len(pool_pairs),
            "label_counts": dict(sorted(Counter(qrels_by_pair.values()).items())),
            "complete_case_count": len(complete_queries),
            "complete_case_queries": complete_queries,
            "unresolved_u_count": len(unresolved_queries),
            "unresolved_u_queries": unresolved_queries,
            "missing_label_count": 0,
            "empty_pool_count": 0,
            "per_category": category_eligibility,
            "per_query": eligibility,
        },
        "scenarios": scenarios,
        "h1_v6_rule_assessment": {
            "conditions": h1_conditions,
            "u_scenario_delta_span": delta_span,
            "u_scenario_mean_deltas": sensitivity_deltas,
            "supported": h1_supported,
            "conclusion": "Chưa đủ bằng chứng hỗ trợ H1: chỉ 7/30 query complete-case, dưới ngưỡng nội bộ v6 là 24/30." if not h1_supported else "Các điều kiện đăng ký trước của H1 đều đạt.",
            "rule_is_internal_v6_threshold": True,
        },
        "limitations": [
            "Chỉ có một người gán nhãn relevance; reviewer thứ hai chỉ audit read-only, không có inter-annotator agreement.",
            "23/30 query còn U; ba phép ánh xạ U→0/1/2 là kịch bản đồng nhất, không bao quát mọi cách gán U.",
            "H1 không được hỗ trợ nếu không đạt ngưỡng tối thiểu 24/30 complete-case; không diễn giải test này như bằng chứng khái quát cho toàn GIANT.",
        ],
        "test_used_for_k_selection": False,
        "test_used_for_query_changes": False,
        "metrics_run": True,
        "input_sha256": input_hashes,
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = output_dir / "test_metrics_summary.json"
    summary_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    per_query_path = output_dir / "test_metrics_per_query.csv"
    with per_query_path.open("x", encoding="utf-8", newline="") as destination:
        fields = ["scenario", "query_id", "category", "information_need_id", "eligibility", "system_id",
                  "ndcg_at_10", "p_at_5", "mrr_at_10", "idcg_zero", "idcg_at_10"]
        writer = csv.DictWriter(destination, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(per_query_rows)
    output_manifest = {
        "evaluation_id": report["evaluation_id"],
        "status": report["status"],
        "code_commit": code_commit,
        "qrels_version": QRELS_VERSION,
        "qrels_sha256": report["qrels_sha256"],
        "config_lock_sha256": LOCK_SHA256,
        "test_used_for_k_selection": False,
        "input_sha256": input_hashes,
        "summary_file": summary_path.name,
        "summary_sha256": sha256_file(summary_path),
        "per_query_file": per_query_path.name,
        "per_query_sha256": sha256_file(per_query_path),
    }
    manifest_path = output_dir / "test_metrics_manifest.json"
    manifest_path.write_text(json.dumps(output_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-dir", type=Path, required=True)
    parser.add_argument("--config-lock", type=Path, default=Path("config/experiment_config.lock.json"))
    parser.add_argument("--queries", type=Path, default=Path("queries/queries_current_14_v1.csv"))
    parser.add_argument("--qrels", type=Path, required=True)
    parser.add_argument("--qrels-manifest", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--code-commit", required=True)
    args = parser.parse_args()
    report = evaluate(
        args.base_dir, args.config_lock, args.queries, args.qrels,
        args.qrels_manifest, args.output_dir, args.code_commit,
    )
    print(json.dumps({
        "evaluation_id": report["evaluation_id"],
        "eligibility": report["eligibility"],
        "scenarios": report["scenarios"],
        "h1_v6_rule_assessment": report["h1_v6_rule_assessment"],
        "input_sha256": report["input_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
