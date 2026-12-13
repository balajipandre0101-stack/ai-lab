INVOICE_TEST_DATA = [
    {
        "invoice_number": f"INV-{1000 + i}",
        "vendor_name": f"Vendor {i}",
        "invoice_date": "2026-12-09",
        "currency": "INR",
        "total_amount": 1000 + (i * 500),
    }
    for i in range(1, 21)
]
