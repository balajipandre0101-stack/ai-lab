"""Day 13: Compare fixed and recursive chunking strategies."""

from pathlib import Path

import httpx

POLICY_DIR = Path("data/day12/policies")
OUTPUT_DIR = Path("evidence/day13")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OLLAMA_URL = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text:latest"

TEST_QUERIES = [
    "How can I recover a locked account?",
    "What should I do with a suspicious email?",
    "What is required for VPN access?",
    "How should I report a security incident?",
    "What is required before installing software?",
]


def fixed_chunks(text, size=500):
    """Create fixed-size character chunks."""
    chunks = []
    start = 0

    while start < len(text):
        chunks.append(text[start : start + size])
        start += size

    return chunks


def recursive_chunks(text, size=800, overlap=100):
    """Create recursive character chunks using paragraph,
    line, sentence, and word boundaries where possible.
    """
    if len(text) <= size:
        return [text]

    chunks = []
    remaining = text

    while len(remaining) > size:
        split_position = -1

        for separator in ["\n\n", "\n", ". ", " "]:
            candidate = remaining.rfind(separator, 0, size + 1)
            if candidate > size // 2:
                split_position = candidate + len(separator)
                break

        if split_position == -1:
            split_position = size

        chunk = remaining[:split_position].strip()

        if chunk:
            chunks.append(chunk)

        next_start = max(1, split_position - overlap)
        remaining = remaining[next_start:]

    if remaining.strip():
        chunks.append(remaining.strip())

    return chunks


def embed(texts):
    """Generate embeddings using Ollama."""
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


def cosine_similarity(vector_a, vector_b):
    """Calculate cosine similarity."""
    dot = sum(a * b for a, b in zip(vector_a, vector_b))
    norm_a = sum(a * a for a in vector_a) ** 0.5
    norm_b = sum(b * b for b in vector_b) ** 0.5

    if not norm_a or not norm_b:
        return 0.0

    return dot / (norm_a * norm_b)


def load_chunks(chunker):
    """Read policy files and apply the selected chunker."""
    chunks = []

    for file_path in sorted(POLICY_DIR.glob("*.md")):
        text = file_path.read_text(encoding="utf-8")

        for index, chunk in enumerate(chunker(text), start=1):
            chunks.append(
                {
                    "id": f"{file_path.stem}_chunk_{index}",
                    "source": file_path.name,
                    "text": chunk,
                }
            )

    return chunks


def retrieve(query, chunks, chunk_embeddings, top_k=3):
    """Retrieve the top-k chunks using cosine similarity."""
    query_embedding = embed([query])[0]

    ranked = []

    for chunk, vector in zip(chunks, chunk_embeddings):
        score = cosine_similarity(query_embedding, vector)
        ranked.append((score, chunk))

    ranked.sort(key=lambda item: item[0], reverse=True)

    return ranked[:top_k]


def main():
    if not list(POLICY_DIR.glob("*.md")):
        raise FileNotFoundError(f"No policy documents found in {POLICY_DIR}")

    strategies = {
        "Fixed 500 characters": lambda text: fixed_chunks(text, 500),
        "Recursive 800 overlap 100": lambda text: recursive_chunks(text, 800, 100),
    }

    report = []

    for strategy_name, chunker in strategies.items():
        print(f"\nProcessing: {strategy_name}")

        chunks = load_chunks(chunker)
        embeddings = embed([item["text"] for item in chunks])

        print("Total chunks:", len(chunks))

        report.append("=" * 65)
        report.append(f"STRATEGY: {strategy_name}")
        report.append(f"Total chunks: {len(chunks)}")
        report.append("=" * 65)

        for query in TEST_QUERIES:
            results = retrieve(query, chunks, embeddings)

            report.append(f"\nQUERY: {query}")

            for rank, (score, chunk) in enumerate(results, start=1):
                report.append(
                    f"\nRank {rank} | "
                    f"Score: {score:.4f} | "
                    f"Source: {chunk['source']} | "
                    f"ID: {chunk['id']}"
                )
                report.append(chunk["text"])

                print(f"  Rank {rank}: {chunk['source']} (score={score:.4f})")

    output_file = OUTPUT_DIR / "01_chunking_comparison.txt"
    output_file.write_text("\n".join(report), encoding="utf-8")

    print("\nComparison completed.")
    print("Report saved:", output_file)


if __name__ == "__main__":
    main()
