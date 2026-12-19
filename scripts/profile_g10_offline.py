"""Đo thời gian/RSS khi dựng lại chỉ mục hoặc SVD khóa để lấy số liệu offline."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import resource
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from build_lsa_embedding import build_embedding
from build_title_corpus import build_corpus
from build_tfidf_index import build_index


LOCK_SHA256 = "605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def peak_rss_bytes() -> int:
    # Linux reports ru_maxrss in KiB.
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024)


def profile(
    stage: str,
    lock_path: Path,
    corpus_dir: Path,
    input_dir: Path,
    data_root: Path,
    tfidf_dir: Path,
    tfidf_config: Path,
    lsa_config: Path,
    artifact_dir: Path,
    summary_path: Path,
) -> dict[str, Any]:
    lock_path = lock_path.resolve()
    artifact_dir = artifact_dir.resolve()
    summary_path = summary_path.resolve()
    for path in (lock_path,):
        if not path.is_file():
            raise FileNotFoundError(path)
    if artifact_dir.exists() and any(artifact_dir.iterdir()):
        raise FileExistsError(f"Profile artifact directory đã có dữ liệu: {artifact_dir}")
    lock_sha = sha256_file(lock_path)
    if lock_sha != LOCK_SHA256:
        raise ValueError("Config lock không khớp bản G8 đã khóa.")
    lock = read_json(lock_path)
    started = time.perf_counter()
    fit_seconds = None
    if stage == "corpus":
        metadata = build_corpus(input_dir, data_root, artifact_dir)
        if (metadata["corpus_manifest_sha256"] != lock["corpus"]["corpus_manifest_sha256"]
                or metadata["corpus_doi_list_sha256"] != lock["corpus"]["corpus_doi_sha256"]):
            raise ValueError("Corpus profile rebuild không khớp corpus/DOI hashes đã khóa.")
        fit_seconds = None
        output_files = (artifact_dir / "corpus_manifest.csv", artifact_dir / "corpus_doi_list.txt",
                        artifact_dir / "corpus_funnel.json")
        input_files = (input_dir / "title_audit.csv", input_dir / "doi_audit.csv",
                       Path("audit/assigned_files.csv"), Path("audit/manifest.csv"))
    elif stage == "tfidf":
        metadata = build_index(corpus_dir, tfidf_config, artifact_dir)
        expected_matrix = lock["corpus"]["tfidf_matrix_sha256"]
        expected_map = lock["corpus"]["tfidf_index_map_sha256"]
        if (metadata["tfidf_matrix_sha256"] != expected_matrix
                or metadata["tfidf_index_map_sha256"] != expected_map
                or metadata["tfidf_config_sha256"] != lock["tfidf"]["tfidf_config_sha256"]):
            raise ValueError("TF-IDF profile rebuild không tái lập ma trận/DOI map đã khóa.")
        output_files = (artifact_dir / "tfidf_matrix.npz", artifact_dir / "tfidf_index_map.csv",
                        artifact_dir / "tfidf_vectorizer.joblib")
        input_files = (corpus_dir / "corpus_manifest.csv", corpus_dir / "corpus_doi_list.txt", tfidf_config)
    elif stage == "lsa":
        metadata = build_embedding(tfidf_dir, lsa_config, artifact_dir)
        if (metadata["input_matrix_sha256"] != lock["corpus"]["tfidf_matrix_sha256"]
                or metadata["input_index_map_sha256"] != lock["corpus"]["tfidf_index_map_sha256"]
                or metadata["config_sha256"] != lock["svd"]["svd_config_sha256"]
                or metadata["k"] != lock["svd"]["selected_k"]):
            raise ValueError("LSA profile rebuild không dùng đúng matrix/config/k đã khóa.")
        fit_seconds = metadata["fit_transform_seconds"]
        output_files = (artifact_dir / "lsa_embeddings_l2.npy", artifact_dir / "lsa_components.npy",
                        artifact_dir / "lsa_model.joblib")
        input_files = (tfidf_dir / "tfidf_matrix.npz", tfidf_dir / "tfidf_index_map.csv", lsa_config)
    else:
        raise ValueError("stage phải là tfidf hoặc lsa.")
    wall_seconds = time.perf_counter() - started
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    result = {
        "profile_id": f"G10_OFFLINE_{stage.upper()}_current_14_v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "stage": stage,
        "scope": "profile rebuild only; does not replace or alter locked production artifacts",
        "config_lock_sha256": lock_sha,
        "wall_seconds_including_read_fit_and_save": wall_seconds,
        "fit_transform_seconds": fit_seconds,
        "process_peak_rss_bytes": peak_rss_bytes(),
        "python_version": platform.python_version(),
        "machine": platform.machine(),
        "input_sha256": {str(path): sha256_file(path) for path in input_files},
        "output_files": {
            path.name: {"bytes": path.stat().st_size, "sha256": sha256_file(path)}
            for path in output_files
        },
        "metadata": metadata,
    }
    summary_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("corpus", "tfidf", "lsa"), required=True)
    parser.add_argument("--lock", type=Path, default=Path("config/experiment_config.lock.json"))
    parser.add_argument("--corpus-dir", type=Path, default=Path("/data/processed/corpus_title_current_14_v1"))
    parser.add_argument("--input-dir", type=Path, default=Path("/data/processed/g1_audit_current_14"))
    parser.add_argument("--data-root", type=Path, default=Path("/data/giant"))
    parser.add_argument("--tfidf-dir", type=Path, default=Path("/data/processed/tfidf_current_14_v1_checked"))
    parser.add_argument("--tfidf-config", type=Path, default=Path("config/tfidf_baseline_v1.json"))
    parser.add_argument("--lsa-config", type=Path, default=Path("config/svd_e1_test_k50_locked.json"))
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()
    result = profile(args.stage, args.lock, args.corpus_dir, args.input_dir, args.data_root,
                     args.tfidf_dir, args.tfidf_config, args.lsa_config, args.artifact_dir, args.summary)
    print(json.dumps({
        "profile_id": result["profile_id"],
        "wall_seconds_including_read_fit_and_save": result["wall_seconds_including_read_fit_and_save"],
        "fit_transform_seconds": result["fit_transform_seconds"],
        "process_peak_rss_bytes": result["process_peak_rss_bytes"],
        "output_bytes": {name: value["bytes"] for name, value in result["output_files"].items()},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
