import asyncio

import httpx

from ai_lab.config import settings


class AIClient:
    def __init__(
        self,
        base_url: str | None = None,
        timeout: float | None = None,
        max_retries: int | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.base_url = base_url or settings.api_base_url
        self.timeout = timeout or settings.api_timeout
        self.max_retries = settings.max_retries if max_retries is None else max_retries
        self.transport = transport

    async def post_json(
        self,
        path: str,
        payload: dict[str, object],
    ) -> dict[str, object]:
        async with httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            transport=self.transport,
        ) as client:
            for attempt in range(self.max_retries + 1):
                try:
                    response = await client.post(path, json=payload)
                    response.raise_for_status()

                    result = response.json()

                    if not isinstance(result, dict):
                        raise ValueError("API response must be a JSON object")

                    return result

                except (httpx.TimeoutException, httpx.TransportError):
                    if attempt == self.max_retries:
                        raise

                except httpx.HTTPStatusError as error:
                    if error.response.status_code < 500:
                        raise

                    if attempt == self.max_retries:
                        raise

                await asyncio.sleep(0.1 * (2**attempt))

        raise RuntimeError("API request failed")
