"""Fit một chỉ mục TF-IDF sparse cho corpus Title-only."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import scipy
import sklearn
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_csv(path: Path, rows: list[dict[str, Any]], columns: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build_index(corpus_dir: Path, config_path: Path, output_dir: Path) -> dict[str, Any]:
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Thư mục đầu ra đã có dữ liệu: {output_dir}")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    with (corpus_dir / "corpus_manifest.csv").open(encoding="utf-8-sig", newline="") as source:
        corpus_rows = list(csv.DictReader(source, strict=True))
    documents = [row for row in corpus_rows if row["title_clean"]]
    if not documents:
        raise ValueError("Corpus không có tiêu đề để fit TF-IDF.")

    params = config["vectorizer"]
    vectorizer = TfidfVectorizer(
        ngram_range=tuple(params["ngram_range"]),
        min_df=params["min_df"],
        max_df=params["max_df"],
        max_features=params["max_features"],
        sublinear_tf=params["sublinear_tf"],
        smooth_idf=params["smooth_idf"],
        norm=params["norm"],
        lowercase=params["lowercase"],
        strip_accents=params["strip_accents"],
        stop_words=params["stop_words"],
        token_pattern=params["token_pattern"],
        dtype=np.float32,
    )
    X_fit = vectorizer.fit_transform([row["title_clean"] for row in documents]).tocsr()
    row_nnz = np.diff(X_fit.indptr)
    zero_mask = row_nnz == 0
    index_mask = ~zero_mask
    X = X_fit[index_mask].tocsr()
    indexed_documents = [row for row, keep in zip(documents, index_mask, strict=True) if keep]
    zero_documents = [row for row, is_zero in zip(documents, zero_mask, strict=True) if is_zero]

    indexed_dois = [row["normalized_doi"] for row in indexed_documents]
    if len(indexed_dois) != X.shape[0] or len(set(indexed_dois)) != len(indexed_dois):
        raise ValueError("Ánh xạ hàng TF-IDF không khớp số hàng hoặc có DOI trùng.")
    if not np.isfinite(X.data).all():
        raise ValueError("TF-IDF có NaN hoặc vô cực.")
    norms = np.sqrt(np.asarray(X.multiply(X).sum(axis=1)).ravel())
    if len(norms) and not np.allclose(norms, 1.0, atol=1e-5):
        raise ValueError("Có vector tài liệu khác 0 không đạt chuẩn L2 gần 1.")

    output_dir.mkdir(parents=True, exist_ok=True)
    matrix_path = output_dir / "tfidf_matrix.npz"
    sparse.save_npz(matrix_path, X, compressed=True)
    model_path = output_dir / "tfidf_vectorizer.joblib"
    joblib.dump(vectorizer, model_path, compress=3)
    write_csv(
        output_dir / "tfidf_index_map.csv",
        [
            {
                "matrix_row": row_index,
                "normalized_doi": row["normalized_doi"],
                "source_file": row["source_file"],
                "record_number": row["record_number"],
                "citationStyle": row["citationStyle"],
            }
            for row_index, row in enumerate(indexed_documents)
        ],
        ["matrix_row", "normalized_doi", "source_file", "record_number", "citationStyle"],
    )
    write_csv(
        output_dir / "tfidf_zero_documents.csv",
        [
            {
                "normalized_doi": row["normalized_doi"],
                "source_file": row["source_file"],
                "record_number": row["record_number"],
                "exclusion_reason": "zero_vector_after_tfidf_fit",
            }
            for row in zero_documents
        ],
        ["normalized_doi", "source_file", "record_number", "exclusion_reason"],
    )
    vocabulary_rows = sorted(vectorizer.vocabulary_.items(), key=lambda item: item[1])
    write_csv(
        output_dir / "tfidf_vocabulary.csv",
        [
            {"feature_index": index, "term": term, "idf": float(vectorizer.idf_[index])}
            for term, index in vocabulary_rows
        ],
        ["feature_index", "term", "idf"],
    )

    density = float(X.nnz / (X.shape[0] * X.shape[1])) if X.shape[0] and X.shape[1] else 0.0
    matrix_bytes = int(X.data.nbytes + X.indices.nbytes + X.indptr.nbytes)
    metadata = {
        "config_id": config["config_id"],
        "scope": config["scope"],
        "corpus_manifest_sha256": file_sha256(corpus_dir / "corpus_manifest.csv"),
        "corpus_doi_list_sha256": file_sha256(corpus_dir / "corpus_doi_list.txt"),
        "tfidf_config_sha256": file_sha256(config_path),
        "N_fit": int(X_fit.shape[0]),
        "N_index": int(X.shape[0]),
        "zero_vector_count": len(zero_documents),
        "n_features": int(X.shape[1]),
        "shape_X_document_by_term": [int(X.shape[0]), int(X.shape[1])],
        "A_orientation": "term_by_document; X = A.T for scikit-learn",
        "nnz": int(X.nnz),
        "density": density,
        "csr_bytes_data_indices_indptr": matrix_bytes,
        "csr_data_dtype": str(X.data.dtype),
        "csr_indices_dtype": str(X.indices.dtype),
        "matrix_file_bytes_compressed": matrix_path.stat().st_size,
        "vectorizer_file_bytes": model_path.stat().st_size,
        "idf_finite": bool(np.isfinite(vectorizer.idf_).all()),
        "nonzero_document_l2_norm_min": float(norms.min()) if len(norms) else None,
        "nonzero_document_l2_norm_max": float(norms.max()) if len(norms) else None,
        "python_version": platform.python_version(),
        "numpy_version": np.__version__,
        "scipy_version": scipy.__version__,
        "scikit_learn_version": sklearn.__version__,
        "tokenizer_note": "sklearn default token pattern drops one-character terms such as R/C and tokenizes C++ as C, which is then dropped",
        "parser_accuracy": "not_independently_evaluated",
    }
    metadata_path = output_dir / "tfidf_metadata.json"
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    metadata["tfidf_matrix_sha256"] = file_sha256(matrix_path)
    metadata["tfidf_index_map_sha256"] = file_sha256(output_dir / "tfidf_index_map.csv")
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="Tạo ma trận TF-IDF sparse cho corpus Title-only.")
    parser.add_argument("--corpus-dir", type=Path, default=Path("/data/processed/corpus_title_current_14_v1"))
    parser.add_argument("--config", type=Path, default=Path("config/tfidf_baseline_v1.json"))
    parser.add_argument("--output-dir", type=Path, default=Path("/data/processed/tfidf_current_14_v1"))
    args = parser.parse_args()
    result = build_index(args.corpus_dir, args.config, args.output_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
