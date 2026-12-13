"""Day 17 - Activity 2: Simple RAG response cache."""

import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE_FILE = ROOT / "day17_llmops" / "optimization" / "response_cache.json"

CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)


def normalize_query(query: str) -> str:
    """Normalize questions so minor formatting differences match."""
    return " ".join(query.lower().strip().split())


def load_cache() -> dict:
    """Load previously cached responses."""
    if not CACHE_FILE.exists():
        return {}

    with CACHE_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_cache(cache: dict) -> None:
    """Save cached responses."""
    with CACHE_FILE.open("w", encoding="utf-8") as file:
        json.dump(cache, file, indent=2)


def cached_answer(query: str, answer_function) -> tuple[str, str, float]:
    """Return a cached answer or generate and store a new answer."""

    cache = load_cache()
    key = normalize_query(query)

    start = time.perf_counter()

    if key in cache:
        answer = cache[key]
        status = "HIT"
    else:
        answer = answer_function(query)
        cache[key] = answer
        save_cache(cache)
        status = "MISS"

    elapsed_ms = (time.perf_counter() - start) * 1000

    return answer, status, elapsed_ms


if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(ROOT))

    from src.ai_lab.rag import answer

    test_query = "What should I do if my account is locked?"

    print("DAY 17 - RESPONSE CACHE TEST")
    print("=" * 50)

    for run_number in range(1, 4):
        result, cache_status, elapsed = cached_answer(
            test_query,
            answer,
        )

        print(f"\nRun: {run_number}")
        print("Cache:", cache_status)
        print(f"Execution time: {elapsed:.2f} ms")
        print("Answer preview:", result[:200])

    print("\nResponse cache test completed.")
