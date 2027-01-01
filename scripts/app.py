
import sys
import json
import shutil
from pathlib import Path
from datetime import datetime, timezone

from flask import Flask, jsonify, request

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent

sys.path.insert(0, str(SCRIPT_DIR))

from extract_invoices import process_invoice
from validate_invoices import validate_invoice
from database_manager import connect_database, create_tables

app = Flask(__name__)

INVOICE_DIR = PROJECT_DIR / "incoming"

DESTINATIONS = {
    "APPROVED": PROJECT_DIR / "processed",
    "DUPLICATE": PROJECT_DIR / "rejected",
    "MANUAL_REVIEW": PROJECT_DIR / "manual_review"
}


def valid_filename(file_name):
    return (
        isinstance(file_name, str)
        and bool(file_name.strip())
        and Path(file_name).name == file_name
        and Path(file_name).suffix.lower() == ".pdf"
    )


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "application": "Intelligent Invoice Processing System",
        "version": "1.0",
        "status": "running"
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "invoice-processing-api",
        "timestamp": datetime.now(timezone.utc).isoformat()
    })


@app.route("/process", methods=["POST"])
def process():

    data = request.get_json(silent=True) or {}
    file_name = data.get("file_name")

    if not valid_filename(file_name):
        return jsonify({
            "status": "error",
            "message": "Invalid PDF filename"
        }), 400

    pdf_path = INVOICE_DIR / file_name

    # Idempotency: return the previous result if already moved
    if not pdf_path.is_file():

        for previous_status, folder in DESTINATIONS.items():

            if (folder / file_name).is_file():
                return jsonify({
                    "status": "success",
                    "file_name": file_name,
                    "validation_status": previous_status,
                    "already_processed": True,
                    "message": "Invoice was already processed"
                }), 200

        return jsonify({
            "status": "error",
            "message": "Invoice PDF not found"
        }), 404

    connection = connect_database()

    try:
        create_tables(connection)

        invoice = process_invoice(pdf_path)

        cursor = connection.cursor()

        cursor.execute("""
            SELECT supplier, invoice_number
            FROM invoices
            WHERE file_name != ?
              AND supplier IS NOT NULL
              AND invoice_number IS NOT NULL
        """, (file_name,))

        seen_invoices = {
            (supplier.strip().casefold(),
             number.strip().casefold())
            for supplier, number in cursor.fetchall()
        }

        invoice = validate_invoice(invoice, seen_invoices)

        now = datetime.now(timezone.utc).isoformat()

        connection.execute("""
            INSERT INTO invoices (
                file_name, supplier, invoice_number,
                invoice_date, net_amount, vat_rate,
                vat_amount, total_amount, extraction_status,
                validation_status, validation_issues,
                created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(file_name) DO UPDATE SET
                supplier = excluded.supplier,
                invoice_number = excluded.invoice_number,
                invoice_date = excluded.invoice_date,
                net_amount = excluded.net_amount,
                vat_rate = excluded.vat_rate,
                vat_amount = excluded.vat_amount,
                total_amount = excluded.total_amount,
                extraction_status = excluded.extraction_status,
                validation_status = excluded.validation_status,
                validation_issues = excluded.validation_issues,
                updated_at = excluded.updated_at
        """, (
            file_name,
            invoice.get("supplier"),
            invoice.get("invoice_number"),
            invoice.get("invoice_date"),
            invoice.get("net_amount"),
            invoice.get("vat_rate"),
            invoice.get("vat_amount"),
            invoice.get("total_amount"),
            invoice.get("extraction_status"),
            invoice.get("validation_status"),
            json.dumps(invoice.get("validation_issues", [])),
            now,
            now
        ))

        connection.execute("""
            INSERT INTO processing_logs (
                file_name, event_type, event_details, event_time
            )
            VALUES (?, ?, ?, ?)
        """, (
            file_name,
            "API_PROCESSING",
            json.dumps(invoice.get("validation_issues", [])),
            now
        ))

        connection.commit()

        return jsonify({
            "status": "success",
            "file_name": file_name,
            "supplier": invoice.get("supplier"),
            "invoice_number": invoice.get("invoice_number"),
            "validation_status": invoice.get("validation_status"),
            "issues": invoice.get("validation_issues", []),
            "message": "Invoice processed and saved successfully"
        }), 200

    except Exception:
        connection.rollback()
        app.logger.exception("Invoice processing failed")

        return jsonify({
            "status": "error",
            "message": "Invoice processing failed"
        }), 500

    finally:
        connection.close()


@app.route("/finalize", methods=["POST"])
def finalize():

    data = request.get_json(silent=True) or {}

    file_name = data.get("file_name")
    validation_status = data.get("validation_status")

    if not valid_filename(file_name):
        return jsonify({
            "status": "error",
            "message": "Invalid PDF filename"
        }), 400

    if validation_status not in DESTINATIONS:
        return jsonify({
            "status": "error",
            "message": "Invalid validation status"
        }), 400

    source = INVOICE_DIR / file_name
    destination_folder = DESTINATIONS[validation_status]

    destination_folder.mkdir(parents=True, exist_ok=True)

    destination = destination_folder / file_name

    # Idempotency: repeated movement requests are safe
    if not source.is_file():

        if destination.is_file():
            return jsonify({
                "status": "success",
                "file_name": file_name,
                "validation_status": validation_status,
                "already_moved": True,
                "message": "Invoice was already moved"
            }), 200

        return jsonify({
            "status": "error",
            "message": "Source invoice not found"
        }), 404

    if destination.exists():
        return jsonify({
            "status": "error",
            "message": "Destination file already exists"
        }), 409

    try:
        shutil.move(str(source), str(destination))

        return jsonify({
            "status": "success",
            "file_name": file_name,
            "validation_status": validation_status,
            "destination": str(destination),
            "message": "Invoice moved successfully"
        }), 200

    except OSError:
        app.logger.exception("Invoice movement failed")

        return jsonify({
            "status": "error",
            "message": "File movement failed"
        }), 500


if __name__ == "__main__":

    print("=" * 50)
    print("INVOICE PROCESSING API")
    print("=" * 50)
    print("Server: http://127.0.0.1:5000")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
