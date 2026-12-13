import time

import httpx

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:3b"


def main() -> None:
    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a helpful IT support assistant. Keep answers concise."
                ),
            },
            {
                "role": "user",
                "content": "Explain what an LLM is in three simple sentences.",
            },
        ],
        "stream": False,
        "options": {"temperature": 0},
    }

    try:
        start_time = time.perf_counter()

        response = httpx.post(
            OLLAMA_URL,
            json=payload,
            timeout=120,
        )
        response.raise_for_status()

        result = response.json()
        latency = time.perf_counter() - start_time

        print("\n--- LLM API RESPONSE ---")
        print(result["message"]["content"])

        input_tokens = result.get("prompt_eval_count", 0)
        output_tokens = result.get("eval_count", 0)

        print("\n--- API METRICS ---")
        print(f"Model: {MODEL}")
        print(f"Input tokens: {input_tokens}")
        print(f"Output tokens: {output_tokens}")
        print(f"Total tokens: {input_tokens + output_tokens}")
        print(f"Latency: {latency:.3f} seconds")
        print("API cost: $0 (local inference; hardware costs excluded)")

    except httpx.ConnectError:
        print("Error: Could not connect to Ollama. Check whether Ollama is running.")

    except httpx.HTTPStatusError as error:
        print(f"HTTP error: {error.response.status_code}")
        print(error.response.text)

    except httpx.TimeoutException:
        print("Error: The Ollama request timed out.")

    except (KeyError, ValueError) as error:
        print(f"Error: Unexpected response format: {error}")


if __name__ == "__main__":
    main()
