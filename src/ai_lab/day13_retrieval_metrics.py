"""Day 13 Activity 4: Evaluate Hit Rate@K and MRR."""

from src.ai_lab.rag import retrieve

# Ten questions with known relevant chunk IDs.
TEST_CASES = [
    {
        "question": "What are the minimum password requirements?",
        "relevant_ids": ["password_policy_chunk_1"],
    },
    {
        "question": "How do employees request access to company systems?",
        "relevant_ids": ["access_request_chunk_1"],
    },
    {
        "question": "Where should employees store important business files?",
        "relevant_ids": ["data_backup_chunk_1"],
    },
    {
        "question": "What should an employee do if a company device is lost?",
        "relevant_ids": ["device_loss_chunk_1"],
    },
    {
        "question": "How should employees report suspected security incidents?",
        "relevant_ids": ["incident_reporting_chunk_1"],
    },
    {
        "question": "What should employees do when leaving their workstations?",
        "relevant_ids": ["laptop_usage_chunk_1"],
    },
    {
        "question": "How should employees protect business meeting links?",
        "relevant_ids": ["meeting_security_chunk_1"],
    },
    {
        "question": "What information should be provided when reporting network issues?",  # noqa: E501
        "relevant_ids": ["network_support_chunk_1"],
    },
    {
        "question": "How should employees report printer problems?",
        "relevant_ids": ["printer_support_chunk_1"],
    },
    {
        "question": "What details should an IT support request include?",
        "relevant_ids": ["service_desk_chunk_1"],
    },
]


def reciprocal_rank(results, relevant_ids):
    """Return reciprocal rank of the first relevant result."""
    for rank, result in enumerate(results, start=1):
        if result["chunk_id"] in relevant_ids:
            return 1 / rank
    return 0.0


def evaluate():
    """Compare Hit Rate and MRR at K=3 and K=5."""
    results_by_query = []

    print("=" * 65)
    print("DAY 13 - ACTIVITY 4: RETRIEVAL METRICS")
    print("=" * 65)

    for index, case in enumerate(TEST_CASES, start=1):
        question = case["question"]
        relevant_ids = case["relevant_ids"]

        # Retrieve top five once; use the same results for both K values.
        results = retrieve(question, k=5)

        results_by_query.append(
            {
                "question": question,
                "relevant_ids": relevant_ids,
                "results": results,
            }
        )

        print(f"\nQ{index}: {question}")
        print("Expected:", ", ".join(relevant_ids))

        for rank, result in enumerate(results, start=1):
            print(f"  Rank {rank}: {result['chunk_id']}")

    print("\n" + "=" * 65)
    print("METRICS SUMMARY")
    print("=" * 65)

    total = len(results_by_query)

    for k in (3, 5):
        hits = 0
        reciprocal_ranks = []

        for item in results_by_query:
            top_k = item["results"][:k]
            relevant_ids = item["relevant_ids"]

            hit = any(result["chunk_id"] in relevant_ids for result in top_k)

            if hit:
                hits += 1

            reciprocal_ranks.append(reciprocal_rank(top_k, relevant_ids))

        hit_rate = hits / total
        mrr = sum(reciprocal_ranks) / total

        print(f"\nK = {k}")
        print(f"Hit Rate@{k}: {hit_rate:.3f} ({hits}/{total})")
        print(f"MRR@{k}: {mrr:.3f}")

    print("\n" + "=" * 65)
    print("ACTIVITY 4 EVALUATION COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    evaluate()
