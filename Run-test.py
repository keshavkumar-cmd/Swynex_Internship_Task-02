from Validate_invoices import validate_and_compute

test_cases = [
    (
        "T01",
        "Normal input (INVOICE-0001 from practice-data.csv)",
        {
            "invoice_id": "INVOICE-0001",
            "date": "2026-01-01",
            "customer_code": "Customer Code 1",
            "quantity": "7",
            "unit_price": "115",
            "tax_rate": "15",
        },
        True,
        "subtotal=805.00, tax_amount=120.75, total_amount=925.75",
    ),
    (
        "T02",
        "Missing or empty input (blank quantity & customer_code)",
        {
            "invoice_id": "SYNTH-0002",
            "date": "2026-01-02",
            "customer_code": "",
            "quantity": "",
            "unit_price": "100",
            "tax_rate": "10",
        },
        False,
        "Rejected with missing field errors",
    ),
    (
        "T03",
        "Constraint violation (negative/zero quantity)",
        {
            "invoice_id": "SYNTH-0003",
            "date": "2026-01-03",
            "customer_code": "Customer Code 2",
            "quantity": "-3",
            "unit_price": "100",
            "tax_rate": "10",
        },
        False,
        "Rejected with quantity must be > 0 error",
    ),
]

for test_id, name, row, expected_ok, expected_desc in test_cases:
    ok, result = validate_and_compute(row)
    status = "PASS" if ok == expected_ok else "FAIL"
    print(f"[{test_id}] {name}")
    print(f"  Expected: {expected_desc}")
    print(f"  Observed: ok={ok}, result={result}")
    print(f"  Status:   {status}\n")