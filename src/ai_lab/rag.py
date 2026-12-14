"""Build a simple Retrieval-Augmented Generation (RAG) pipeline."""

import os
import random
import time
from pathlib import Path

import chromadb
import httpx

POLICY_DIR = Path("data/day12/policies")
DB_DIR = Path("data/day12/rag_db")

COLLECTION_NAME = "day12_policy_rag"


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")

EMBEDDING_MODEL = "nomic-embed-text:latest"
LLM_MODEL = "llama3.2:3b"
FALLBACK_LLM_MODEL = os.getenv(
    "FALLBACK_LLM_MODEL",
    "llama3.2:1b",
)


def post_with_retry(
    url: str,
    *,
    json: dict,
    timeout: float,
    max_attempts: int = 3,
) -> httpx.Response:
    """Retry temporary Ollama failures with exponential backoff and jitter."""
    for attempt in range(max_attempts):
        try:
            response = httpx.post(
                url,
                json=json,
                timeout=timeout,
            )

            if response.status_code == 429 or response.status_code >= 500:
                response.raise_for_status()

            response.raise_for_status()
            return response

        except (
            httpx.TimeoutException,
            httpx.TransportError,
            httpx.HTTPStatusError,
        ) as exc:
            retryable = isinstance(
                exc, (httpx.TimeoutException, httpx.TransportError)
            ) or (
                isinstance(exc, httpx.HTTPStatusError)
                and (exc.response.status_code == 429 or exc.response.status_code >= 500)
            )

            if not retryable or attempt == max_attempts - 1:
                raise

            delay = (2**attempt) + random.uniform(0, 1)
            time.sleep(delay)

    raise RuntimeError("Request failed after all retry attempts.")


TOP_K = 3
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
RELEVANCE_THRESHOLD = 0.80


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate text embeddings using Ollama."""
    response = post_with_retry(
        f"{OLLAMA_URL}/api/embed",
        json={
            "model": EMBEDDING_MODEL,
            "input": texts,
        },
        timeout=120.0,
    )
    response.raise_for_status()
    return response.json()["embeddings"]


def split_into_chunks(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[str]:
    """Split policy text into overlapping word-based chunks."""
    words = text.split()
    chunks = []

    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)

        if end >= len(words):
            break

        start = end - overlap

    return chunks


def ingest() -> None:
    """Load, chunk, and store policy documents in ChromaDB."""
    client = chromadb.PersistentClient(path=str(DB_DIR))

    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"description": "Day 12 policy RAG knowledge base"},
    )

    documents = []
    ids = []
    metadatas = []

    for file_path in sorted(POLICY_DIR.glob("*.md")):
        content = file_path.read_text(encoding="utf-8")
        section = content.splitlines()[0].replace("# ", "")
        chunks = split_into_chunks(content)

        for index, chunk in enumerate(chunks):
            documents.append(chunk)
            ids.append(f"{file_path.stem}_chunk_{index + 1}")

            metadatas.append(
                {
                    "source": file_path.name,
                    "section": section,
                    "chunk_number": index + 1,
                }
            )

    embeddings = generate_embeddings(documents)

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings,
    )

    print("Documents processed:", len(list(POLICY_DIR.glob("*.md"))))
    print("Chunks created:", len(documents))
    print("Collection:", collection.name)
    print("Total stored records:", collection.count())

    print("Documents processed:", len(list(POLICY_DIR.glob("*.md"))))
    print("Chunks created:", len(documents))
    print("Collection:", collection.name)
    print("Total stored records:", collection.count())


def retrieve(query: str, k: int = TOP_K) -> list[dict]:
    """Retrieve relevant policy chunks with similarity distances."""
    client = chromadb.PersistentClient(path=str(DB_DIR))

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"description": "Day 12 policy RAG knowledge base"},
    )

    if collection.count() == 0:
        print("RAG database is empty. Initializing from policy documents...")
        ingest()
        collection = client.get_collection(name=COLLECTION_NAME)

    query_embedding = generate_embeddings([query])

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )

    retrieved_chunks = []

    for index, chunk_id in enumerate(results["ids"][0]):
        retrieved_chunks.append(
            {
                "chunk_id": chunk_id,
                "document": results["documents"][0][index],
                "metadata": results["metadatas"][0][index],
                "distance": results["distances"][0][index],
            }
        )

    return retrieved_chunks


def answer(query: str) -> str:
    """Generate an answer using retrieved policy documents."""
    chunks = retrieve(query, k=1)

    if not chunks or chunks[0]["distance"] > RELEVANCE_THRESHOLD:
        return "I don't know based on the available policies."
    context_parts = []

    for chunk in chunks:
        context_parts.append(
            f"Source chunk ID: {chunk['chunk_id']}\nPolicy: {chunk['document']}"
        )

    context = "\n\n".join(context_parts)

    prompt = f"""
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
    try:
        response = post_with_retry(
            f"{OLLAMA_URL}/api/chat",
            json={
                "model": LLM_MODEL,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                "stream": False,
                "options": {"temperature": 0},
            },
            timeout=180.0,
        )

        generated_answer = response.json()["message"]["content"]

    except (
        httpx.TimeoutException,
        httpx.TransportError,
        httpx.HTTPStatusError,
    ) as exc:
        print(
            f"Primary model {LLM_MODEL} failed: {exc}. "
            f"Trying fallback model {FALLBACK_LLM_MODEL}."
        )

        response = post_with_retry(
            f"{OLLAMA_URL}/api/chat",
            json={
                "model": FALLBACK_LLM_MODEL,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                "stream": False,
                "options": {"temperature": 0},
            },
            timeout=180.0,
        )

        generated_answer = response.json()["message"]["content"]

    return (
        f"{generated_answer}\n\n"
        f"Relevant policy text (verbatim):\n"
        f"{chunks[0]['document']}\n\n"
        f"Source: {chunks[0]['chunk_id']}"
    )
