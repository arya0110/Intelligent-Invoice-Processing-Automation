
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path("database/invoices.db")
INPUT_FILE = Path("database/validated_invoices.json")


def connect_database():
    DB_PATH.parent.mkdir(exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def create_tables(connection):

    connection.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT NOT NULL UNIQUE,
            supplier TEXT,
            invoice_number TEXT,
            invoice_date TEXT,
            net_amount REAL,
            vat_rate REAL,
            vat_amount REAL,
            total_amount REAL,
            extraction_status TEXT,
            validation_status TEXT,
            validation_issues TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS processing_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT NOT NULL,
            event_type TEXT NOT NULL,
            event_details TEXT,
            event_time TEXT NOT NULL,
            FOREIGN KEY (file_name)
                REFERENCES invoices(file_name)
        )
    """)

    connection.commit()


def import_invoices(connection):

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        invoices = json.load(file)

    now = datetime.now(timezone.utc).isoformat()

    for invoice in invoices:

        connection.execute("""
            INSERT INTO invoices (
                file_name,
                supplier,
                invoice_number,
                invoice_date,
                net_amount,
                vat_rate,
                vat_amount,
                total_amount,
                extraction_status,
                validation_status,
                validation_issues,
                created_at,
                updated_at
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
            invoice.get("file_name"),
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
                file_name,
                event_type,
                event_details,
                event_time
            )
            VALUES (?, ?, ?, ?)
        """, (
            invoice.get("file_name"),
            "VALIDATION_PROCESSED",
            json.dumps(invoice.get("validation_issues", [])),
            now
        ))

    connection.commit()

    print(f"Imported or updated {len(invoices)} invoices.")


def show_summary(connection):

    cursor = connection.cursor()

    cursor.execute("""
        SELECT validation_status, COUNT(*)
        FROM invoices
        GROUP BY validation_status
        ORDER BY validation_status
    """)

    print("\nDATABASE SUMMARY")
    print("=" * 40)

    for status, count in cursor.fetchall():
        print(f"{status}: {count}")

    cursor.execute("SELECT COUNT(*) FROM invoices")
    print(f"\nTotal invoices: {cursor.fetchone()[0]}")

    cursor.execute("SELECT COUNT(*) FROM processing_logs")
    print(f"Processing log entries: {cursor.fetchone()[0]}")

    print("=" * 40)


def main():

    if not INPUT_FILE.exists():
        print("Validated invoice JSON not found.")
        return

    connection = connect_database()

    try:
        create_tables(connection)
        import_invoices(connection)
        show_summary(connection)

        print(f"\nDatabase saved at: {DB_PATH.resolve()}")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
