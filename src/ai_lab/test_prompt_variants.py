from pathlib import Path
from time import perf_counter

import httpx
from pydantic import ValidationError

from ai_lab.invoice_extraction import extract_invoice

TEST_INVOICES = [
    {
        "number": "TEST-501",
        "vendor": "Alpha Technologies",
        "date": "2026-12-01",
        "currency": "INR",
        "amount": 2500,
    },
    {
        "number": "TEST-502",
        "vendor": "Global Systems",
        "date": "2026-12-02",
        "currency": "USD",
        "amount": 350,
    },
    {
        "number": "TEST-503",
        "vendor": "Euro Solutions",
        "date": "2026-12-03",
        "currency": "EUR",
        "amount": 450,
    },
    {
        "number": "TEST-504",
        "vendor": "Bright Services",
        "date": "2026-12-04",
        "currency": "INR",
        "amount": 7800,
    },
    {
        "number": "TEST-505",
        "vendor": "Pacific Consulting",
        "date": "2026-12-05",
        "currency": "GBP",
        "amount": 600,
    },
]


def main() -> None:
    results = []
    passed = 0

    for expected in TEST_INVOICES:
        invoice_text = (
            f"Invoice Number: {expected['number']}\n"
            f"Vendor: {expected['vendor']}\n"
            f"Date: {expected['date']}\n"
            f"Currency: {expected['currency']}\n"
            f"Total Amount: {expected['amount']}"
        )

        start = perf_counter()

        try:
            actual = extract_invoice(invoice_text)
            elapsed = perf_counter() - start
            actual_data = actual.model_dump()

            expected_data = {
                "invoice_number": expected["number"],
                "vendor_name": expected["vendor"],
                "invoice_date": expected["date"],
                "currency": expected["currency"],
                "total_amount": expected["amount"],
            }

            status = "PASS" if actual_data == expected_data else "FAIL"

            if status == "PASS":
                passed += 1

            results.append(
                f"\n{expected['number']} - {status}\n"
                f"Currency: {expected['currency']}\n"
                f"Latency: {elapsed:.2f} seconds\n"
                f"Expected: {expected_data}\n"
                f"Actual: {actual_data}\n"
            )

        except (
            httpx.HTTPError,
            ValidationError,
            ValueError,
            KeyError,
            RuntimeError,
        ) as error:
            results.append(f"\n{expected['number']} - ERROR\n{error}\n")

    total = len(TEST_INVOICES)
    report = [
        "DAY 11 - ACTIVITY 3",
        "Prompt and Context Engineering Evaluation",
        "Prompt version: invoice_extraction_v2",
        "Model: llama3.2:3b",
        *results,
        "\n--- SUMMARY ---",
        f"Total test inputs: {total}",
        f"Passed: {passed}",
        f"Failed or errors: {total - passed}",
        f"Exact-match accuracy: {passed / total * 100:.2f}%",
    ]

    output = "\n".join(report)
    print(output)

    evidence_dir = Path("evidence/day11")
    evidence_dir.mkdir(parents=True, exist_ok=True)
    (evidence_dir / "prompt_engineering_evaluation.txt").write_text(
        output,
        encoding="utf-8",
    )

    print("\nEvidence saved: evidence/day11/prompt_engineering_evaluation.txt")


if __name__ == "__main__":
    main()
