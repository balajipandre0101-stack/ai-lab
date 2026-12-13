"""Day 17 - OpenTelemetry tracing for Day 13 hybrid retrieval."""

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from opentelemetry.trace import Status, StatusCode  # noqa: E402

from day17_llmops.observability.tracing_setup import tracer  # noqa: E402
from src.ai_lab import day13_hybrid_reranking as rag  # noqa: E402


def traced_stage(span_name, function, *args):
    """Run one retrieval stage and record its execution time."""

    with tracer.start_as_current_span(span_name) as span:
        start = time.perf_counter()

        try:
            result = function(*args)
            elapsed = time.perf_counter() - start

            span.set_attribute("stage.status", "success")
            span.set_attribute("stage.duration_ms", elapsed * 1000)

            return result

        except Exception as exc:
            span.set_attribute("stage.status", "error")
            span.record_exception(exc)
            span.set_status(Status(StatusCode.ERROR, str(exc)))
            raise


def trace_rag_query(query, documents, embeddings, bm25, cross_encoder):
    """Trace one complete hybrid retrieval request."""

    with tracer.start_as_current_span("rag.request") as request_span:
        request_span.set_attribute("rag.query", query)
        request_span.set_attribute("rag.pipeline", "vector_bm25_rrf_reranker")

        try:
            vector_results = traced_stage(
                "rag.vector_search",
                rag.vector_search,
                query,
                documents,
                embeddings,
            )

            bm25_results = traced_stage(
                "rag.bm25_search",
                rag.bm25_search,
                query,
                documents,
                bm25,
            )

            rrf_results = traced_stage(
                "rag.rrf_fusion",
                rag.reciprocal_rank_fusion,
                vector_results,
                bm25_results,
            )

            reranked_results = traced_stage(
                "rag.cross_encoder_rerank",
                rag.rerank,
                query,
                rrf_results,
                cross_encoder,
            )

            request_span.set_attribute("rag.document_count", len(documents))
            request_span.set_attribute("rag.vector_candidates", len(vector_results))
            request_span.set_attribute("rag.bm25_candidates", len(bm25_results))
            request_span.set_attribute("rag.final_candidates", len(reranked_results))
            request_span.set_attribute("rag.status", "success")

            return reranked_results

        except Exception as exc:
            request_span.set_attribute("rag.status", "error")
            request_span.record_exception(exc)
            request_span.set_status(Status(StatusCode.ERROR, str(exc)))
            raise


def main():
    print("DAY 17 - RAG TRACING")
    print("=" * 60)

    documents = rag.load_documents()

    print("Policy documents:", len(documents))

    with tracer.start_as_current_span("rag.initialization"):
        embeddings = rag.generate_embeddings(
            [document["text"] for document in documents]
        )

        tokenized_corpus = [rag.tokenize(document["text"]) for document in documents]

        from rank_bm25 import BM25Okapi

        bm25 = BM25Okapi(tokenized_corpus)

        from sentence_transformers import CrossEncoder

        cross_encoder = CrossEncoder(rag.RERANKER_MODEL)

    for case in rag.TEST_CASES:
        query = case["query"]

        print(f"\nQuery: {query}")

        results = trace_rag_query(
            query,
            documents,
            embeddings,
            bm25,
            cross_encoder,
        )

        print("Top result:", results[0][0]["source"])


if __name__ == "__main__":
    main()
