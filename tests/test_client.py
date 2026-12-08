import asyncio

import httpx
import pytest

from ai_lab.client import AIClient


def test_successful_api_request():
    def handler(request):
        return httpx.Response(200, json={"answer": "Hello"})

    client = AIClient(
        base_url="https://mock-api.test",
        transport=httpx.MockTransport(handler),
    )

    result = asyncio.run(client.post_json("/chat", {"question": "Hi"}))

    assert result == {"answer": "Hello"}


def test_server_error_retries_and_succeeds():
    attempts = 0

    def handler(request):
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            return httpx.Response(500)

        return httpx.Response(200, json={"status": "success"})

    client = AIClient(
        base_url="https://mock-api.test",
        max_retries=2,
        transport=httpx.MockTransport(handler),
    )

    result = asyncio.run(client.post_json("/chat", {}))

    assert result == {"status": "success"}
    assert attempts == 2


def test_client_error_does_not_retry():
    attempts = 0

    def handler(request):
        nonlocal attempts
        attempts += 1
        return httpx.Response(400)

    client = AIClient(
        base_url="https://mock-api.test",
        max_retries=3,
        transport=httpx.MockTransport(handler),
    )

    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(client.post_json("/chat", {}))

    assert attempts == 1


def test_retries_exhausted_after_server_errors():
    attempts = 0

    def handler(request):
        nonlocal attempts
        attempts += 1
        return httpx.Response(503)

    client = AIClient(
        base_url="https://mock-api.test",
        max_retries=2,
        transport=httpx.MockTransport(handler),
    )

    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(client.post_json("/chat", {}))

    assert attempts == 3


def test_timeout_retries_and_succeeds():
    attempts = 0

    def handler(request):
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            raise httpx.ReadTimeout("Request timed out")

        return httpx.Response(200, json={"status": "recovered"})

    client = AIClient(
        base_url="https://mock-api.test",
        max_retries=1,
        transport=httpx.MockTransport(handler),
    )

    result = asyncio.run(client.post_json("/chat", {}))

    assert result == {"status": "recovered"}
    assert attempts == 2


def test_transport_error_retries_and_succeeds():
    attempts = 0

    def handler(request):
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            raise httpx.ConnectError("Connection failed")

        return httpx.Response(200, json={"status": "connected"})

    client = AIClient(
        base_url="https://mock-api.test",
        max_retries=1,
        transport=httpx.MockTransport(handler),
    )

    result = asyncio.run(client.post_json("/chat", {}))

    assert result == {"status": "connected"}
    assert attempts == 2


def test_non_object_json_response_is_rejected():
    def handler(request):
        return httpx.Response(200, json=["unexpected", "list"])

    client = AIClient(
        base_url="https://mock-api.test",
        transport=httpx.MockTransport(handler),
    )

    with pytest.raises(ValueError, match="JSON object"):
        asyncio.run(client.post_json("/chat", {}))


def test_zero_retries_allows_only_one_attempt():
    attempts = 0

    def handler(request):
        nonlocal attempts
        attempts += 1
        return httpx.Response(500)

    client = AIClient(
        base_url="https://mock-api.test",
        max_retries=0,
        transport=httpx.MockTransport(handler),
    )

    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(client.post_json("/chat", {}))

    assert attempts == 1
