"""Day 18: FastAPI service for the existing RAG assistant."""

import asyncio
import logging
import os
import secrets
from collections import defaultdict, deque
from time import monotonic

from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field

from ai_lab.rag import answer as rag_answer

from .circuit_breaker import CircuitBreaker, CircuitBreakerOpen
from .complaint_triage import create_complaint_recommendation

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
API_KEY = os.getenv("API_KEY", "")
RATE_LIMIT = 5
RATE_WINDOW_SECONDS = 60

request_history: dict[str, deque[float]] = defaultdict(deque)


def enforce_rate_limit(client_ip: str) -> None:
    """Limit each client to five requests per minute."""
    now = monotonic()
    timestamps = request_history[client_ip]

    while timestamps and now - timestamps[0] >= RATE_WINDOW_SECONDS:
        timestamps.popleft()

    if len(timestamps) >= RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Try again later.",
        )

    timestamps.append(now)


def verify_api_key(x_api_key: str | None) -> None:
    """Validate the API key supplied by the client."""
    if not API_KEY or not x_api_key:
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key",
        )

    if not secrets.compare_digest(x_api_key, API_KEY):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key",
        )


app = FastAPI(
    title="AI Lab - RAG Assistant API",
    description="FastAPI service for the AI Lab policy assistant.",
    version="1.0.0",
)
circuit_breaker = CircuitBreaker(
    failure_threshold=3,
    recovery_timeout=30,
)


class AskRequest(BaseModel):
    """Request model for asking a policy question."""

    question: str = Field(
        min_length=3,
        max_length=1000,
        description="Question about IT policies",
    )


class AskResponse(BaseModel):
    """Response model containing the generated answer."""

    answer: str


class ComplaintRequest(BaseModel):
    """Request model for complaint classification."""

    description: str = Field(
        min_length=5,
        max_length=2000,
        description="Description of the IT complaint",
    )


class ComplaintResponse(BaseModel):
    """Response model containing complaint recommendations."""

    simulation_label: str
    category_recommendation: dict
    priority_recommendation: dict
    review_state: str
    human_approval_required: bool
    automatically_assigned: bool


@app.get("/health")
async def health():
    """Check whether the API service is running."""
    return {
        "status": "healthy",
        "service": "AI Lab RAG API",
    }


@app.post("/ask", response_model=AskResponse)
async def ask(
    request: AskRequest,
    http_request: Request,
    x_api_key: str | None = Header(default=None),
):
    """Generate an answer using the existing RAG pipeline."""

    verify_api_key(x_api_key)

    client_ip = http_request.client.host if http_request.client else "unknown"

    enforce_rate_limit(client_ip)

    try:
        circuit_breaker.before_request()

    except CircuitBreakerOpen as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    try:
        result = await asyncio.to_thread(
            rag_answer,
            request.question,
        )

        circuit_breaker.record_success()

        return AskResponse(answer=result)

    except Exception as exc:
        circuit_breaker.record_failure()

        logger.exception("RAG request failed")

        raise HTTPException(
            status_code=503,
            detail="AI service temporarily unavailable. Please try again.",
        ) from exc


@app.post("/classify-complaint", response_model=ComplaintResponse)
async def classify_complaint(
    request: ComplaintRequest,
    http_request: Request,
    x_api_key: str | None = Header(default=None),
):
    """Generate complaint recommendations requiring human review."""

    verify_api_key(x_api_key)

    client_ip = http_request.client.host if http_request.client else "unknown"
    enforce_rate_limit(client_ip)

    try:
        result = await asyncio.to_thread(
            create_complaint_recommendation,
            request.description,
        )

        return ComplaintResponse(**result)

    except Exception as exc:
        logger.exception("Complaint classification failed")

        raise HTTPException(
            status_code=503,
            detail="Complaint classification temporarily unavailable.",
        ) from exc
