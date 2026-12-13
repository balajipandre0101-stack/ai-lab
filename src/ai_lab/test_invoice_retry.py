from unittest.mock import patch

from ai_lab.invoice_extraction import extract_invoice

invalid_response = {
    "message": {
        "content": (
            '{"invoice_number":"INV-1001",'
            '"vendor_name":"ABC Technologies",'
            '"invoice_date":"2026-12-09",'
            '"currency":"INR",'
            '"total_amount":-500}'
        )
    }
}

valid_response = {
    "message": {
        "content": (
            '{"invoice_number":"INV-1001",'
            '"vendor_name":"ABC Technologies",'
            '"invoice_date":"2026-12-09",'
            '"currency":"INR",'
            '"total_amount":12500}'
        )
    }
}


class MockResponse:
    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self.data


with patch(
    "ai_lab.invoice_extraction.httpx.post",
    side_effect=[
        MockResponse(invalid_response),
        MockResponse(valid_response),
    ],
) as mock_post:
    invoice = extract_invoice("Sample invoice")

    assert invoice.total_amount == 12500.0
    assert mock_post.call_count == 2

    print("Initial validation failed as expected.")
    print("Retry returned valid invoice data.")
    print(f"Number of attempts: {mock_post.call_count}")
    print("Retry test: PASSED")
