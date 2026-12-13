"""Day 13 Mini-Project 1: RAG v1 vs RAG v2 answer-quality evaluation."""

import json
import re
import time
from pathlib import Path

import httpx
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
from src.ai_lab.rag import LLM_MODEL, OLLAMA_URL
from src.ai_lab.rag import answer as rag_v1_answer

DATASET = Path("data/day13/rag_v2_test_cases.json")
OUTPUT = Path("evidence/day13/07_answer_quality_evaluation.txt")

PROMPT_TEMPLATE = """
You are an IT policy question-answering assistant.

Answer using only the policy context below.

Rules:
1. Read every sentence in the policy context.
2. Find ALL sentences relevant to the user's question.
3. Include every relevant instruction in your answer.
4. Do not omit any warning, restriction, or required action.
5. Preserve the original meaning. Prefer reproducing policy instructions accurately.
6. Do not invent information.
7. If the policy does not contain the answer, respond exactly:
   I don't know based on the available policies.

Policy context:
{context}

User question:
{query}

Answer with all relevant policy instructions:
"""


def generate_v2_answer(query, context):
    """Generate an answer using the v2 retrieved policy context."""

    prompt = PROMPT_TEMPLATE.format(
        context=context,
        query=query,
    )

    response = httpx.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": LLM_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": 0},
        },
        timeout=180.0,
    )

    response.raise_for_status()
    return response.json()["message"]["content"].strip()


def normalize(text):
    """Normalize text for simple reference-answer matching."""
    return re.sub(
        r"[^a-z0-9\s]",
        " ",
        text.lower(),
    ).split()


def calculate_reference_coverage(reference, generated):
    """
    Calculate the percentage of reference-answer words
    appearing in the generated answer.

    This is a simple lexical coverage proxy, not a
    semantic correctness score.
    """
    reference_words = normalize(reference)
    generated_words = set(normalize(generated))

    if not reference_words:
        return 0.0

    matched = sum(1 for word in reference_words if word in generated_words)

    return matched / len(reference_words)


def main():
    test_cases = json.loads(DATASET.read_text(encoding="utf-8"))

    print("Loading documents for RAG v2...")
    documents = load_documents()

    print("Generating document embeddings...")
    embeddings = generate_embeddings([document["text"] for document in documents])

    print("Preparing BM25...")
    tokenized_documents = [tokenize(document["text"]) for document in documents]
    bm25 = BM25Okapi(tokenized_documents)

    print("Loading cross-encoder...")
    cross_encoder = CrossEncoder(RERANKER_MODEL)

    results = []
    v1_scores = []
    v2_scores = []

    for case in test_cases:
        query = case["question"]
        reference = case["reference_answer"]

        print(f"\nEvaluating {case['id']}: {query}")

        # RAG v1 answer
        start = time.perf_counter()
        v1_output = rag_v1_answer(query)
        v1_latency = time.perf_counter() - start

        # Remove appended policy text and source metadata.
        v1_generated = v1_output.split("\n\nRelevant policy text (verbatim):")[
            0
        ].strip()

        # RAG v2 retrieval
        start = time.perf_counter()

        vector_results = vector_search(query, documents, embeddings)
        bm25_results = bm25_search(query, documents, bm25)
        fused_results = reciprocal_rank_fusion(vector_results, bm25_results)
        reranked_results = rerank(query, fused_results, cross_encoder)

        retrieval_latency = time.perf_counter() - start

        if reranked_results:
            best_document = reranked_results[0][0]
            v2_context = best_document["text"]
            v2_source = best_document["source"]

            start = time.perf_counter()
            v2_generated = generate_v2_answer(query, v2_context)
            v2_generation_latency = time.perf_counter() - start
        else:
            v2_generated = "I don't know based on the available policies."
            v2_source = "No document retrieved"
            v2_generation_latency = 0.0

        v2_total_latency = retrieval_latency + v2_generation_latency

        # Reference-answer coverage
        v1_score = calculate_reference_coverage(reference, v1_generated)
        v2_score = calculate_reference_coverage(reference, v2_generated)

        v1_scores.append(v1_score)
        v2_scores.append(v2_score)

        results.append(
            {
                "id": case["id"],
                "question": query,
                "reference": reference,
                "v1_answer": v1_generated,
                "v2_answer": v2_generated,
                "v1_coverage": v1_score,
                "v2_coverage": v2_score,
                "v1_latency": v1_latency,
                "v2_retrieval_latency": retrieval_latency,
                "v2_generation_latency": v2_generation_latency,
                "v2_total_latency": v2_total_latency,
                "v2_source": v2_source,
            }
        )

        print(f"V1 coverage: {v1_score:.3f} | V2 coverage: {v2_score:.3f}")

    total = len(results)

    report = [
        "DAY 13 MINI-PROJECT 1",
        "RAG V1 VS RAG V2 ANSWER QUALITY EVALUATION",
        "=" * 65,
        f"Total questions: {total}",
        f"LLM model: {LLM_MODEL}",
        "Generation temperature: 0",
        "",
        "EVALUATION METHOD",
        "-" * 65,
        "Reference-answer lexical coverage:",
        "Matched reference words / total reference words.",
        "This is a lexical proxy, not a semantic correctness score.",
        "Generated answers must also be manually reviewed.",
        "",
        "AVERAGE RESULTS",
        "-" * 65,
        f"V1 average reference coverage: {sum(v1_scores) / total:.3f}",
        f"V2 average reference coverage: {sum(v2_scores) / total:.3f}",
        f"V1 average answer latency: "
        f"{sum(r['v1_latency'] for r in results) / total:.3f}s",
        f"V2 average retrieval latency: "
        f"{sum(r['v2_retrieval_latency'] for r in results) / total:.3f}s",
        f"V2 average generation latency: "
        f"{sum(r['v2_generation_latency'] for r in results) / total:.3f}s",
        f"V2 average total latency: "
        f"{sum(r['v2_total_latency'] for r in results) / total:.3f}s",
        "",
        "INDIVIDUAL ANSWER RESULTS",
        "-" * 65,
    ]

    for item in results:
        report.extend(
            [
                "",
                f"{item['id']}: {item['question']}",
                f"Reference: {item['reference']}",
                f"V1 answer: {item['v1_answer']}",
                f"V1 coverage: {item['v1_coverage']:.3f}",
                f"V1 latency: {item['v1_latency']:.3f}s",
                f"V2 source: {item['v2_source']}",
                f"V2 answer: {item['v2_answer']}",
                f"V2 coverage: {item['v2_coverage']:.3f}",
                f"V2 retrieval latency: {item['v2_retrieval_latency']:.3f}s",
                f"V2 generation latency: {item['v2_generation_latency']:.3f}s",
                f"V2 total latency: {item['v2_total_latency']:.3f}s",
                "-" * 65,
            ]
        )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        "\n".join(report) + "\n",
        encoding="utf-8",
    )

    print("\n" + "\n".join(report))
    print("\nReport saved:", OUTPUT)


if __name__ == "__main__":
    main()
