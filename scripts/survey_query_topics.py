"""Khảo sát title bằng cụm từ chủ đề, không xếp hạng và không tạo qrels."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any


TOKEN_PATTERN = re.compile(r"(?u)\b\w+\b")
SPECIALIZED_ANCHORS = {
    "DEV-S-01": ["singular value decomposition", "low rank matrix approximation", "truncated svd", "svd"],
    "DEV-S-02": ["finite element", "composite shell", "shell structure", "composite material"],
    "DEV-S-03": ["supply chain", "sensor network", "risk monitoring", "supply chain risk"],
    "TEST-S-01": ["single cell rna sequencing", "rna sequencing", "differential expression", "gene expression"],
    "TEST-S-02": ["graph neural network", "molecular property", "graph convolution", "molecular properties"],
    "TEST-S-03": ["causal effect", "inverse probability", "propensity score", "causal inference"],
    "TEST-S-04": ["approximate nearest neighbor", "nearest neighbor search", "product quantization", "vector quantization"],
    "TEST-S-05": ["bayesian optimization", "neural architecture search", "architecture optimization"],
    "TEST-S-06": ["named entity recognition", "entity recognition", "biomedical literature", "biomedical text"],
    "TEST-S-07": ["adversarial robustness", "adversarial attack", "transformer language model", "robustness"],
    "TEST-S-08": ["molecular docking", "binding affinity", "drug target", "docking"],
    "TEST-S-09": ["spectral graph clustering", "spectral clustering", "graph clustering", "community detection", "community structure"],
    "TEST-S-10": ["microRNA", "miRNA", "cancer subtype", "expression profile"],
}
SPECIALIZED_REQUIRED_GROUPS = {
    "DEV-S-01": [["singular value decomposition", "svd"], ["low rank", "matrix approximation"]],
    "DEV-S-02": [["finite element"], ["composite"], ["shell"]],
    "DEV-S-03": [["supply chain"], ["risk"], ["sensor network", "sensor networks"]],
    "TEST-S-01": [["single cell", "single-cell", "scrna"], ["rna sequencing", "transcriptomics", "differential expression"]],
    "TEST-S-02": [["graph neural network", "graph convolution", "gnn"], ["molecular property", "molecular properties", "drug property"]],
    "TEST-S-03": [["causal effect", "causal inference"], ["inverse probability", "propensity score"]],
    "TEST-S-04": [["nearest neighbor search", "nearest neighbour search"], ["approximate", "product quantization", "vector quantization"]],
    "TEST-S-05": [["bayesian optimization", "bayesian optimisation"], ["neural architecture search", "architecture search"]],
    "TEST-S-06": [["named entity recognition", "entity recognition", "ner"], ["biomedical", "bio medical"]],
    "TEST-S-07": [["adversarial"], ["robustness", "attack"], ["transformer", "bert", "language model"]],
    "TEST-S-08": [["docking"], ["molecular", "ligand", "drug target", "binding affinity"]],
    "TEST-S-09": [["spectral clustering", "spectral graph"], ["graph", "community", "network"]],
    "TEST-S-10": [["microrna", "mirna"], ["cancer", "tumor", "subtype", "expression"]],
}
THEME_PHRASES = {
    "machine_learning": ["machine learning"],
    "neural_networks": ["neural networks"],
    "deep_learning": ["deep learning"],
    "computer_vision": ["computer vision"],
    "renewable_energy": ["renewable energy"],
    "solar_energy": ["solar energy"],
}


def tokens(value: str) -> set[str]:
    return {token.lower() for token in TOKEN_PATTERN.findall(value)}


def ordered_tokens(value: str) -> list[str]:
    return [token.lower() for token in TOKEN_PATTERN.findall(value)]


def contains_phrase(title_tokens: list[str], phrase_tokens: list[str]) -> bool:
    width = len(phrase_tokens)
    return bool(width) and any(
        title_tokens[start : start + width] == phrase_tokens
        for start in range(len(title_tokens) - width + 1)
    )


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source, strict=True))


def write_rows(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def survey(corpus_path: Path, query_path: Path, output_dir: Path) -> dict[str, Any]:
    corpus_rows = [row for row in read_csv(corpus_path) if row.get("title_clean")]
    queries = read_csv(query_path)
    by_query = {row["query_id"]: row for row in queries}
    if set(SPECIALIZED_ANCHORS) != {key for key, row in by_query.items() if row["category"] == "S"}:
        raise ValueError("Danh sách Specialized trong CSV không khớp lược đồ khảo sát.")

    documents: list[dict[str, Any]] = []
    for row in corpus_rows:
        documents.append(
            {
                "doi": row["normalized_doi"],
                "title": row["title_clean"],
                "tokens": ordered_tokens(row["title_clean"]),
            }
        )

    anchor_rows: list[dict[str, Any]] = []
    sample_rows: list[dict[str, Any]] = []
    topic_rows: list[dict[str, Any]] = []
    compound_sample_rows: list[dict[str, Any]] = []
    topic_sets: dict[str, set[str]] = {}
    for query_id, anchors in SPECIALIZED_ANCHORS.items():
        matched_by_anchor: dict[str, list[dict[str, Any]]] = {}
        for anchor in anchors:
            anchor_tokens = ordered_tokens(anchor)
            matched = [doc for doc in documents if contains_phrase(doc["tokens"], anchor_tokens)]
            matched_by_anchor[anchor] = matched
            anchor_rows.append(
                {
                    "query_id": query_id,
                    "anchor": anchor,
                    "candidate_doi_count": len({doc["doi"] for doc in matched}),
                }
            )
        union_by_doi: dict[str, dict[str, Any]] = {}
        for anchor, matches in matched_by_anchor.items():
            for doc in matches:
                item = union_by_doi.setdefault(doc["doi"], {**doc, "matched_anchors": []})
                item["matched_anchors"].append(anchor)
        query_topic = by_query[query_id]["information_need"]
        required_groups = SPECIALIZED_REQUIRED_GROUPS[query_id]
        compound_matches = [
            doc
            for doc in documents
            if all(
                any(contains_phrase(doc["tokens"], ordered_tokens(phrase)) for phrase in alternatives)
                for alternatives in required_groups
            )
        ]
        topic_rows.append(
            {
                "query_id": query_id,
                "information_need": query_topic,
                "candidate_doi_count_any_anchor": len(union_by_doi),
                "candidate_doi_count_all_concepts": len({doc["doi"] for doc in compound_matches}),
                "required_title_concepts": " AND ".join("(" + " OR ".join(group) + ")" for group in required_groups),
            }
        )
        for doc in sorted(compound_matches, key=lambda item: item["doi"])[:5]:
            compound_sample_rows.append(
                {
                    "query_id": query_id,
                    "normalized_doi": doc["doi"],
                    "title_candidate": doc["title"],
                }
            )
        ranked_anchors = sorted(anchors, key=lambda anchor: (-len(tokens(anchor)), anchor))
        sampled: set[str] = set()
        for anchor in ranked_anchors:
            for doc in sorted(matched_by_anchor[anchor], key=lambda item: item["doi"]):
                if doc["doi"] in sampled:
                    continue
                sampled.add(doc["doi"])
                sample_rows.append(
                    {
                        "query_id": query_id,
                        "normalized_doi": doc["doi"],
                        "matched_anchors": "|".join(union_by_doi[doc["doi"]]["matched_anchors"]),
                        "title_candidate": doc["title"],
                    }
                )
                if sum(1 for row in sample_rows if row["query_id"] == query_id) >= 5:
                    break
            if sum(1 for row in sample_rows if row["query_id"] == query_id) >= 5:
                break
        topic_sets[query_id] = set(union_by_doi)

    phrase_sets: dict[str, set[str]] = {}
    for theme, phrases in THEME_PHRASES.items():
        matches = set()
        for phrase in phrases:
            phrase_tokens = ordered_tokens(phrase)
            matches.update(doc["doi"] for doc in documents if contains_phrase(doc["tokens"], phrase_tokens))
        phrase_sets[theme] = matches
    energy_set = phrase_sets["renewable_energy"] | phrase_sets["solar_energy"]
    phrase_sets["energy_union"] = energy_set

    diversity_rows = []
    theme_names = list(THEME_PHRASES) + ["energy_union"]
    for left_index, left in enumerate(theme_names):
        for right in theme_names[left_index + 1 :]:
            diversity_rows.append(
                {
                    "theme_a": left,
                    "theme_b": right,
                    "doi_count_a": len(phrase_sets[left]),
                    "doi_count_b": len(phrase_sets[right]),
                    "shared_doi_count": len(phrase_sets[left] & phrase_sets[right]),
                    "jaccard": (
                        len(phrase_sets[left] & phrase_sets[right])
                        / len(phrase_sets[left] | phrase_sets[right])
                        if phrase_sets[left] | phrase_sets[right]
                        else 0.0
                    ),
                }
            )

    write_rows(output_dir / "specialized_topic_candidates.csv", topic_rows, list(topic_rows[0]))
    write_rows(output_dir / "specialized_anchor_counts.csv", anchor_rows, list(anchor_rows[0]))
    write_rows(output_dir / "specialized_title_samples.csv", sample_rows, list(sample_rows[0]))
    write_rows(output_dir / "specialized_compound_title_samples.csv", compound_sample_rows, ["query_id", "normalized_doi", "title_candidate"])
    write_rows(output_dir / "query_theme_overlap.csv", diversity_rows, list(diversity_rows[0]))

    summary = {
        "corpus_document_count": len(documents),
        "specialized_query_count": len(topic_rows),
        "specialized_queries_with_literal_title_candidates": sum(row["candidate_doi_count_any_anchor"] > 0 for row in topic_rows),
        "specialized_queries_without_literal_title_candidates": [row["query_id"] for row in topic_rows if row["candidate_doi_count_any_anchor"] == 0],
        "specialized_queries_with_all_required_title_concepts": sum(row["candidate_doi_count_all_concepts"] > 0 for row in topic_rows),
        "specialized_queries_without_all_required_title_concepts": [row["query_id"] for row in topic_rows if row["candidate_doi_count_all_concepts"] == 0],
        "theme_phrase_doi_counts": {name: len(phrase_sets[name]) for name in theme_names},
        "pairwise_theme_overlaps": diversity_rows,
        "method_limit": "exact contiguous title phrase matches only; candidate evidence, not semantic relevance and not qrels; no retrieval rankings computed",
        "output_dir": str(output_dir),
    }
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Khảo sát title trực tiếp, không dùng retrieval ranking.")
    parser.add_argument("--corpus", type=Path, default=Path("/data/processed/corpus_title_current_14_v1/corpus_manifest.csv"))
    parser.add_argument("--queries", type=Path, default=Path("queries/queries_draft_current_14.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("/data/processed/query_topic_survey_current_14_v1"))
    args = parser.parse_args()
    print(json.dumps(survey(args.corpus, args.queries, args.output_dir), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
