"""Day 13: BM25 + Vector Search + RRF + Cross-Encoder."""

import re
from pathlib import Path

import httpx
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder

POLICY_DIR = Path("data/day12/policies")
OUTPUT_DIR = Path("evidence/day13")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OLLAMA_URL = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text:latest"

RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

TOP_K = 10
RRF_CONSTANT = 60

TEST_CASES = [
    {
        "query": "How can I recover a locked account?",
        "relevant": "account_lockout.md",
    },
    {
        "query": "What should I do with a suspicious email?",
        "relevant": "email_security.md",
    },
    {
        "query": "What is required for VPN access?",
        "relevant": "vpn_access.md",
    },
    {
        "query": "How should I report a security incident?",
        "relevant": "incident_reporting.md",
    },
    {
        "query": "What is required before installing software?",
        "relevant": "software_installation.md",
    },
]


def tokenize(text):
    """Simple lowercase word tokenization."""
    return re.findall(r"\b\w+\b", text.lower())


def load_documents():
    """Load policy documents."""
    documents = []

    for file_path in sorted(POLICY_DIR.glob("*.md")):
        documents.append(
            {
                "id": file_path.stem,
                "source": file_path.name,
                "text": file_path.read_text(encoding="utf-8"),
            }
        )

    return documents


def generate_embeddings(texts):
    """Generate embeddings through Ollama."""
    response = httpx.post(
        f"{OLLAMA_URL}/api/embed",
        json={
            "model": EMBEDDING_MODEL,
            "input": texts,
        },
        timeout=120.0,
    )
    response.raise_for_status()
    return response.json()["embeddings"]


def cosine_similarity(a, b):
    """Calculate cosine similarity."""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = sum(x * x for x in a) ** 0.5
    norm_b = sum(y * y for y in b) ** 0.5

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot / (norm_a * norm_b)


def vector_search(query, documents, embeddings):
    """Rank documents using vector similarity."""
    query_embedding = generate_embeddings([query])[0]

    ranked = []

    for document, vector in zip(documents, embeddings):
        score = cosine_similarity(query_embedding, vector)
        ranked.append((document, score))

    return sorted(
        ranked,
        key=lambda item: item[1],
        reverse=True,
    )[:TOP_K]


def bm25_search(query, documents, bm25):
    """Rank documents using BM25."""
    scores = bm25.get_scores(tokenize(query))

    ranked = [(documents[index], float(score)) for index, score in enumerate(scores)]

    return sorted(
        ranked,
        key=lambda item: item[1],
        reverse=True,
    )[:TOP_K]


def reciprocal_rank_fusion(vector_results, bm25_results):
    """Combine rankings using Reciprocal Rank Fusion."""
    scores = {}

    document_lookup = {}

    for rank, (document, _) in enumerate(vector_results, start=1):
        doc_id = document["id"]
        document_lookup[doc_id] = document
        scores[doc_id] = scores.get(doc_id, 0) + (1 / (RRF_CONSTANT + rank))

    for rank, (document, _) in enumerate(bm25_results, start=1):
        doc_id = document["id"]
        document_lookup[doc_id] = document
        scores[doc_id] = scores.get(doc_id, 0) + (1 / (RRF_CONSTANT + rank))

    ranked = [(document_lookup[doc_id], score) for doc_id, score in scores.items()]

    return sorted(
        ranked,
        key=lambda item: item[1],
        reverse=True,
    )[:TOP_K]


def rerank(query, candidates, cross_encoder):
    """Rerank candidate documents using a cross-encoder."""
    pairs = [(query, document["text"]) for document, _ in candidates]

    scores = cross_encoder.predict(pairs)

    ranked = [
        (candidates[index][0], float(scores[index])) for index in range(len(candidates))
    ]

    return sorted(
        ranked,
        key=lambda item: item[1],
        reverse=True,
    )


def hit_rate_and_mrr(results, relevant_source, k=5):
    """Calculate Hit Rate@K and reciprocal rank."""
    for rank, (document, _) in enumerate(results[:k], start=1):
        if document["source"] == relevant_source:
            return 1, 1 / rank

    return 0, 0.0


def format_results(title, results):
    lines = [f"\n{title}"]

    for rank, (document, score) in enumerate(results[:5], start=1):
        lines.append(f"Rank {rank}: {document['source']} | Score: {score:.4f}")

    return lines


def main():
    print("DAY 13 HYBRID RETRIEVAL EVALUATION")
    print("=" * 60)

    documents = load_documents()

    if not documents:
        raise FileNotFoundError("No policy documents found.")

    print("Policy documents:", len(documents))

    print("\nGenerating document embeddings...")
    embeddings = generate_embeddings([document["text"] for document in documents])

    tokenized_corpus = [tokenize(document["text"]) for document in documents]

    bm25 = BM25Okapi(tokenized_corpus)

    print("BM25 index created.")

    print("\nLoading cross-encoder model...")
    cross_encoder = CrossEncoder(RERANKER_MODEL)

    print("Cross-encoder loaded.")

    report = []
    metrics = {
        "Vector": [],
        "BM25": [],
        "RRF": [],
        "RRF + Reranker": [],
    }

    for case in TEST_CASES:
        query = case["query"]
        relevant = case["relevant"]

        print(f"\nQuery: {query}")

        vector_results = vector_search(query, documents, embeddings)

        bm25_results = bm25_search(query, documents, bm25)

        rrf_results = reciprocal_rank_fusion(vector_results, bm25_results)

        reranked_results = rerank(query, rrf_results, cross_encoder)

        result_sets = {
            "Vector": vector_results,
            "BM25": bm25_results,
            "RRF": rrf_results,
            "RRF + Reranker": reranked_results,
        }

        report.append("\n" + "=" * 65)
        report.append(f"QUERY: {query}")
        report.append(f"EXPECTED SOURCE: {relevant}")
        report.append("=" * 65)

        for method, results in result_sets.items():
            report.extend(format_results(method, results))

            hit, reciprocal_rank = hit_rate_and_mrr(results, relevant, k=5)

            metrics[method].append((hit, reciprocal_rank))

            print(f"{method}: Hit@5={hit}, RR={reciprocal_rank:.3f}")

    report.append("\n" + "=" * 65)
    report.append("RETRIEVAL METRICS SUMMARY")
    report.append("=" * 65)

    for method, values in metrics.items():
        hit_rate = sum(item[0] for item in values) / len(values)
        mrr = sum(item[1] for item in values) / len(values)

        report.append(f"{method}: Hit Rate@5={hit_rate:.3f}, MRR={mrr:.3f}")

    output_file = OUTPUT_DIR / "02_hybrid_reranking_comparison.txt"

    output_file.write_text(
        "\n".join(report),
        encoding="utf-8",
    )

    print("\n" + "=" * 60)
    print("HYBRID RETRIEVAL COMPLETED")
    print("Report:", output_file)
    print("=" * 60)


if __name__ == "__main__":
    main()
