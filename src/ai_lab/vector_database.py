"""Create and query a persistent ChromaDB policy collection."""

from pathlib import Path

import chromadb
import httpx

POLICY_DIR = Path("data/day12/policies")
DB_DIR = Path("data/day12/chroma_db")
COLLECTION_NAME = "it_support_policies"
EMBEDDING_URL = "http://localhost:11434/api/embed"
EMBEDDING_MODEL = "nomic-embed-text:latest"


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate embeddings using the local Ollama model."""
    response = httpx.post(
        EMBEDDING_URL,
        json={"model": EMBEDDING_MODEL, "input": texts},
        timeout=120.0,
    )
    response.raise_for_status()
    return response.json()["embeddings"]


def run_similarity_queries(collection) -> None:
    """Run three similarity queries with metadata filters."""
    queries = [
        {
            "question": "How can an employee reset a locked account?",
            "filter": {"section": "Account Lockout"},
        },
        {
            "question": "What should employees do about suspicious emails?",
            "filter": {"section": "Email Security"},
        },
        {
            "question": "How should employees request system access?",
            "filter": {"section": "Access Requests"},
        },
    ]

    for index, item in enumerate(queries, start=1):
        query_embedding = generate_embeddings([item["question"]])

        results = collection.query(
            query_embeddings=query_embedding,
            n_results=1,
            where=item["filter"],
        )

        print(f"\nQuery {index}: {item['question']}")
        print("Metadata filter:", item["filter"])
        print("Retrieved document:", results["ids"][0][0])
        print("Retrieved metadata:", results["metadatas"][0][0])
        print("Distance:", round(results["distances"][0][0], 4))


def main() -> None:
    """Load policy files, store them, and run similarity queries."""
    documents = []
    ids = []
    metadatas = []

    for file_path in sorted(POLICY_DIR.glob("*.md")):
        content = file_path.read_text(encoding="utf-8")
        section = content.splitlines()[0].replace("# ", "")

        documents.append(content)
        ids.append(file_path.stem)
        metadatas.append(
            {
                "source": file_path.name,
                "section": section,
            }
        )

    embeddings = generate_embeddings(documents)

    client = chromadb.PersistentClient(path=str(DB_DIR))
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"description": "IT support policy knowledge base"},
    )

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings,
    )

    print("Documents loaded:", len(documents))
    print("Collection name:", collection.name)
    print("Stored records:", collection.count())
    print("Embedding dimension:", len(embeddings[0]))
    print("Persistent database:", DB_DIR)

    run_similarity_queries(collection)


if __name__ == "__main__":
    main()
