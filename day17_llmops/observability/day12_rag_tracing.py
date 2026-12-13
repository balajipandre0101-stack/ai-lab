"""Day 17 - OpenTelemetry tracing for the Day 12 RAG pipeline."""

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from opentelemetry.trace import Status, StatusCode  # noqa: E402

from day17_llmops.observability.tracing_setup import tracer  # noqa: E402
from src.ai_lab import rag  # noqa: E402


def traced_operation(span_name, function, *args, **kwargs):
    """Trace an individual RAG operation."""

    with tracer.start_as_current_span(span_name) as span:
        start = time.perf_counter()

        try:
            result = function(*args, **kwargs)
            elapsed_ms = (time.perf_counter() - start) * 1000

            span.set_attribute("operation.status", "success")
            span.set_attribute("operation.duration_ms", elapsed_ms)

            return result

        except Exception as exc:
            span.set_attribute("operation.status", "error")
            span.record_exception(exc)
            span.set_status(Status(StatusCode.ERROR, str(exc)))
            raise


def traced_rag_answer(query):
    """Trace one complete Day 12 RAG question."""

    with tracer.start_as_current_span("day12.rag.request") as request_span:
        request_span.set_attribute("rag.query", query)

        try:
            chunks = traced_operation(
                "day12.rag.retrieve",
                rag.retrieve,
                query,
                k=1,
            )

            request_span.set_attribute("rag.retrieved_chunks", len(chunks))

            if not chunks or chunks[0]["distance"] > rag.RELEVANCE_THRESHOLD:
                request_span.set_attribute("rag.status", "no_relevant_context")
                return "I don't know based on the available policies."

            # Trace the Ollama answer-generation call separately.
            # Reuse the retrieved context without retrieving twice.
            context = (
                f"Source chunk ID: {chunks[0]['chunk_id']}\n"
                f"Policy: {chunks[0]['document']}"
            )

            prompt = f"""
You are an IT policy question-answering assistant.

Answer using only the policy context below.

Rules:
1. Read every sentence in the policy context.
2. Find ALL sentences relevant to the user's question.
3. Include every relevant instruction in your answer.
4. Do not omit any warning, restriction, or required action.
5. Preserve the original meaning.
6. Do not invent information.
7. If the policy does not contain the answer, respond exactly:
   I don't know based on the available policies.

Policy context:
{context}

User question:
{query}

Answer with all relevant policy instructions:
"""

            with tracer.start_as_current_span("day12.rag.llm_generation") as llm_span:
                llm_span.set_attribute("llm.model", rag.LLM_MODEL)

                start = time.perf_counter()

                import httpx

                response = httpx.post(
                    f"{rag.OLLAMA_URL}/api/chat",
                    json={
                        "model": rag.LLM_MODEL,
                        "messages": [{"role": "user", "content": prompt}],
                        "stream": False,
                        "options": {"temperature": 0},
                    },
                    timeout=180.0,
                )

                response.raise_for_status()
                generated_answer = response.json()["message"]["content"]

                llm_span.set_attribute(
                    "operation.duration_ms",
                    (time.perf_counter() - start) * 1000,
                )
                llm_span.set_attribute("operation.status", "success")

            request_span.set_attribute("rag.status", "success")

            return (
                f"{generated_answer}\n\n"
                f"Relevant policy text (verbatim):\n"
                f"{chunks[0]['document']}\n\n"
                f"Source: {chunks[0]['chunk_id']}"
            )

        except Exception as exc:
            request_span.set_attribute("rag.status", "error")
            request_span.record_exception(exc)
            request_span.set_status(Status(StatusCode.ERROR, str(exc)))
            raise


def main():
    print("DAY 17 - DAY 12 RAG TRACING")
    print("=" * 60)

    # Test five policy questions.
    queries = [
        "What should I do if my account is locked?",
        "How should I report a suspicious email?",
        "How can I access the company VPN?",
        "What should I do after a security incident?",
        "How do I request software installation?",
    ]

    for query in queries:
        print("\nQuestion:", query)

        result = traced_rag_answer(query)

        print("Answer:", result[:500])
        print("-" * 60)


if __name__ == "__main__":
    main()
    print("\nDay 12 RAG tracing completed.")
