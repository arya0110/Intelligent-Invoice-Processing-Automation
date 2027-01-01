
import pytest
from scripts.validate_invoices import validate_invoice


def create_invoice():
    return {
        "file_name": "test_invoice.pdf",
        "supplier": "Test Supplies GmbH",
        "invoice_number": "TEST-001",
        "invoice_date": "01.01.2027",
        "net_amount": 100.00,
        "vat_rate": 19,
        "vat_amount": 19.00,
        "total_amount": 119.00,
        "extraction_status": "SUCCESS"
    }


def test_valid_invoice_approved():
    invoice = create_invoice()

    result = validate_invoice(invoice, set())

    assert result["validation_status"] == "APPROVED"
    assert result["validation_issues"] == []


def test_duplicate_invoice_detected():
    invoice = create_invoice()

    seen = {
        ("test supplies gmbh", "test-001")
    }

    result = validate_invoice(invoice, seen)

    assert result["validation_status"] == "DUPLICATE"
    assert "DUPLICATE_INVOICE" in result["validation_issues"]


def test_missing_supplier():
    invoice = create_invoice()
    invoice["supplier"] = None

    result = validate_invoice(invoice, set())

    assert result["validation_status"] == "MANUAL_REVIEW"
    assert "MISSING_SUPPLIER" in result["validation_issues"]


def test_missing_invoice_number():
    invoice = create_invoice()
    invoice["invoice_number"] = None

    result = validate_invoice(invoice, set())

    assert "MISSING_INVOICE_NUMBER" in result["validation_issues"]


def test_incorrect_vat():
    invoice = create_invoice()
    invoice["vat_amount"] = 10.00

    result = validate_invoice(invoice, set())

    assert result["validation_status"] == "MANUAL_REVIEW"
    assert "VAT_CALCULATION_MISMATCH" in result["validation_issues"]


def test_incorrect_total():
    invoice = create_invoice()
    invoice["total_amount"] = 999.99

    result = validate_invoice(invoice, set())

    assert "TOTAL_MISMATCH" in result["validation_issues"]


def test_invalid_vat_rate():
    invoice = create_invoice()
    invoice["vat_rate"] = 25

    result = validate_invoice(invoice, set())

    assert "INVALID_VAT_RATE" in result["validation_issues"]
