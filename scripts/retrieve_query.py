"""Truy xuất Top-K thử nghiệm bằng TF-IDF hoặc embedding LSA đã lưu."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from scipy import sparse


DEFAULT_PROCESSED = Path("/data/processed")


def load_index(index_dir: Path, corpus_dir: Path) -> tuple[Any, sparse.csr_matrix, list[dict[str, str]], dict[str, dict[str, str]]]:
    vectorizer = joblib.load(index_dir / "tfidf_vectorizer.joblib")
    matrix = sparse.load_npz(index_dir / "tfidf_matrix.npz").tocsr()
    with (index_dir / "tfidf_index_map.csv").open(encoding="utf-8-sig", newline="") as source:
        row_map = list(csv.DictReader(source, strict=True))
    with (corpus_dir / "corpus_manifest.csv").open(encoding="utf-8-sig", newline="") as source:
        corpus = {row["normalized_doi"]: row for row in csv.DictReader(source, strict=True)}

    if matrix.shape[0] != len(row_map):
        raise ValueError("Ma trận TF-IDF và ánh xạ DOI không cùng số hàng.")
    if [int(row["matrix_row"]) for row in row_map] != list(range(matrix.shape[0])):
        raise ValueError("Chỉ số hàng trong ánh xạ DOI không liên tục.")
    if len({row["normalized_doi"] for row in row_map}) != len(row_map):
        raise ValueError("Ánh xạ chỉ mục có DOI trùng.")
    if any(row["normalized_doi"] not in corpus for row in row_map):
        raise ValueError("Có DOI chỉ mục không truy được về manifest corpus.")
    return vectorizer, matrix, row_map, corpus


def query_diagnostics(vectorizer: Any, query: str) -> dict[str, Any]:
    vocabulary = vectorizer.vocabulary_
    analyzer = vectorizer.build_analyzer()
    features = analyzer(query)
    preprocessor = vectorizer.build_preprocessor()
    tokenizer = vectorizer.build_tokenizer()
    unigrams = tokenizer(preprocessor(query))
    stop_words = vectorizer.get_stop_words()
    if stop_words:
        unigrams = [token for token in unigrams if token not in stop_words]

    unigram_oov = [token for token in unigrams if token not in vocabulary]
    unique_unigrams = sorted(set(unigrams))
    unique_unigram_oov = [token for token in unique_unigrams if token not in vocabulary]
    feature_oov = [feature for feature in features if feature not in vocabulary]
    return {
        "unigram_count": len(unigrams),
        "unigram_oov_count": len(unigram_oov),
        "unigram_coverage": 1.0 - len(unigram_oov) / len(unigrams) if unigrams else None,
        "unigram_oov_terms": unigram_oov,
        "unique_unigram_count": len(unique_unigrams),
        "unique_unigram_oov_count": len(unique_unigram_oov),
        "unique_unigram_coverage": 1.0 - len(unique_unigram_oov) / len(unique_unigrams) if unique_unigrams else None,
        "unique_unigram_oov_terms": unique_unigram_oov,
        "feature_count": len(features),
        "feature_oov_count": len(feature_oov),
        "feature_coverage": 1.0 - len(feature_oov) / len(features) if features else None,
        "feature_oov_terms": feature_oov,
    }


def retrieve(
    query: str,
    method: str,
    top_k: int,
    index_dir: Path,
    corpus_dir: Path,
    lsa_dir: Path,
) -> dict[str, Any]:
    if not query.strip():
        raise ValueError("Câu truy vấn rỗng.")
    if method not in {"tfidf", "lsa"}:
        raise ValueError("method phải là tfidf hoặc lsa.")
    if top_k < 1:
        raise ValueError("top-k phải ít nhất là 1.")

    vectorizer, X, row_map, corpus = load_index(index_dir, corpus_dir)
    q_tfidf = vectorizer.transform([query]).tocsr()
    diagnostics = query_diagnostics(vectorizer, query)
    diagnostics["tfidf_query_zero"] = bool(q_tfidf.nnz == 0)
    diagnostics["lsa_query_zero"] = None

    if q_tfidf.nnz == 0:
        return {
            "method": method,
            "status": "empty_query_vector",
            "reason": "tfidf_query_zero",
            "diagnostics": diagnostics,
            "results": [],
        }

    if method == "tfidf":
        scores = np.asarray((X @ q_tfidf.T).toarray()).ravel()
    else:
        model = joblib.load(lsa_dir / "lsa_model.joblib")
        embeddings = np.load(lsa_dir / "lsa_embeddings_l2.npy", mmap_mode="r")
        q_lsa = np.asarray(model.transform(q_tfidf)).ravel()
        q_norm = float(np.linalg.norm(q_lsa))
        diagnostics["lsa_query_zero"] = bool(q_norm <= 1e-12)
        if q_norm <= 1e-12:
            return {
                "method": method,
                "status": "empty_query_projection",
                "reason": "lsa_query_zero",
                "diagnostics": diagnostics,
                "results": [],
            }
        scores = np.asarray(embeddings @ (q_lsa / q_norm)).ravel()

    dois = np.asarray([row["normalized_doi"] for row in row_map], dtype=str)
    order = np.lexsort((dois, -scores))[: min(top_k, len(row_map))]
    results = []
    for rank, row_index in enumerate(order, start=1):
        source = row_map[int(row_index)]
        document = corpus[source["normalized_doi"]]
        results.append(
            {
                "rank": rank,
                "normalized_doi": source["normalized_doi"],
                "title": document["title_clean"],
                "score": float(scores[row_index]),
                "source_file": source["source_file"],
                "record_number": int(source["record_number"]),
                "citationStyle": source["citationStyle"],
            }
        )
    return {
        "method": method,
        "status": "exploratory_no_qrels",
        "top_k_requested": top_k,
        "diagnostics": diagnostics,
        "results": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Xếp hạng Top-K bằng TF-IDF hoặc LSA, không gán nhãn relevance.")
    parser.add_argument("--query", required=True, help="Câu truy vấn tiếng Anh.")
    parser.add_argument("--method", choices=("tfidf", "lsa"), required=True)
    parser.add_argument("--top-k", type=int, default=10)
    parser.add_argument("--index-dir", type=Path, default=DEFAULT_PROCESSED / "tfidf_current_14_v1_checked")
    parser.add_argument("--corpus-dir", type=Path, default=DEFAULT_PROCESSED / "corpus_title_current_14_v1")
    parser.add_argument("--lsa-dir", type=Path, default=DEFAULT_PROCESSED / "lsa_current_14_k100_pilot")
    args = parser.parse_args()
    output = retrieve(args.query, args.method, args.top_k, args.index_dir, args.corpus_dir, args.lsa_dir)
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
