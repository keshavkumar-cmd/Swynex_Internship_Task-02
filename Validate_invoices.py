import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from datetime import datetime

TWO_PLACES = Decimal("0.01")
REQUIRED_COLUMNS = ["invoice_id", "date", "customer_code", "quantity", "unit_price", "tax_rate"]


def to_decimal(value: str, field_name: str) -> Decimal:
    if value is None or str(value).strip() == "":
        raise ValueError(f"Missing required numeric field: '{field_name}'")
    try:
        return Decimal(str(value).strip())
    except InvalidOperation:
        raise ValueError(f"Invalid numeric value for '{field_name}': {value!r}")


def validate_date(value: str) -> str:
    if value is None or str(value).strip() == "":
        raise ValueError("Missing required field: 'date'")
    s = str(value).strip()
    try:
        datetime.strptime(s, "%Y-%m-%d")
        return s
    except ValueError:
        raise ValueError(f"Invalid ISO date format for 'date': {value!r} (expected YYYY-MM-DD)")


def validate_and_compute(row: dict) -> tuple[bool, dict]:
    """Validate one invoice row and compute totals using Decimal arithmetic."""
    errors = []

    invoice_id = (row.get("invoice_id") or "").strip()
    if not invoice_id:
        errors.append("Missing required field: 'invoice_id'")

    customer_code = (row.get("customer_code") or "").strip()
    if not customer_code:
        errors.append("Missing required field: 'customer_code'")

    try:
        date_str = validate_date(row.get("date"))
    except ValueError as e:
        date_str = ""
        errors.append(str(e))

    quantity = unit_price = tax_rate = None

    try:
        quantity = to_decimal(row.get("quantity"), "quantity")
        if quantity <= 0:
            errors.append(f"Constraint violation: quantity must be > 0 (got {quantity})")
    except ValueError as e:
        errors.append(str(e))

    try:
        unit_price = to_decimal(row.get("unit_price"), "unit_price")
        if unit_price < 0:
            errors.append(f"Constraint violation: unit_price must be >= 0 (got {unit_price})")
    except ValueError as e:
        errors.append(str(e))

    try:
        tax_rate = to_decimal(row.get("tax_rate"), "tax_rate")
        if tax_rate < 0 or tax_rate > 100:
            errors.append(f"Constraint violation: tax_rate must be between 0 and 100 (got {tax_rate})")
    except ValueError as e:
        errors.append(str(e))

    if errors:
        return False, {**row, "error_reason": "; ".join(errors)}

    subtotal = (quantity * unit_price).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
    tax_amount = (subtotal * (tax_rate / Decimal("100"))).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
    total_amount = (subtotal + tax_amount).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)

    return True, {
        "invoice_id": invoice_id,
        "date": date_str,
        "customer_code": customer_code,
        "quantity": str(quantity),
        "unit_price": str(unit_price.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)),
        "tax_rate": str(tax_rate),
        "subtotal": str(subtotal),
        "tax_amount": str(tax_amount),
        "total_amount": str(total_amount),
    }


def process_csv(input_path: Path, valid_output: Path, invalid_output: Path) -> dict:
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    valid_rows = []
    invalid_rows = []

    with input_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("Input CSV is empty or missing a header row.")
        missing_cols = [c for c in REQUIRED_COLUMNS if c not in reader.fieldnames]
        if missing_cols:
            raise ValueError(f"Input CSV is missing required columns: {missing_cols}")

        for row in reader:
            ok, result = validate_and_compute(row)
            if ok:
                valid_rows.append(result)
            else:
                invalid_rows.append(result)

    valid_output.parent.mkdir(parents=True, exist_ok=True)

    valid_fields = REQUIRED_COLUMNS + ["subtotal", "tax_amount", "total_amount"]
    with valid_output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=valid_fields)
        writer.writeheader()
        writer.writerows(valid_rows)

    invalid_fields = REQUIRED_COLUMNS + ["error_reason"]
    with invalid_output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=invalid_fields)
        writer.writeheader()
        writer.writerows(invalid_rows)

    return {
        "total_rows": len(valid_rows) + len(invalid_rows),
        "valid_count": len(valid_rows),
        "invalid_count": len(invalid_rows),
    }


if __name__ == "__main__":
    summary = process_csv(
        input_path=Path("practice-data.csv"),
        valid_output=Path("output/validated_invoices.csv"),
        invalid_output=Path("output/invalid_invoices.csv"),
    )
    print("Processing complete:", summary)