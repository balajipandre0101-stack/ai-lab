"""Reusable Ollama embedding function with batching and disk caching."""

import hashlib
import json
from pathlib import Path

import httpx

MODEL = "nomic-embed-text:latest"
OLLAMA_URL = "http://localhost:11434/api/embed"
CACHE_FILE = Path("evidence/day12/embedding_cache.json")
BATCH_SIZE = 10


def text_hash(text: str) -> str:
    """Create a stable SHA-256 hash for text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_cache() -> dict[str, list[float]]:
    """Load cached embeddings from disk."""
    if not CACHE_FILE.exists():
        return {}

    return json.loads(CACHE_FILE.read_text(encoding="utf-8"))


def save_cache(cache: dict[str, list[float]]) -> None:
    """Save embeddings to disk."""
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    CACHE_FILE.write_text(
        json.dumps(cache),
        encoding="utf-8",
    )


def embed(texts: list[str]) -> list[list[float]]:
    """Generate or retrieve cached embeddings."""
    cache = load_cache()
    results: list[list[float] | None] = [None] * len(texts)

    missing: list[tuple[int, str, str]] = []

    for index, text in enumerate(texts):
        key = text_hash(text)

        if key in cache:
            results[index] = cache[key]
        else:
            missing.append((index, text, key))

    with httpx.Client(timeout=120.0) as client:
        for start in range(0, len(missing), BATCH_SIZE):
            batch = missing[start : start + BATCH_SIZE]
            batch_texts = [item[1] for item in batch]

            response = client.post(
                OLLAMA_URL,
                json={"model": MODEL, "input": batch_texts},
            )
            response.raise_for_status()

            embeddings = response.json()["embeddings"]

            for item, vector in zip(batch, embeddings, strict=True):
                index, _, key = item
                cache[key] = vector
                results[index] = vector

    save_cache(cache)

    return [vector for vector in results if vector is not None]


if __name__ == "__main__":
    sample_texts = [
        "The customer requested a refund.",
        "The customer requested reimbursement.",
        "The network connection is unavailable.",
    ]

    vectors = embed(sample_texts)

    print("Total texts:", len(sample_texts))
    print("Total embeddings:", len(vectors))
    print("Embedding dimension:", len(vectors[0]))
    print("Cache file:", CACHE_FILE)

    # Run a second time to verify that cached embeddings are reused.
    second_run = embed(sample_texts)
    print("Second run embeddings:", len(second_run))
    print("Cache reused:", vectors == second_run)
