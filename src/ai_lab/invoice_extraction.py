import json

import httpx
from pydantic import ValidationError

from ai_lab.invoice_model import ExtractedInvoice
from ai_lab.prompt_manager import build_invoice_prompt

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:3b"
MAX_ATTEMPTS = 3


def extract_invoice(invoice_text: str) -> ExtractedInvoice:
    messages = [
        {
            "role": "system",
            "content": build_invoice_prompt(invoice_text),
        },
        {
            "role": "user",
            "content": "Extract the invoice information using the supplied schema.",
        },
    ]

    for attempt in range(1, MAX_ATTEMPTS + 1):
        payload = {
            "model": MODEL,
            "messages": messages,
            "format": ExtractedInvoice.model_json_schema(),
            "stream": False,
            "options": {"temperature": 0},
        }

        response = httpx.post(
            OLLAMA_URL,
            json=payload,
            timeout=120,
        )
        response.raise_for_status()

        raw_output = response.json()["message"]["content"]

        try:
            return ExtractedInvoice.model_validate_json(raw_output)

        except ValidationError as error:
            print(f"Validation failed on attempt {attempt}.")

            if attempt == MAX_ATTEMPTS:
                raise

            messages.append(
                {
                    "role": "assistant",
                    "content": raw_output,
                }
            )
            messages.append(
                {
                    "role": "user",
                    "content": (
                        "Your previous response failed validation. "
                        "Correct the JSON according to the schema. "
                        f"Validation errors: {error}"
                    ),
                }
            )

    raise RuntimeError("Invoice extraction failed.")


def main() -> None:
    invoice_text = """
    Invoice Number: INV-2026-105
    Vendor: ABC Technologies
    Date: 2026-12-09
    Currency: INR
    Total Amount: 12500
    """

    try:
        invoice = extract_invoice(invoice_text)

        print("\n--- VALIDATED INVOICE ---")
        print(json.dumps(invoice.model_dump(), indent=4))
        print("\nValidation: PASSED")

    except (httpx.HTTPError, ValidationError, ValueError, KeyError) as error:
        print(f"Invoice extraction failed: {error}")


if __name__ == "__main__":
    main()
