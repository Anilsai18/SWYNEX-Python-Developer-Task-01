"""Parse and validate the supplied synthetic invoice CSV."""
import csv
import logging
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

REQUIRED_FIELDS = ["invoice_id", "date", "customer_code", "quantity", "unit_price", "tax_rate"]
OUTPUT_FIELDS = REQUIRED_FIELDS + ["subtotal", "tax_amount", "total"]

def configure_logger(log_path):
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("invoice_parser")
    logger.setLevel(logging.INFO)
    for old_handler in list(logger.handlers):
        old_handler.close()
        logger.removeHandler(old_handler)
    handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler)
    return logger

def parse_decimal(value, field):
    try:
        number = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValueError(f"{field} must be a valid number")
    if not number.is_finite():
        raise ValueError(f"{field} must be finite")
    return number

def parse_invoice_row(row):
    cleaned = {key: (row.get(key) or "").strip() for key in REQUIRED_FIELDS}
    for key in ("invoice_id", "customer_code"):
        if not cleaned[key]:
            raise ValueError(f"{key} is required")
    try:
        parsed_date = date.fromisoformat(cleaned["date"])
    except ValueError:
        raise ValueError("date must be a valid YYYY-MM-DD date")
    try:
        quantity = int(cleaned["quantity"])
    except ValueError:
        raise ValueError("quantity must be an integer")
    if quantity <= 0:
        raise ValueError("quantity must be greater than 0")
    unit_price = parse_decimal(cleaned["unit_price"], "unit_price")
    tax_rate = parse_decimal(cleaned["tax_rate"], "tax_rate")
    if unit_price < 0:
        raise ValueError("unit_price cannot be negative")
    if tax_rate < 0 or tax_rate > 100:
        raise ValueError("tax_rate must be between 0 and 100")
    subtotal = (Decimal(quantity) * unit_price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    tax_amount = (subtotal * tax_rate / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    total = (subtotal + tax_amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return {
        "invoice_id": cleaned["invoice_id"],
        "date": parsed_date.isoformat(),
        "customer_code": cleaned["customer_code"],
        "quantity": quantity,
        "unit_price": format(unit_price, "f"),
        "tax_rate": format(tax_rate, "f"),
        "subtotal": format(subtotal, ".2f"),
        "tax_amount": format(tax_amount, ".2f"),
        "total": format(total, ".2f"),
    }

def process_csv(input_path, output_path, rejected_path, log_path):
    logger = configure_logger(log_path)
    input_path = Path(input_path)
    if not input_path.exists():
        logger.error("INPUT_MISSING | %s", input_path)
        raise FileNotFoundError(f"Input file not found: {input_path}")
    valid, rejected = [], []
    with input_path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            logger.error("INPUT_EMPTY | CSV has no header")
            raise ValueError("Input CSV is empty or has no header")
        missing = [field for field in REQUIRED_FIELDS if field not in reader.fieldnames]
        if missing:
            logger.error("HEADER_INVALID | missing columns: %s", missing)
            raise ValueError(f"Missing required columns: {missing}")
        for line_number, row in enumerate(reader, start=2):
            try:
                parsed = parse_invoice_row(row)
                valid.append(parsed)
            except (ValueError, TypeError) as exc:
                bad = {key: row.get(key, "") for key in REQUIRED_FIELDS}
                bad["source_line"] = line_number
                bad["rejection_reason"] = str(exc)
                rejected.append(bad)
                logger.warning("ROW_REJECTED | line=%s | reason=%s", line_number, exc)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(rejected_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(valid)
    rejected_fields = REQUIRED_FIELDS + ["source_line", "rejection_reason"]
    with open(rejected_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rejected_fields)
        writer.writeheader()
        writer.writerows(rejected)
    logger.info("SUMMARY | accepted=%s | rejected=%s", len(valid), len(rejected))
    return {"accepted": len(valid), "rejected": len(rejected), "total": len(valid) + len(rejected)}

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    result = process_csv(root/"data"/"practice-data.csv",
                         root/"output"/"processed-invoices.csv",
                         root/"output"/"rejected-rows.csv",
                         root/"logs"/"parser.log")
    print(f"Processing complete: {result['accepted']} accepted, {result['rejected']} rejected.")
