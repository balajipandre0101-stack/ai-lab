"""Generate text embeddings and calculate cosine similarity using Ollama."""

import httpx
import numpy as np

MODEL = "nomic-embed-text:latest"
OLLAMA_URL = "http://localhost:11434/api/embed"

SENTENCES = [
    "The customer requested a refund for a failed payment.",
    "The customer wants reimbursement for the cancelled order.",
    "The payment was successfully processed.",
    "The bank rejected the transaction.",
    "The employee applied for annual leave.",
    "The staff member requested vacation days.",
    "The HR department manages employee attendance.",
    "The company provides health insurance to employees.",
    "Python is a popular programming language.",
    "Java is used for enterprise application development.",
    "Machine learning helps computers learn from data.",
    "Artificial intelligence enables machines to perform intelligent tasks.",
    "The weather is sunny and warm today.",
    "Heavy rainfall is expected tomorrow.",
    "The IT team resolved the network connectivity issue.",
    "The internet connection is unavailable in the office.",
    "The customer complained about a delayed delivery.",
    "The package arrived later than the expected date.",
    "The student is learning data science.",
    "Data analysis helps businesses make better decisions.",
]


def generate_embeddings(texts: list[str]) -> np.ndarray:
    """Generate embeddings for a list of sentences using Ollama."""
    response = httpx.post(
        OLLAMA_URL,
        json={"model": MODEL, "input": texts},
        timeout=120.0,
    )
    response.raise_for_status()

    embeddings = response.json()["embeddings"]
    return np.array(embeddings, dtype=np.float64)


def cosine_similarity_matrix(embeddings: np.ndarray) -> np.ndarray:
    """Calculate cosine similarity between all embedding vectors."""
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    normalized = embeddings / norms
    return normalized @ normalized.T


def main() -> None:
    """Generate embeddings and display similarity results."""
    embeddings = generate_embeddings(SENTENCES)
    similarity_matrix = cosine_similarity_matrix(embeddings)

    print("\n--- EMBEDDING SUMMARY ---")
    print(f"Total sentences: {len(SENTENCES)}")
    print(f"Total embeddings: {len(embeddings)}")
    print(f"Embedding dimensions: {embeddings.shape[1]}")

    print("\n--- COSINE SIMILARITY MATRIX ---")
    print(np.round(similarity_matrix, 3))

    print("\n--- NEAREST NEIGHBOURS ---")

    for index, sentence in enumerate(SENTENCES):
        similarities = similarity_matrix[index].copy()
        similarities[index] = -1

        nearest_index = int(np.argmax(similarities))

        print(f"\nSentence {index + 1}: {sentence}")
        print(f"Nearest neighbour: {SENTENCES[nearest_index]}")
        print(f"Cosine similarity: {similarities[nearest_index]:.4f}")


if __name__ == "__main__":
    main()
