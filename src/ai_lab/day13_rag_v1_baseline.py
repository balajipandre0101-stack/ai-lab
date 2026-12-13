"""Day 13 Mini-Project: Evaluate the existing Day 12 RAG v1 baseline."""

import json
import time
from pathlib import Path

from src.ai_lab.rag import retrieve

DATASET = Path("data/day13/rag_v2_test_cases.json")
OUTPUT = Path("evidence/day13/05_rag_v1_baseline.txt")


def main():
    test_cases = json.loads(DATASET.read_text(encoding="utf-8"))

    results = []
    reciprocal_ranks = []
    hit_at_3 = 0
    hit_at_5 = 0
    precision_at_5 = []
    recall_at_5 = []
    total_latency = 0.0

    for case in test_cases:
        start = time.perf_counter()
        retrieved = retrieve(case["question"], k=5)
        latency = time.perf_counter() - start
        total_latency += latency

        relevant_source = case["relevant_source"]

        ranked_sources = [item["metadata"].get("source", "") for item in retrieved]

        # Handle source metadata represented as either a filename
        # or a path.
        ranked_sources = [Path(source).name for source in ranked_sources]

        relevant_ranks = [
            index + 1
            for index, source in enumerate(ranked_sources)
            if source == relevant_source
        ]

        reciprocal_rank = 1 / relevant_ranks[0] if relevant_ranks else 0

        hit_at_3 += int(relevant_source in ranked_sources[:3])
        hit_at_5 += int(relevant_source in ranked_sources[:5])
        reciprocal_ranks.append(reciprocal_rank)

        relevant_count = 1
        relevant_retrieved = int(relevant_source in ranked_sources[:5])

        precision_at_5.append(relevant_retrieved / 5)
        recall_at_5.append(relevant_retrieved / relevant_count)

        results.append(
            {
                "id": case["id"],
                "question": case["question"],
                "expected": relevant_source,
                "retrieved": ranked_sources,
                "rank": relevant_ranks[0] if relevant_ranks else None,
                "reciprocal_rank": reciprocal_rank,
                "latency_seconds": latency,
            }
        )

        print(
            f"{case['id']}: expected={relevant_source}, "
            f"rank={relevant_ranks[0] if relevant_ranks else 'MISS'}, "
            f"latency={latency:.3f}s"
        )

    total = len(test_cases)

    report = [
        "DAY 13 MINI-PROJECT 1 - RAG V1 BASELINE",
        "=" * 60,
        f"Total queries: {total}",
        f"Hit Rate@3: {hit_at_3 / total:.3f} ({hit_at_3}/{total})",
        f"Hit Rate@5: {hit_at_5 / total:.3f} ({hit_at_5}/{total})",
        f"MRR@5: {sum(reciprocal_ranks) / total:.3f}",
        f"Precision@5: {sum(precision_at_5) / total:.3f}",
        f"Recall@5: {sum(recall_at_5) / total:.3f}",
        f"Average retrieval latency: {total_latency / total:.3f}s",
        "",
        "INDIVIDUAL QUERY RESULTS",
        "-" * 60,
    ]

    for result in results:
        report.append(
            f"{result['id']} | Expected: {result['expected']} | "
            f"Rank: {result['rank']} | "
            f"Reciprocal Rank: {result['reciprocal_rank']:.3f} | "
            f"Latency: {result['latency_seconds']:.3f}s"
        )
        report.append(f"  Retrieved: {result['retrieved']}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("\n".join(report) + "\n", encoding="utf-8")

    print("\n" + "\n".join(report))
    print("\nBaseline report saved:", OUTPUT)


if __name__ == "__main__":
    main()
