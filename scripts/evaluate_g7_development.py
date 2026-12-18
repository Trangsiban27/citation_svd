"""Evaluate registered G7 development candidates using the frozen pooled qrels."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


LABELS = {"0", "1", "2", "U"}
EXPECTED_SYSTEMS = ["E1_T0", "E1_T1_k25", "E1_T1_k50", "E1_T1_k100", "E1_T1_k200"]
K_VALUES = [25, 50, 100, 200]
TOP_K = 10


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source, strict=True))


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def gain(label: int) -> int:
    return (2**label) - 1


def dcg(labels: list[int]) -> float:
    return math.fsum(gain(label) / math.log2(rank + 1) for rank, label in enumerate(labels, 1))


def ndcg_for_query(
    query_id: str,
    system_id: str,
    rankings_by_system_query: dict[tuple[str, str], list[dict[str, str]]],
    qrels_by_pair: dict[tuple[str, str], str],
    pool_dois_by_query: dict[str, list[str]],
    u_assumption: int | None,
) -> tuple[float, bool]:
    def numeric_label(raw: str) -> int:
        if raw == "U":
            if u_assumption is None:
                raise ValueError(f"U gặp trong complete-case query {query_id}.")
            return u_assumption
        return int(raw)

    ideal = sorted(
        (numeric_label(qrels_by_pair[(query_id, doi)]) for doi in pool_dois_by_query[query_id]),
        key=lambda value: gain(value),
        reverse=True,
    )[:TOP_K]
    idcg = dcg(ideal)
    idcg_zero = idcg == 0.0
    if idcg_zero:
        return 0.0, True
    ranked = rankings_by_system_query.get((system_id, query_id), [])
    ranked_labels = [
        numeric_label(qrels_by_pair[(query_id, row["normalized_doi"])])
        for row in sorted(ranked, key=lambda row: int(row["rank"]))[:TOP_K]
    ]
    return dcg(ranked_labels) / idcg, False


def mean(values: list[float]) -> float:
    return math.fsum(values) / len(values) if values else 0.0


def choose_k(means_by_k: dict[int, float]) -> int:
    selected: int | None = None
    best = -math.inf
    for k in sorted(means_by_k):
        score = means_by_k[k]
        if score > best:
            best = score
            selected = k
    if selected is None:
        raise ValueError("Không có k ứng viên để chọn.")
    return selected


def evaluate(
    base_dir: Path,
    queries_path: Path,
    qrels_path: Path,
    qrels_manifest_path: Path,
    output_dir: Path,
    code_commit: str,
) -> dict[str, Any]:
    base_dir = base_dir.resolve()
    queries_path = queries_path.resolve()
    qrels_path = qrels_path.resolve()
    qrels_manifest_path = qrels_manifest_path.resolve()
    output_dir = output_dir.resolve()
    pool_path = base_dir / "pool.csv"
    rankings_path = base_dir / "rankings.csv"
    runs_path = base_dir / "runs.csv"
    pool_manifest_path = base_dir / "pool_manifest.json"
    for path in (pool_path, rankings_path, runs_path, pool_manifest_path, queries_path, qrels_path, qrels_manifest_path):
        if not path.is_file():
            raise FileNotFoundError(f"Thiếu input: {path}")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục kết quả đã có dữ liệu: {output_dir}")

    pool_manifest = read_json(pool_manifest_path)
    qrels_manifest = read_json(qrels_manifest_path)
    if pool_manifest.get("split") != "development" or pool_manifest.get("test_queries_used") is not False:
        raise ValueError("Pool không được xác nhận là development-only.")
    if pool_manifest.get("candidate_systems") != EXPECTED_SYSTEMS or pool_manifest.get("candidate_ks") != K_VALUES:
        raise ValueError("Candidate systems/k không khớp thiết kế đã đăng ký.")
    if qrels_manifest.get("status") != "approved_frozen" or qrels_manifest.get("test_used") is not False:
        raise ValueError("Chỉ nhận qrels development đã được duyệt và đóng băng.")
    if qrels_manifest.get("pool_id") != pool_manifest.get("pool_id"):
        raise ValueError("Qrels và ranking thuộc pool khác nhau.")
    if sha256_file(qrels_path) != qrels_manifest.get("qrels_sha256"):
        raise ValueError("Qrels hash không khớp manifest frozen.")
    if sha256_file(queries_path) != pool_manifest.get("query_set_sha256"):
        raise ValueError("Query CSV không khớp checksum query set đã khóa.")
    for filename, expected in pool_manifest.get("files", {}).items():
        path = base_dir / filename
        if sha256_file(path) != expected:
            raise ValueError(f"Pool artifact hash không khớp manifest: {filename}")

    queries = read_csv(queries_path)
    dev_queries = {row["query_id"]: row for row in queries if row["split"] == "development"}
    if len(dev_queries) != 10 or any(row["query_set_id"] != pool_manifest["query_set_id"] for row in dev_queries.values()):
        raise ValueError("Development query set không khớp manifest.")

    pool = read_csv(pool_path)
    qrels = read_csv(qrels_path)
    runs = read_csv(runs_path)
    rankings = read_csv(rankings_path)
    pool_id = pool_manifest["pool_id"]
    if any(row["pool_id"] != pool_id or row["query_set_id"] != pool_manifest["query_set_id"] or row["split"] != "development" for row in pool):
        raise ValueError("Pool có split, pool_id hoặc query_set_id không đúng.")
    pool_pairs = {(row["query_id"], row["normalized_doi"]) for row in pool}
    qrels_pairs = {(row["query_id"], row["normalized_doi"]) for row in qrels}
    if len(pool_pairs) != len(pool) or len(qrels_pairs) != len(qrels) or pool_pairs != qrels_pairs:
        raise ValueError("Qrels không khớp chính xác pool query–DOI.")
    qrels_by_pair = {(row["query_id"], row["normalized_doi"]): row["rel_final"] for row in qrels}
    if any(label not in LABELS for label in qrels_by_pair.values()):
        raise ValueError("Qrels có nhãn không hợp lệ.")
    if any(row["query_id"] not in dev_queries for row in qrels):
        raise ValueError("Qrels có query ngoài development.")
    if any(row["rel_rater2"] for row in qrels):
        raise ValueError("rel_rater2 phải để trống.")
    if any(row["query_id"] not in dev_queries for row in pool):
        raise ValueError("Pool có query ngoài development.")

    run_by_system = {row["system_id"]: row for row in runs}
    if len(run_by_system) != len(runs) or set(run_by_system) != set(EXPECTED_SYSTEMS):
        raise ValueError("Runs không đúng 5 hệ thống đã đăng ký.")
    for row in runs:
        if row["selection_status"] != "development_candidate_unselected" or row["query_count"] != "10" or row["top_k"] != str(TOP_K):
            raise ValueError("Run metadata đã chọn k hoặc không đúng top-10 development.")

    rankings_by_system_query: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    seen_rank_keys: set[tuple[str, str, int]] = set()
    seen_doc_keys: set[tuple[str, str, str]] = set()
    for row in rankings:
        query_id = row["query_id"]
        system_id = row["system_id"]
        rank = int(row["rank"])
        if query_id not in dev_queries or system_id not in run_by_system or not 1 <= rank <= TOP_K:
            raise ValueError("Ranking chứa query/model ngoài scope hoặc rank ngoài Top-10.")
        if row["run_id"] != run_by_system[system_id]["run_id"]:
            raise ValueError("run_id trong rankings không khớp runs.csv.")
        pair = (query_id, row["normalized_doi"])
        if pair not in pool_pairs:
            raise ValueError("Ranking chứa DOI ngoài pool.")
        rank_key = (system_id, query_id, rank)
        doc_key = (system_id, query_id, row["normalized_doi"])
        if rank_key in seen_rank_keys or doc_key in seen_doc_keys:
            raise ValueError("Ranking có rank hoặc DOI trùng trong một hệ thống/query.")
        seen_rank_keys.add(rank_key)
        seen_doc_keys.add(doc_key)
        rankings_by_system_query[(system_id, query_id)].append(row)
    expected_keys = {(system_id, query_id) for system_id in EXPECTED_SYSTEMS for query_id in dev_queries}
    if set(rankings_by_system_query) != expected_keys or any(len(rows) != TOP_K for rows in rankings_by_system_query.values()):
        raise ValueError("Mỗi hệ thống phải có đúng Top-10 cho 10 development query.")
    if len(rankings) != pool_manifest["ranking_rows"]:
        raise ValueError("Số ranking row không khớp pool manifest.")

    pool_dois_by_query: dict[str, list[str]] = defaultdict(list)
    for row in pool:
        pool_dois_by_query[row["query_id"]].append(row["normalized_doi"])
    label_counts_by_query: dict[str, Counter[str]] = defaultdict(Counter)
    eligibility: dict[str, dict[str, Any]] = {}
    for query_id in dev_queries:
        labels = [qrels_by_pair[(query_id, doi)] for doi in pool_dois_by_query[query_id]]
        counts = Counter(labels)
        label_counts_by_query[query_id] = counts
        if not labels:
            status = "empty_pool"
        elif len(labels) != len(pool_dois_by_query[query_id]):
            status = "missing_label"
        elif "U" in labels:
            status = "unresolved_u"
        else:
            status = "complete_case"
        eligibility[query_id] = {
            "category": dev_queries[query_id]["category"],
            "pool_pairs": len(labels),
            "label_counts": dict(sorted(counts.items())),
            "status": status,
        }
    complete_queries = sorted(q for q, row in eligibility.items() if row["status"] == "complete_case")
    all_queries = sorted(dev_queries)
    if not complete_queries:
        raise ValueError("Không có query complete_case; không thể chọn k theo v6.")

    primary: dict[str, Any] = {"queries": {}, "system_summary": {}}
    per_query_rows: list[dict[str, Any]] = []
    for query_id in complete_queries:
        primary["queries"][query_id] = {}
        for system_id in EXPECTED_SYSTEMS:
            value, idcg_zero = ndcg_for_query(
                query_id, system_id, rankings_by_system_query, qrels_by_pair,
                pool_dois_by_query, None,
            )
            primary["queries"][query_id][system_id] = {"ndcg_at_10": value, "idcg_zero": idcg_zero}
            per_query_rows.append({
                "scenario": "complete_case_primary", "query_id": query_id,
                "category": dev_queries[query_id]["category"],
                "eligibility": eligibility[query_id]["status"],
                "system_id": system_id,
                "k": run_by_system[system_id]["k"],
                "ndcg_at_10": value, "idcg_zero": idcg_zero,
            })

    system_means: dict[str, float] = {}
    for system_id in EXPECTED_SYSTEMS:
        values = [primary["queries"][query_id][system_id]["ndcg_at_10"] for query_id in complete_queries]
        system_means[system_id] = mean(values)
        primary["system_summary"][system_id] = {
            "k": int(run_by_system[system_id]["k"]) if run_by_system[system_id]["k"] else None,
            "mean_ndcg_at_10": system_means[system_id],
            "query_count": len(values),
            "delta_vs_tfidf": system_means[system_id] - system_means["E1_T0"] if system_id != "E1_T0" else 0.0,
        }
    primary_means_by_k = {
        int(run_by_system[system_id]["k"]): system_means[system_id]
        for system_id in EXPECTED_SYSTEMS if system_id != "E1_T0"
    }
    selected_k = choose_k(primary_means_by_k)

    loo = []
    for omitted in complete_queries:
        remaining = [query_id for query_id in complete_queries if query_id != omitted]
        means = {}
        for system_id in EXPECTED_SYSTEMS:
            k = int(run_by_system[system_id]["k"]) if system_id != "E1_T0" else None
            if k is not None:
                means[k] = mean([primary["queries"][query_id][system_id]["ndcg_at_10"] for query_id in remaining])
        chosen = choose_k(means)
        loo.append({"omitted_query_id": omitted, "remaining_queries": remaining, "mean_ndcg_by_k": {str(k): v for k, v in means.items()}, "selected_k": chosen})

    sensitivity: dict[str, Any] = {}
    for assumption in (0, 1, 2):
        scenario = f"U_to_{assumption}"
        per_system = {}
        for system_id in EXPECTED_SYSTEMS:
            values = []
            for query_id in all_queries:
                value, idcg_zero = ndcg_for_query(
                    query_id, system_id, rankings_by_system_query, qrels_by_pair,
                    pool_dois_by_query, assumption,
                )
                values.append(value)
                per_query_rows.append({
                    "scenario": scenario, "query_id": query_id,
                    "category": dev_queries[query_id]["category"],
                    "eligibility": eligibility[query_id]["status"],
                    "system_id": system_id,
                    "k": run_by_system[system_id]["k"],
                    "ndcg_at_10": value, "idcg_zero": idcg_zero,
                })
            per_system[system_id] = {
                "mean_ndcg_at_10": mean(values),
                "query_count": len(values),
                "delta_vs_tfidf": mean(values) - mean([
                    ndcg_for_query(q, "E1_T0", rankings_by_system_query, qrels_by_pair, pool_dois_by_query, assumption)[0]
                    for q in all_queries
                ]) if system_id != "E1_T0" else 0.0,
            }
        sensitivity[scenario] = {"query_count": len(all_queries), "system_summary": per_system}

    category_status = {}
    for category in ("L", "P", "S"):
        members = [row for row in eligibility.values() if row["category"] == category]
        category_status[category] = {
            "query_count": len(members),
            "complete_case": sum(row["status"] == "complete_case" for row in members),
            "unresolved_u": sum(row["status"] == "unresolved_u" for row in members),
            "missing_label": sum(row["status"] == "missing_label" for row in members),
            "empty_pool": sum(row["status"] == "empty_pool" for row in members),
        }

    input_hashes = {
        "pool_manifest": sha256_file(pool_manifest_path),
        "pool": sha256_file(pool_path),
        "rankings": sha256_file(rankings_path),
        "runs": sha256_file(runs_path),
        "queries": sha256_file(queries_path),
        "frozen_qrels": sha256_file(qrels_path),
        "frozen_qrels_manifest": sha256_file(qrels_manifest_path),
    }
    report = {
        "evaluation_id": "G8_DEV_E1_T0_T1_current_14_q40_v1",
        "status": "development_selection_only",
        "corpus_id": pool_manifest["corpus_id"],
        "query_set_id": pool_manifest["query_set_id"],
        "pool_id": pool_id,
        "qrels_version": qrels_manifest["qrels_version"],
        "qrels_sha256": qrels_manifest["qrels_sha256"],
        "code_commit": code_commit,
        "candidate_systems": EXPECTED_SYSTEMS,
        "candidate_k_values": K_VALUES,
        "test_used": False,
        "metrics_run": True,
        "eligibility": {
            "query_count": len(all_queries),
            "complete_case_count": len(complete_queries),
            "complete_case_queries": complete_queries,
            "unresolved_u_count": sum(row["status"] == "unresolved_u" for row in eligibility.values()),
            "unresolved_u_queries": sorted(q for q, row in eligibility.items() if row["status"] == "unresolved_u"),
            "missing_label_count": sum(row["status"] == "missing_label" for row in eligibility.values()),
            "empty_pool_count": sum(row["status"] == "empty_pool" for row in eligibility.values()),
            "per_category": category_status,
            "per_query": eligibility,
        },
        "primary_selection": {
            "metric": "pooled nDCG@10",
            "gain": "2^rel-1",
            "discount": "log2(rank+1)",
            "idcg_scope": "all query-DOI pairs in the frozen pool",
            "selection_population": "same complete_case queries for E1_T0 and all candidate k",
            "selected_k": selected_k,
            "selected_system": f"E1_T1_k{selected_k}",
            "selected_mean_ndcg_at_10": primary_means_by_k[selected_k],
            "tie_rule": "highest exact mean; smaller k wins an exact tie",
            "system_summary": primary["system_summary"],
            "per_query": primary["queries"],
            "idcg_zero_count_by_system": {
                system: sum(primary["queries"][q][system]["idcg_zero"] for q in complete_queries)
                for system in EXPECTED_SYSTEMS
            },
        },
        "leave_one_query_out": {
            "performed": len(complete_queries) >= 2,
            "fold_count": len(loo),
            "folds": loo,
            "selected_k_matches_full_sample": sum(row["selected_k"] == selected_k for row in loo),
            "note": "Với chỉ hai complete-case query, mỗi fold còn đúng một query nên kết quả là độ nhạy rất nhỏ mẫu.",
        },
        "u_sensitivity": {
            "scenarios": sensitivity,
            "selection_policy": "Sensitivity results are reported separately and do not retune k; k is selected only on complete_case queries.",
        },
        "input_sha256": input_hashes,
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "development_metrics_summary.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    per_query_path = output_dir / "development_ndcg_per_query.csv"
    with per_query_path.open("x", encoding="utf-8", newline="") as destination:
        fields = ["scenario", "query_id", "category", "eligibility", "system_id", "k", "ndcg_at_10", "idcg_zero"]
        writer = csv.DictWriter(destination, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(per_query_rows)
    output_manifest = {
        "evaluation_id": report["evaluation_id"],
        "status": report["status"],
        "qrels_version": report["qrels_version"],
        "qrels_sha256": report["qrels_sha256"],
        "code_commit": code_commit,
        "selected_k": selected_k,
        "test_used": False,
        "input_sha256": input_hashes,
        "summary_sha256": sha256_file(report_path),
        "per_query_file": per_query_path.name,
        "per_query_sha256": sha256_file(per_query_path),
    }
    (output_dir / "development_metrics_manifest.json").write_text(
        json.dumps(output_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-dir", type=Path, required=True)
    parser.add_argument("--queries", type=Path, required=True)
    parser.add_argument("--qrels", type=Path, required=True)
    parser.add_argument("--qrels-manifest", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--code-commit", required=True)
    args = parser.parse_args()
    report = evaluate(
        args.base_dir, args.queries, args.qrels, args.qrels_manifest,
        args.output_dir, args.code_commit,
    )
    summary = {
        "evaluation_id": report["evaluation_id"],
        "complete_case_queries": report["eligibility"]["complete_case_queries"],
        "unresolved_u_queries": report["eligibility"]["unresolved_u_queries"],
        "primary_selection": report["primary_selection"],
        "leave_one_query_out": report["leave_one_query_out"],
        "u_sensitivity": report["u_sensitivity"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
