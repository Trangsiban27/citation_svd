"""Tổng hợp OOV/coverage cho 40 query đã khóa mà không tạo ranking hay nhãn."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np

from retrieve_query import query_diagnostics


LOCK_SHA256 = "605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57"
QUERY_SHA256 = "5f284ac6bb81370b1b4766c75384903b8f0660a64cc35b2f849622d37714d7e5"
POOL_ID = "POOL_TEST_current_14_q40_v1_tfidf_lsa_k50_top10"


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


def mean(values: list[float]) -> float | None:
    return float(np.mean(values)) if values else None


def summarise(rows: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(rows)
    output: dict[str, Any] = {"query_count": total}
    for prefix, count_field, oov_field, coverage_field in (
        ("unigram", "unigram_count", "unigram_oov_count", "unigram_coverage"),
        ("unique_unigram", "unique_unigram_count", "unique_unigram_oov_count", "unique_unigram_coverage"),
        ("feature", "feature_count", "feature_oov_count", "feature_coverage"),
    ):
        token_count = sum(int(row[count_field]) for row in rows)
        oov_count = sum(int(row[oov_field]) for row in rows)
        coverages = [float(row[coverage_field]) for row in rows if row[coverage_field] is not None]
        output[f"{prefix}_count_total"] = token_count
        output[f"{prefix}_oov_total"] = oov_count
        output[f"{prefix}_coverage_micro"] = 1.0 - oov_count / token_count if token_count else None
        output[f"{prefix}_coverage_mean_query"] = mean(coverages)
        output[f"{prefix}_coverage_min_query"] = min(coverages) if coverages else None
        output[f"{prefix}_coverage_max_query"] = max(coverages) if coverages else None
    output["tfidf_query_zero_count"] = sum(bool(row["tfidf_query_zero"]) for row in rows)
    output["lsa_query_zero_count"] = sum(row["lsa_query_zero"] is True for row in rows)
    return output


def summarise_diagnostics(
    queries_path: Path,
    lock_path: Path,
    tfidf_dir: Path,
    lsa_dir: Path,
    dev_diagnostics_path: Path,
    test_diagnostics_path: Path,
    output_dir: Path,
) -> dict[str, Any]:
    paths = [queries_path, lock_path, tfidf_dir / "tfidf_vectorizer.joblib",
             tfidf_dir / "tfidf_metadata.json", lsa_dir / "lsa_model.joblib",
             lsa_dir / "lsa_metadata.json", dev_diagnostics_path, test_diagnostics_path]
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(f"Thiếu input: {path}")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục output đã có dữ liệu: {output_dir}")
    if sha256_file(lock_path) != LOCK_SHA256 or sha256_file(queries_path) != QUERY_SHA256:
        raise ValueError("Config lock hoặc query CSV không khớp bản đã khóa.")
    lock = read_json(lock_path)
    if (lock.get("status") != "locked_before_test" or lock.get("svd", {}).get("selected_k") != 50
            or lock.get("pooling", {}).get("pool_id_template") != POOL_ID):
        raise ValueError("Config lock không thuộc G9 test k=50 đã khóa.")
    tfidf_metadata = read_json(tfidf_dir / "tfidf_metadata.json")
    lsa_metadata = read_json(lsa_dir / "lsa_metadata.json")
    if (tfidf_metadata.get("tfidf_config_sha256") != lock["tfidf"]["tfidf_config_sha256"]
            or lsa_metadata.get("config_sha256") != lock["svd"]["svd_config_sha256"]
            or lsa_metadata.get("k") != 50
            or lsa_metadata.get("input_matrix_sha256") != lock["corpus"]["tfidf_matrix_sha256"]):
        raise ValueError("Vectorizer hoặc LSA model không khớp config lock.")

    query_rows = read_csv(queries_path)
    if len(query_rows) != 40 or len({row["query_id"] for row in query_rows}) != 40:
        raise ValueError("Cần đúng 40 query duy nhất.")
    if any(row["query_set_id"] != lock["queries"]["query_set_id"]
           or row["approval_status"] != "approved" or row["review_status"] != "approved"
           for row in query_rows):
        raise ValueError("Query set chưa ở trạng thái đã duyệt/khóa.")

    vectorizer = joblib.load(tfidf_dir / "tfidf_vectorizer.joblib")
    lsa_model = joblib.load(lsa_dir / "lsa_model.joblib")
    result_rows: list[dict[str, Any]] = []
    for row in query_rows:
        query = row["query_text"]
        details = query_diagnostics(vectorizer, query)
        query_vector = vectorizer.transform([query]).tocsr()
        tfidf_zero = query_vector.nnz == 0
        lsa_zero: bool | None = None
        projected_norm: float | None = None
        if not tfidf_zero:
            projected = np.asarray(lsa_model.transform(query_vector)).ravel()
            projected_norm = float(np.linalg.norm(projected))
            lsa_zero = projected_norm <= 1e-12
        result_rows.append({
            "query_id": row["query_id"],
            "split": row["split"],
            "category": row["category"],
            "information_need_id": row["information_need_id"],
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
        })

    # Đối soát các trường có sẵn với diagnostics đã ghi khi tạo dev/test runs.
    dev_rows = read_csv(dev_diagnostics_path)
    test_rows = read_csv(test_diagnostics_path)
    expected_runs = {
        "development": {"E1_T0_dev_current_14_q40_v1_top10", "E1_T1_k50_dev_current_14_q40_v1_top10"},
        "test": {lock["run_ids"]["baseline_test"], lock["run_ids"]["lsa_test"]},
    }
    cached: dict[tuple[str, str, str], dict[str, str]] = {}
    for split, diagnostics in (("development", dev_rows), ("test", test_rows)):
        for item in diagnostics:
            if item["run_id"] not in expected_runs[split]:
                continue
            system = item.get("system_id") or ("E1_T0" if "E1_T0_" in item["run_id"] else "E1_T1_k50")
            cached[(split, item["query_id"], system)] = item
    comparisons = 0
    for result in result_rows:
        for system in ("E1_T0", "E1_T1_k50"):
            old = cached.get((result["split"], result["query_id"], system))
            if old is None:
                raise ValueError(f"Thiếu diagnostics đã lưu: {result['query_id']} {system}.")
            for field in ("unigram_count", "unigram_oov_count", "unigram_coverage",
                          "feature_count", "feature_oov_count", "feature_coverage", "tfidf_query_zero"):
                old_value = old.get(field, "")
                new_value = result[field]
                if field.endswith("coverage"):
                    if abs(float(old_value) - float(new_value)) > 1e-12:
                        raise ValueError(f"Diagnostics không khớp {field}: {result['query_id']} {system}.")
                elif str(new_value).lower() != str(old_value).lower():
                    raise ValueError(f"Diagnostics không khớp {field}: {result['query_id']} {system}.")
            if system == "E1_T1_k50" and old.get("lsa_query_zero", "").lower() != str(result["lsa_query_zero"]).lower():
                raise ValueError(f"Diagnostics không khớp lsa_query_zero: {result['query_id']}.")
            comparisons += 1

    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in result_rows:
        groups["all_40"].append(row)
        groups[row["split"]].append(row)
        groups[f"{row['split']}_{row['category']}"] .append(row)
    summary = {
        "evaluation_id": "G10_QUERY_DIAGNOSTICS_current_14_q40_v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "query_set_id": lock["queries"]["query_set_id"],
        "lock_sha256": LOCK_SHA256,
        "query_sha256": QUERY_SHA256,
        "query_count": len(result_rows),
        "diagnostic_algorithm": "vectorizer.build_analyzer(), vectorizer.transform(), locked SVD model.transform(); no ranking or label creation",
        "zero_vector_policy": "tfidf_query_zero is measured from transformed sparse query; lsa_query_zero is measured from locked projection norm <= 1e-12",
        "matched_saved_run_rows": comparisons,
        "group_summaries": {name: summarise(rows) for name, rows in sorted(groups.items())},
        "input_sha256": {str(path): sha256_file(path) for path in paths},
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "query_diagnostics_40.csv"
    with csv_path.open("x", encoding="utf-8", newline="") as destination:
        fields = list(result_rows[0])
        writer = csv.DictWriter(destination, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(result_rows)
    summary_path = output_dir / "query_diagnostics_summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest = {
        "evaluation_id": summary["evaluation_id"],
        "query_set_id": summary["query_set_id"],
        "lock_sha256": LOCK_SHA256,
        "query_sha256": QUERY_SHA256,
        "matched_saved_run_rows": comparisons,
        "input_sha256": summary["input_sha256"],
        "csv_sha256": sha256_file(csv_path),
        "summary_sha256": sha256_file(summary_path),
    }
    (output_dir / "query_diagnostics_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queries", type=Path, default=Path("queries/queries_current_14_v1.csv"))
    parser.add_argument("--lock", type=Path, default=Path("config/experiment_config.lock.json"))
    parser.add_argument("--tfidf-dir", type=Path, default=Path("/data/processed/tfidf_current_14_v1_checked"))
    parser.add_argument("--lsa-dir", type=Path, default=Path("/data/processed/lsa_e1_test_locked_k50"))
    parser.add_argument("--dev-diagnostics", type=Path, default=Path("/data/processed/g7_dev_pool_current_14_q40_v1/query_diagnostics.csv"))
    parser.add_argument("--test-diagnostics", type=Path, default=Path("/data/processed/g9_test_pool_current_14_q40_v1/query_diagnostics.csv"))
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    summary = summarise_diagnostics(
        args.queries, args.lock, args.tfidf_dir, args.lsa_dir,
        args.dev_diagnostics, args.test_diagnostics, args.output_dir,
    )
    print(json.dumps(summary["group_summaries"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
