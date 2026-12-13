"""Day 17 - Activity 2: Local LLM model routing."""

import time

import httpx

OLLAMA_URL = "http://localhost:11434"

FAST_MODEL = "llama3.2:1b"
QUALITY_MODEL = "llama3.2:3b"


def select_model(query: str) -> str:
    """Choose a model based on question complexity."""

    text = query.lower()

    complex_indicators = [
        "explain in detail",
        "compare",
        "analyze",
        "all steps",
        "multiple",
        "why and how",
        "summarize",
        "recommend",
    ]

    if len(text.split()) > 15:
        return QUALITY_MODEL

    if any(indicator in text for indicator in complex_indicators):
        return QUALITY_MODEL

    return FAST_MODEL


def generate_response(query: str) -> tuple[str, str, float]:
    """Generate a response using the selected local model."""

    model = select_model(query)

    start = time.perf_counter()

    response = httpx.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": query,
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0,
                "num_predict": 100,
            },
        },
        timeout=180.0,
    )

    response.raise_for_status()

    answer = response.json()["message"]["content"]

    elapsed_ms = (time.perf_counter() - start) * 1000

    return answer, model, elapsed_ms


if __name__ == "__main__":
    test_queries = [
        "What is an account lockout?",
        "Explain in detail how to handle a security incident and compare the required reporting steps with suspicious email reporting.",  # noqa: E501
    ]

    print("DAY 17 - MODEL ROUTING TEST")
    print("=" * 60)

    for query in test_queries:
        print("\nQuestion:", query)

        answer, model, elapsed = generate_response(query)

        print("Selected model:", model)
        print(f"Response time: {elapsed:.2f} ms")
        print("Answer preview:", answer[:300])

    print("\nModel routing test completed.")
