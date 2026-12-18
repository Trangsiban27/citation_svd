"""Fit một embedding LSA thăm dò trên ma trận TF-IDF sparse đã lưu."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import scipy
import sklearn
from scipy import sparse
from sklearn.decomposition import TruncatedSVD


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_embedding(index_dir: Path, config_path: Path, output_dir: Path) -> dict[str, Any]:
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục đầu ra đã có dữ liệu: {output_dir}")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    matrix_path = index_dir / "tfidf_matrix.npz"
    map_path = index_dir / "tfidf_index_map.csv"
    X = sparse.load_npz(matrix_path).tocsr()
    with map_path.open(encoding="utf-8-sig", newline="") as source:
        row_map = list(csv.DictReader(source, strict=True))
    if X.shape[0] != len(row_map):
        raise ValueError("Ma trận TF-IDF và ánh xạ hàng–DOI không cùng số hàng.")
    if [int(row["matrix_row"]) for row in row_map] != list(range(X.shape[0])):
        raise ValueError("Chỉ số hàng trong ánh xạ DOI không liên tục.")
    if len({row["normalized_doi"] for row in row_map}) != len(row_map):
        raise ValueError("Ánh xạ hàng–DOI có DOI trùng.")

    k = int(config["n_components"])
    if k >= min(X.shape):
        raise ValueError(f"k={k} phải nhỏ hơn min(shape(X))={min(X.shape)}.")
    model = TruncatedSVD(
        n_components=k,
        algorithm=config["algorithm"],
        n_iter=int(config["n_iter"]),
        n_oversamples=int(config["n_oversamples"]),
        power_iteration_normalizer=config["power_iteration_normalizer"],
        random_state=int(config["random_state"]),
        tol=float(config["tol"]),
    )
    started = time.perf_counter()
    projected = model.fit_transform(X)
    fit_transform_seconds = time.perf_counter() - started

    W = model.components_.T
    orthogonality_error = float(np.max(np.abs(W.T @ W - np.eye(k))))
    projection_energy = float(np.square(projected, dtype=np.float64).sum())
    input_energy = float(X.multiply(X).sum())
    retained_energy = projection_energy / input_energy if input_energy else 0.0
    relative_projection_error = float(np.sqrt(max(0.0, 1.0 - retained_energy)))
    if not np.isfinite(projected).all() or not np.isfinite(model.components_).all():
        raise ValueError("Embedding hoặc components có NaN/vô cực.")
    if orthogonality_error > 1e-3:
        raise ValueError(f"components không trực chuẩn đủ về số học: {orthogonality_error}")

    norms = np.linalg.norm(projected, axis=1)
    zero_mask = norms <= 1e-12
    normalized = np.zeros_like(projected, dtype=np.float32)
    np.divide(projected, norms[:, None], out=normalized, where=~zero_mask[:, None])
    normalized_norms = np.linalg.norm(normalized[~zero_mask], axis=1)
    if len(normalized_norms) and not np.allclose(normalized_norms, 1.0, atol=1e-5):
        raise ValueError("Embedding khác 0 không đạt chuẩn L2 gần 1.")

    output_dir.mkdir(parents=True, exist_ok=True)
    embeddings_path = output_dir / "lsa_embeddings_l2.npy"
    components_path = output_dir / "lsa_components.npy"
    model_path = output_dir / "lsa_model.joblib"
    norms_path = output_dir / "lsa_projection_norms.npy"
    np.save(embeddings_path, normalized)
    np.save(components_path, model.components_)
    np.save(norms_path, norms.astype(np.float32))
    joblib.dump(model, model_path, compress=3)
    singular_path = output_dir / "singular_values.csv"
    with singular_path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.writer(destination, lineterminator="\n")
        writer.writerow(["component", "singular_value"])
        writer.writerows((i + 1, float(value)) for i, value in enumerate(model.singular_values_))

    metadata = {
        "run_id": config["run_id"],
        "scope": config["scope"],
        "selection_status": config["selection_status"],
        "input_matrix_sha256": sha256_file(matrix_path),
        "input_index_map_sha256": sha256_file(map_path),
        "config_sha256": sha256_file(config_path),
        "input_shape_document_by_term": [int(value) for value in X.shape],
        "embedding_shape_document_by_k": [int(value) for value in normalized.shape],
        "k": k,
        "algorithm": model.algorithm,
        "n_iter": model.n_iter,
        "n_oversamples": model.n_oversamples,
        "power_iteration_normalizer": model.power_iteration_normalizer,
        "tol": model.tol,
        "random_state": config["random_state"],
        "dtype_input": str(X.dtype),
        "dtype_embedding": str(normalized.dtype),
        "scikit_learn_version": sklearn.__version__,
        "numpy_version": np.__version__,
        "scipy_version": scipy.__version__,
        "python_version": platform.python_version(),
        "fit_transform_seconds": fit_transform_seconds,
        "projection_energy_numerator": projection_energy,
        "input_frobenius_energy_denominator": input_energy,
        "R_k_projection_energy": retained_energy,
        "E_k_relative_projection_error": relative_projection_error,
        "max_orthogonality_error_WtW_minus_I": orthogonality_error,
        "projected_zero_document_count": int(zero_mask.sum()),
        "embedding_nonzero_l2_norm_min": float(normalized_norms.min()) if len(normalized_norms) else None,
        "embedding_nonzero_l2_norm_max": float(normalized_norms.max()) if len(normalized_norms) else None,
        "embedding_file_bytes": embeddings_path.stat().st_size,
        "components_file_bytes": components_path.stat().st_size,
        "model_file_bytes": model_path.stat().st_size,
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "method_note": "R/E use ||XW||_F^2 / ||X||_F^2; randomized SVD is approximate; explained_variance_ratio_ is not used for this metric",
    }
    metadata_path = output_dir / "lsa_metadata.json"
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (output_dir / "svd_summary.csv").open("w", encoding="utf-8", newline="") as destination:
        writer = csv.writer(destination, lineterminator="\n")
        writer.writerow(["run_id", "k", "R_k_projection_energy", "E_k_relative_projection_error", "fit_transform_seconds"])
        writer.writerow(
            [
                metadata["run_id"],
                metadata["k"],
                metadata["R_k_projection_energy"],
                metadata["E_k_relative_projection_error"],
                metadata["fit_transform_seconds"],
            ]
        )
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="Fit embedding LSA thăm dò từ ma trận TF-IDF CSR.")
    parser.add_argument("--index-dir", type=Path, default=Path("/data/processed/tfidf_current_14_v1_checked"))
    parser.add_argument("--config", type=Path, default=Path("config/svd_exploratory_k100.json"))
    parser.add_argument("--output-dir", type=Path, default=Path("/data/processed/lsa_current_14_k100_pilot"))
    args = parser.parse_args()
    result = build_embedding(args.index_dir, args.config, args.output_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
