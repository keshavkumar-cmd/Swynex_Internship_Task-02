SWYNEX Technologies — Python Developer Internship

Task 02: Automate Validation (Curriculum V2)

1. Overview

This project automates invoice data validation and total calculation using Python's decimal.Decimal arithmetic to prevent floating-point rounding errors. It validates required fields, checks ISO date formats, enforces positive quantities, and generates separate valid and invalid output files.

Note: All input data (practice-data.csv, mock-input.json, and test rows SYNTH-0002, SYNTH-0003) is synthetic and created strictly for learning purposes. No real customer data, passwords, or API keys are included.

2. Tools & Environment

Language: Python 3.x

Libraries: Standard library only (csv, decimal, pathlib, datetime)

External Dependencies: None (zero pip install required)

3. Project Structure & Workflow

Swynex_Task_02/
│
├── practice-data.csv          # Input: 160 synthetic invoice records
├── data-dictionary.csv        # Field definitions reference
├── validate_invoices.py       # Main validation & calculation script
├── run_tests.py               # Automated test runner (T01, T02, T03)
├── validation-template.csv    # Test results log (expected, observed, PASS/FAIL)
├── README.md                  # Project documentation (this file)
└── output/                    # Auto-generated when script runs
    ├── validated_invoices.csv # Valid invoices with subtotal, tax & total
    └── invalid_invoices.csv   # Rejected invoices with error_reason


Original-to-Output Workflow:

Reads practice-data.csv line by line.

Validates invoice_id, customer_code, date (YYYY-MM-DD), quantity (> 0), unit_price (>= 0), and tax_rate (0 to 100).

Computes subtotal, tax_amount, and total_amount using Decimal with ROUND_HALF_UP to 2 decimal places.

Writes valid records to output/validated_invoices.csv and any rejected records (with error_reason) to output/invalid_invoices.csv.

4. How to Run (Setup)

Open a terminal inside the Swynex_Task_02 folder.

Ensure practice-data.csv is present in the same folder as validate_invoices.py.

Run the main validation script:

python validate_invoices.py


Expected Output:

Processing complete: {'total_rows': 160, 'valid_count': 160, 'invalid_count': 0}


Run the validation tests:

python run_tests.py


5. Validation Test Cases

test_id

test_case

expected

observed

pass_fail

evidence

T01

Normal input (INVOICE-0001)

Valid; subtotal=805.00, tax_amount=120.75, total_amount=925.75

Valid; subtotal=805.00, tax_amount=120.75, total_amount=925.75

PASS

python run_tests.py & output/validated_invoices.csv

T02

Missing or empty input (SYNTH-0002)

Rejected with missing field errors for customer_code and quantity

Rejected; Missing required field: 'customer_code'; Missing required numeric field: 'quantity'

PASS

python run_tests.py

T03

Constraint violation (SYNTH-0003, quantity=-3)

Rejected because quantity <= 0

Rejected; Constraint violation: quantity must be > 0 (got -3)

PASS

python run_tests.py

6. Assumptions & Limitations

Assumptions:

tax_rate is provided as a percentage (e.g., 15 means 15%).

Monetary calculations are rounded using ROUND_HALF_UP to 2 decimal places (0.01).

date follows the ISO format YYYY-MM-DD.

invoice_id is preserved as text.

Limitations:

Does not check for duplicate invoice_id values across multiple batches or files.

Does not perform currency conversion or multi-currency formatting.

Designed for local CSV batch processing rather than real-time database or API ingestion.