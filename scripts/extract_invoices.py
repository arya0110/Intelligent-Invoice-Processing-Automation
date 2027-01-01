
import re
import json
import csv
from pathlib import Path
from pypdf import PdfReader

INPUT_DIR = Path("invoices")
OUTPUT_DIR = Path("database")

OUTPUT_DIR.mkdir(exist_ok=True)


def extract_text(pdf_path):
    reader = PdfReader(str(pdf_path))
    return "\n".join(
        page.extract_text() or ""
        for page in reader.pages
    )


def find_value(pattern, text):
    match = re.search(pattern, text, re.MULTILINE)

    if match:
        value = match.group(1).strip()
        return value if value else None

    return None


def extract_supplier(text):
    lines = text.splitlines()

    for index, line in enumerate(lines):
        if line.strip() == "Supplier":
            if index + 1 < len(lines):
                candidate = lines[index + 1].strip()

                if candidate and candidate != "Germany":
                    return candidate

            return None

    return None


def extract_amount(pattern, text):
    value = find_value(pattern, text)

    if value is None:
        return None

    try:
        return float(value.replace(",", "."))
    except ValueError:
        return None


def process_invoice(pdf_path):
    text = extract_text(pdf_path)

    invoice = {
        "file_name": pdf_path.name,
        "supplier": extract_supplier(text),

        "invoice_number": find_value(
            r"^Invoice Number:[\t]*(.*)$", text
        ),

        "invoice_date": find_value(
            r"^Invoice Date:[\t]*(.*)$", text
        ),
        
	"net_amount": extract_amount(
	    r"^Net Amount:[ \t]*([0-9.,]+)", text
	),

	"vat_rate": extract_amount(
	    r"^VAT Rate:[ \t]*([0-9.,]+)[ \t]*%", text
	),

	"vat_amount": extract_amount(
    	    r"^VAT Amount:[ \t]*([0-9.,]+)", text
	),

	"total_amount": extract_amount(
    	    r"^TOTAL \(EUR\):[ \t]*([0-9.,]+)", text
	)

    }

    required_fields = [
        "supplier",
        "invoice_number",
        "invoice_date",
        "net_amount",
        "vat_rate",
        "vat_amount",
        "total_amount"
    ]

    invoice["missing_fields"] = [
        field for field in required_fields
        if invoice[field] is None
        or invoice[field] == ""
    ]

    invoice["extraction_status"] = (
        "INCOMPLETE" if invoice["missing_fields"]
        else "SUCCESS"
    )

    return invoice


def main():
    pdf_files = sorted(INPUT_DIR.glob("*.pdf"))

    if not pdf_files:
        print("No PDF invoices found.")
        return

    results = []

    for pdf_path in pdf_files:
        try:
            result = process_invoice(pdf_path)
            results.append(result)

            print(
                f"{pdf_path.name}: "
                f"{result['extraction_status']}"
            )

        except Exception as error:
            print(f"ERROR: {pdf_path.name}: {error}")

    json_path = OUTPUT_DIR / "extracted_invoices.json"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    csv_path = OUTPUT_DIR / "extracted_invoices.csv"

    if results:
        with open(
            csv_path, "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(
                file, fieldnames=results[0].keys()
            )
            writer.writeheader()
            writer.writerows(results)

    successful = sum(
        item["extraction_status"] == "SUCCESS"
        for item in results
    )

    incomplete = len(results) - successful

    print("\n" + "=" * 45)
    print("INVOICE EXTRACTION SUMMARY")
    print("=" * 45)
    print(f"Total invoices: {len(results)}")
    print(f"Successful: {successful}")
    print(f"Incomplete: {incomplete}")
    print(f"JSON saved: {json_path}")
    print(f"CSV saved: {csv_path}")
    print("=" * 45)


if __name__ == "__main__":
    main()
