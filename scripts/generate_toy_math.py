"""Sinh ví dụ TF-IDF và SVD chính xác trên ba câu toy trong đề cương."""

from __future__ import annotations

import json
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


DOCUMENTS = [
    "svd matrix retrieval",
    "lsa svd retrieval",
    "tfidf retrieval matrix",
]
TOY_TERM_ORDER = ["svd", "matrix", "retrieval", "lsa", "tfidf"]


def generate() -> dict[str, Any]:
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 1),
        min_df=1,
        max_df=1.0,
        max_features=None,
        sublinear_tf=True,
        smooth_idf=True,
        norm=None,
        stop_words=None,
        dtype=np.float64,
    )
    X_raw = vectorizer.fit_transform(DOCUMENTS).toarray().T
    feature_order = vectorizer.get_feature_names_out().tolist()
    term_indices = [feature_order.index(term) for term in TOY_TERM_ORDER]
    A_raw = X_raw[term_indices, :]
    idf = vectorizer.idf_[term_indices]
    norms = np.linalg.norm(A_raw, axis=0)
    A_l2 = A_raw / norms

    U, singular_values, Vt = np.linalg.svd(A_l2, full_matrices=False)
    ranks: dict[str, Any] = {}
    total_energy = float(np.square(A_l2).sum())
    for k in (1, 2):
        approximation = (U[:, :k] * singular_values[:k]) @ Vt[:k, :]
        retained = float(np.square(singular_values[:k]).sum() / total_energy)
        relative_error = float(np.linalg.norm(A_l2 - approximation, ord="fro") / np.linalg.norm(A_l2, ord="fro"))
        ranks[str(k)] = {
            "retained_energy": retained,
            "relative_frobenius_error": relative_error,
            "rank_k_approximation": approximation.tolist(),
        }

    expected_idf = np.array([1.2876820724517808, 1.2876820724517808, 1.0, 1.6931471805599454, 1.6931471805599454])
    if not np.allclose(idf, expected_idf, atol=1e-12):
        raise ValueError("IDF toy không khớp giá trị kỳ vọng trong đề cương.")
    if not np.allclose(A_l2[:, 0], [0.6198, 0.6198, 0.4813, 0.0, 0.0], atol=5e-5):
        raise ValueError("Cột d1 sau chuẩn hóa L2 không khớp ví dụ trong đề cương.")
    if not np.allclose(singular_values, [1.3659, 0.9050, 0.5616], atol=5e-4):
        raise ValueError("Giá trị kỳ dị toy không khớp ví dụ trong đề cương.")
    if not np.isclose(ranks["1"]["retained_energy"], 0.6219, atol=5e-4):
        raise ValueError("Năng lượng giữ lại hạng 1 không khớp ví dụ trong đề cương.")
    if not np.isclose(ranks["2"]["retained_energy"], 0.8949, atol=5e-4):
        raise ValueError("Năng lượng giữ lại hạng 2 không khớp ví dụ trong đề cương.")

    return {
        "documents": DOCUMENTS,
        "term_order": TOY_TERM_ORDER,
        "N_fit": len(DOCUMENTS),
        "idf": {term: float(value) for term, value in zip(TOY_TERM_ORDER, idf, strict=True)},
        "A_raw_term_by_document": A_raw.tolist(),
        "column_l2_norms": norms.tolist(),
        "A_l2_term_by_document": A_l2.tolist(),
        "U_exact_svd": U.tolist(),
        "Sigma_exact_svd_diagonal_matrix": np.diag(singular_values).tolist(),
        "Vt_exact_svd": Vt.tolist(),
        "singular_values": singular_values.tolist(),
        "ranks": ranks,
        "matrix_orientation": "A = term by document; X = A.T for scikit-learn",
    }


if __name__ == "__main__":
    print(json.dumps(generate(), ensure_ascii=False, indent=2))
