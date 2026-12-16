"""Day 18 tests for the FastAPI RAG service."""

import pytest
from fastapi.testclient import TestClient

from day18_deployment_reliability.app import main


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", "test-secret")
    main.request_history.clear()
    main.circuit_breaker.record_success()

    with TestClient(main.app) as test_client:
        yield test_client

    main.request_history.clear()
    main.circuit_breaker.record_success()


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_missing_api_key_returns_401(client):
    response = client.post(
        "/ask",
        json={"question": "What is the password policy?"},
    )

    assert response.status_code == 401


def test_invalid_api_key_returns_401(client):
    response = client.post(
        "/ask",
        headers={"X-API-Key": "wrong-secret"},
        json={"question": "What is the password policy?"},
    )

    assert response.status_code == 401


def test_valid_request_returns_answer(client, monkeypatch):
    monkeypatch.setattr(
        main,
        "rag_answer",
        lambda question: "Passwords must contain at least 12 characters.",
    )

    response = client.post(
        "/ask",
        headers={"X-API-Key": "test-secret"},
        json={"question": "What is the password policy?"},
    )

    assert response.status_code == 200
    assert "12 characters" in response.json()["answer"]


def test_rate_limit_returns_429(client, monkeypatch):
    monkeypatch.setattr(
        main,
        "rag_answer",
        lambda question: "Test answer",
    )

    responses = [
        client.post(
            "/ask",
            headers={"X-API-Key": "test-secret"},
            json={"question": "What is the password policy?"},
        )
        for _ in range(6)
    ]

    assert [response.status_code for response in responses] == [
        200,
        200,
        200,
        200,
        200,
        429,
    ]


def test_invalid_question_returns_422(client):
    response = client.post(
        "/ask",
        headers={"X-API-Key": "test-secret"},
        json={"question": "Hi"},
    )

    assert response.status_code == 422


def test_classify_complaint_success(client, monkeypatch):
    """Verify successful complaint classification."""

    from day18_deployment_reliability.app import main

    monkeypatch.setattr(main, "API_KEY", "test-secret")

    response = client.post(
        "/classify-complaint",
        headers={"X-API-Key": "test-secret"},
        json={
            "description": (
                "My laptop battery is not charging and the device shuts down."
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["category_recommendation"]["category"] == "Hardware"
    assert data["category_recommendation"]["department"] == "IT Hardware Support"
    assert data["priority_recommendation"]["priority"] == "Medium"
    assert data["human_approval_required"] is True
    assert data["automatically_assigned"] is False
    assert data["review_state"] == "Awaiting review"


def test_classify_complaint_requires_api_key(client, monkeypatch):
    """Verify complaint classification requires authentication."""

    from day18_deployment_reliability.app import main

    monkeypatch.setattr(main, "API_KEY", "test-secret")

    response = client.post(
        "/classify-complaint",
        json={"description": "My laptop battery is not charging properly."},
    )

    assert response.status_code == 401


def test_classify_complaint_rejects_short_description(client, monkeypatch):
    """Verify complaint descriptions are validated."""

    from day18_deployment_reliability.app import main

    monkeypatch.setattr(main, "API_KEY", "test-secret")

    response = client.post(
        "/classify-complaint",
        headers={"X-API-Key": "test-secret"},
        json={"description": "Help"},
    )

    assert response.status_code == 422
