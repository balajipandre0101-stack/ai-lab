from pydantic import ValidationError

from ai_lab.invoice_model import ExtractedInvoice

invalid_invoice = {
    "invoice_number": "INV-1001",
    "vendor_name": "ABC Technologies",
    "invoice_date": "2026-12-09",
    "currency": "INR",
    "total_amount": -500,
}

try:
    ExtractedInvoice.model_validate(invalid_invoice)
    print("Unexpected result: invalid invoice was accepted.")

except ValidationError as error:
    print("Validation failure detected successfully.")
    print(error)
