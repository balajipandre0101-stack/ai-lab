from pathlib import Path

import httpx
from pydantic import ValidationError

from ai_lab.invoice_extraction import extract_invoice
from ai_lab.invoice_test_data import INVOICE_TEST_DATA


def main() -> None:
    results = []
    passed = 0

    print("Starting 20-invoice extraction evaluation...\n")

    for expected in INVOICE_TEST_DATA:
        invoice_text = f"""
        Invoice Number: {expected["invoice_number"]}
        Vendor: {expected["vendor_name"]}
        Date: {expected["invoice_date"]}
        Currency: {expected["currency"]}
        Total Amount: {expected["total_amount"]}
        """

        try:
            actual = extract_invoice(invoice_text)
            actual_data = actual.model_dump()

            if actual_data == expected:
                passed += 1
                status = "PASS"
            else:
                status = "FAIL"

            results.append(
                f"{expected['invoice_number']}: {status}\n"
                f"Expected: {expected}\n"
                f"Actual: {actual_data}\n"
            )

        except (httpx.HTTPError, ValidationError, ValueError, KeyError) as error:
            results.append(f"{expected['invoice_number']}: ERROR - {error}\n")

    total = len(INVOICE_TEST_DATA)
    accuracy = (passed / total) * 100

    results.append("\n--- EVALUATION SUMMARY ---")
    results.append(f"Total invoices: {total}")
    results.append(f"Passed: {passed}")
    results.append(f"Failed or errors: {total - passed}")
    results.append(f"Validation accuracy: {accuracy:.2f}%")
    results.append("Required threshold: 95%")
    results.append(f"Overall result: {'PASS' if accuracy >= 95 else 'FAIL'}")

    report = "\n".join(results)
    print(report)

    evidence_path = Path("evidence/day11")
    evidence_path.mkdir(parents=True, exist_ok=True)
    (evidence_path / "invoice_evaluation.txt").write_text(
        report,
        encoding="utf-8",
    )

    print("\nEvidence saved: evidence/day11/invoice_evaluation.txt")


if __name__ == "__main__":
    main()
