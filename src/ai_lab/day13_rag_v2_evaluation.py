"""Day 13 Mini-Project 1: RAG v2 evaluation."""

import json
import time
from pathlib import Path

from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder

from src.ai_lab.day13_hybrid_reranking import (
    RERANKER_MODEL,
    bm25_search,
    generate_embeddings,
    load_documents,
    reciprocal_rank_fusion,
    rerank,
    tokenize,
    vector_search,
)

DATASET = Path("data/day13/rag_v2_test_cases.json")
OUTPUT = Path("evidence/day13/06_rag_v2_evaluation.txt")


def main():
    test_cases = json.loads(DATASET.read_text(encoding="utf-8"))

    print("Loading policy documents...")
    documents = load_documents()

    print("Generating document embeddings...")
    embeddings = generate_embeddings([document["text"] for document in documents])

    print("Preparing BM25...")
    tokenized_documents = [tokenize(document["text"]) for document in documents]
    bm25 = BM25Okapi(tokenized_documents)

    print("Loading cross-encoder...")
    cross_encoder = CrossEncoder(RERANKER_MODEL)

    results = []
    hit_at_3 = 0
    hit_at_5 = 0
    reciprocal_ranks = []
    total_latency = 0.0

    for case in test_cases:
        start = time.perf_counter()

        vector_results = vector_search(case["question"], documents, embeddings)

        bm25_results = bm25_search(case["question"], documents, bm25)

        fused_results = reciprocal_rank_fusion(vector_results, bm25_results)

        reranked_results = rerank(case["question"], fused_results, cross_encoder)

        latency = time.perf_counter() - start
        total_latency += latency

        ranked_sources = [document["source"] for document, score in reranked_results]

        relevant = case["relevant_source"]

        relevant_ranks = [
            index + 1
            for index, source in enumerate(ranked_sources)
            if source == relevant
        ]

        rank = relevant_ranks[0] if relevant_ranks else None
        reciprocal_rank = 1 / rank if rank else 0.0

        hit_at_3 += int(relevant in ranked_sources[:3])
        hit_at_5 += int(relevant in ranked_sources[:5])
        reciprocal_ranks.append(reciprocal_rank)

        results.append(
            {
                "id": case["id"],
                "expected": relevant,
                "rank": rank,
                "reciprocal_rank": reciprocal_rank,
                "retrieved": ranked_sources,
                "latency": latency,
            }
        )

        print(f"{case['id']}: rank={rank if rank else 'MISS'}, latency={latency:.3f}s")

    total = len(test_cases)

    report = [
        "DAY 13 MINI-PROJECT 1 - RAG V2 EVALUATION",
        "=" * 60,
        "Improvements: Vector + BM25 + RRF + Cross-Encoder",
        f"Total queries: {total}",
        f"Hit Rate@3: {hit_at_3 / total:.3f} ({hit_at_3}/{total})",
        f"Hit Rate@5: {hit_at_5 / total:.3f} ({hit_at_5}/{total})",
        f"MRR@5: {sum(reciprocal_ranks) / total:.3f}",
        f"Precision@5: {hit_at_5 / (total * 5):.3f}",
        f"Recall@5: {hit_at_5 / total:.3f}",
        f"Average retrieval latency: {total_latency / total:.3f}s",
        "",
        "INDIVIDUAL QUERY RESULTS",
        "-" * 60,
    ]

    for item in results:
        report.append(
            f"{item['id']} | Expected: {item['expected']} | "
            f"Rank: {item['rank']} | "
            f"RR: {item['reciprocal_rank']:.3f} | "
            f"Latency: {item['latency']:.3f}s"
        )
        report.append(f"  Retrieved: {item['retrieved']}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("\n".join(report) + "\n", encoding="utf-8")

    print("\n" + "\n".join(report))
    print("\nRAG v2 report saved:", OUTPUT)


if __name__ == "__main__":
    main()
