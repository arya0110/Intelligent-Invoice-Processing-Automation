
import json
import csv
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

INPUT_FILE = Path("database/extracted_invoices.json")
OUTPUT_DIR = Path("database")

# Configured rates for this synthetic project
ALLOWED_VAT_RATES = {
    Decimal("0"),
    Decimal("7"),
    Decimal("19")
}

CENT = Decimal("0.01")
TOLERANCE = Decimal("0.01")


def decimal_value(value):
    if value is None:
        return None

    return Decimal(str(value))


def money(value):
    return value.quantize(
        CENT,
        rounding=ROUND_HALF_UP
    )


def validate_invoice(invoice, seen_invoices):

    issues = []

    supplier = invoice.get("supplier")
    invoice_number = invoice.get("invoice_number")

    # 1. Required field validation
    required_fields = [
        "supplier",
        "invoice_number",
        "invoice_date",
        "net_amount",
        "vat_rate",
        "vat_amount",
        "total_amount"
    ]

    for field in required_fields:
        value = invoice.get(field)

        if value is None or value == "":
            issues.append(f"MISSING_{field.upper()}")

    # 2. Duplicate detection
    if supplier and invoice_number:
        duplicate_key = (
            supplier.strip().casefold(),
            invoice_number.strip().casefold()
        )

        if duplicate_key in seen_invoices:
            issues.append("DUPLICATE_INVOICE")
        else:
            seen_invoices.add(duplicate_key)

    # 3. Financial validation
    net = decimal_value(invoice.get("net_amount"))
    vat_rate = decimal_value(invoice.get("vat_rate"))
    vat = decimal_value(invoice.get("vat_amount"))
    total = decimal_value(invoice.get("total_amount"))

    # 4. VAT rate validation
    if vat_rate is not None:
        if vat_rate not in ALLOWED_VAT_RATES:
            issues.append("INVALID_VAT_RATE")

    # 5. VAT amount validation
    if net is not None and vat_rate is not None and vat is not None:
        expected_vat = money(
            net * vat_rate / Decimal("100")
        )

        if abs(expected_vat - vat) > TOLERANCE:
            issues.append("VAT_CALCULATION_MISMATCH")

    # 6. Total amount validation
    if net is not None and vat is not None and total is not None:
        expected_total = money(net + vat)

        if abs(expected_total - total) > TOLERANCE:
            issues.append("TOTAL_MISMATCH")

    # 7. Final processing decision
    if "DUPLICATE_INVOICE" in issues:
        status = "DUPLICATE"

    elif issues:
        status = "MANUAL_REVIEW"

    else:
        status = "APPROVED"

    invoice["validation_issues"] = issues
    invoice["validation_status"] = status

    return invoice


def main():

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        invoices = json.load(file)

    seen_invoices = set()
    validated = []

    for invoice in invoices:
        result = validate_invoice(
            invoice,
            seen_invoices
        )

        validated.append(result)

        print(
            f"{result['file_name']}: "
            f"{result['validation_status']} | "
            f"{result['validation_issues']}"
        )

    # Save JSON
    json_file = OUTPUT_DIR / "validated_invoices.json"

    with open(json_file, "w", encoding="utf-8") as file:
        json.dump(
            validated,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Save CSV
    csv_file = OUTPUT_DIR / "validated_invoices.csv"

    with open(
        csv_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=validated[0].keys()
        )

        writer.writeheader()
        writer.writerows(validated)

    # Summary
    approved = sum(
        item["validation_status"] == "APPROVED"
        for item in validated
    )

    duplicates = sum(
        item["validation_status"] == "DUPLICATE"
        for item in validated
    )

    manual_review = sum(
        item["validation_status"] == "MANUAL_REVIEW"
        for item in validated
    )

    print("\n" + "=" * 50)
    print("INVOICE VALIDATION SUMMARY")
    print("=" * 50)

    print(f"Total invoices: {len(validated)}")
    print(f"Approved: {approved}")
    print(f"Duplicates: {duplicates}")
    print(f"Manual review: {manual_review}")

    print("=" * 50)
    print(f"JSON: {json_file}")
    print(f"CSV: {csv_file}")
    print("=" * 50)


if __name__ == "__main__":
    main()
