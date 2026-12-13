import json

import httpx

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:3b"


def get_exchange_rate(currency: str) -> dict:
    """Return a sample exchange rate against INR."""

    rates = {
        "USD": 90.0,
        "EUR": 105.0,
        "GBP": 120.0,
    }

    currency = currency.upper()

    if currency not in rates:
        return {
            "currency": currency,
            "error": "Exchange rate not available.",
        }

    return {
        "currency": currency,
        "base_currency": "INR",
        "rate": rates[currency],
        "source": "Sample data for function-calling practice",
    }


def main() -> None:
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_exchange_rate",
                "description": "Get the exchange rate of a currency against INR.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "currency": {
                            "type": "string",
                            "description": "Three-letter currency code, such as USD.",
                        }
                    },
                    "required": ["currency"],
                },
            },
        }
    ]

    messages = [
        {
            "role": "user",
            "content": "What is the exchange rate of USD against INR?",
        }
    ]

    payload = {
        "model": MODEL,
        "messages": messages,
        "tools": tools,
        "stream": False,
        "options": {"temperature": 0},
    }

    try:
        response = httpx.post(
            OLLAMA_URL,
            json=payload,
            timeout=120,
        )
        response.raise_for_status()

        result = response.json()
        assistant_message = result["message"]

        print("\n--- LLM TOOL REQUEST ---")
        print(assistant_message)

        tool_calls = assistant_message.get("tool_calls", [])

        if not tool_calls:
            print("The model did not request a function call.")
            return

        messages.append(assistant_message)

        for tool_call in tool_calls:
            function_name = tool_call["function"]["name"]
            arguments = tool_call["function"]["arguments"]

            if function_name != "get_exchange_rate":
                raise ValueError(f"Unknown tool: {function_name}")

            tool_result = get_exchange_rate(**arguments)

            print("\n--- PYTHON FUNCTION RESULT ---")
            print(json.dumps(tool_result, indent=4))

            messages.append(
                {
                    "role": "tool",
                    "tool_name": function_name,
                    "content": json.dumps(tool_result),
                }
            )

        follow_up_payload = {
            "model": MODEL,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0},
        }

        follow_up_response = httpx.post(
            OLLAMA_URL,
            json=follow_up_payload,
            timeout=120,
        )
        follow_up_response.raise_for_status()

        final_result = follow_up_response.json()

        print("\n--- FINAL LLM RESPONSE ---")
        print(final_result["message"]["content"])

    except (httpx.HTTPError, KeyError, ValueError, TypeError) as error:
        print(f"Function-calling workflow failed: {error}")


if __name__ == "__main__":
    main()
