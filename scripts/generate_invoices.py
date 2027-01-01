
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

OUTPUT = Path("invoices")
OUTPUT.mkdir(exist_ok=True)

CUSTOMER = "NordTech Manufacturing GmbH"
ADDRESS = "Industriestrasse 25, 90441 Nuremberg, Germany"

SUPPLIERS = [
    "Bavaria Industrial Supplies GmbH",
    "TechParts Deutschland GmbH",
    "Precision Components AG",
    "Frankonia Office Solutions GmbH",
    "Euro Machinery Supplies GmbH",
    "Nuremberg Electronics GmbH",
    "German Industrial Tools GmbH"
]

def money(value):
    return Decimal(str(value)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )

def create_invoice(data, filename):
    pdf = canvas.Canvas(str(OUTPUT / filename), pagesize=A4)

    pdf.setTitle("Invoice " + str(data["invoice_number"]))

    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, 790, "BUSINESS INVOICE")

    pdf.setFont("Helvetica", 9)
    pdf.drawString(50, 765, "Synthetic training document - not a real invoice")

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, 720, "Supplier")

    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, 700, data["supplier"])
    pdf.drawString(50, 685, "Germany")
    pdf.drawString(50, 670, "VAT ID: " + data["vat_id"])

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(350, 720, "Customer")

    pdf.setFont("Helvetica", 10)
    pdf.drawString(350, 700, CUSTOMER)
    pdf.drawString(350, 685, ADDRESS)

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(50, 620, "Invoice Number:")
    pdf.setFont("Helvetica", 10)
    pdf.drawString(160, 620, data["invoice_number"])

    pdf.drawString(50, 600, "Invoice Date:")
    pdf.drawString(160, 600, data["date"])

    pdf.drawString(50, 580, "Payment Due:")
    pdf.drawString(160, 580, data["due_date"])

    pdf.line(50, 550, 540, 550)

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(50, 525, "Description")
    pdf.drawString(350, 525, "Net Amount (EUR)")

    pdf.line(50, 510, 540, 510)

    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, 485, "Industrial components and supplies")
    pdf.drawString(400, 485, str(data["net_amount"]))

    pdf.line(50, 460, 540, 460)

    pdf.drawString(350, 435, "Net Amount:")
    pdf.drawString(450, 435, str(data["net_amount"]))

    pdf.drawString(350, 415, "VAT Rate:")
    pdf.drawString(450, 415, str(data["vat_rate"]) + "%")

    pdf.drawString(350, 395, "VAT Amount:")
    pdf.drawString(450, 395, str(data["vat_amount"]))

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(350, 355, "TOTAL (EUR):")
    pdf.drawString(450, 355, str(data["total"]))

    pdf.setFont("Helvetica", 9)
    pdf.drawString(50, 100, "Payment terms: 30 days")
    pdf.drawString(50, 80, "Training dataset for invoice automation testing.")

    pdf.save()


invoices = []

# 14 normal invoices
for i in range(1, 15):
    net = money(100 + i * 47.50)
    rate = Decimal("19")
    vat = money(net * rate / 100)

    invoices.append({
        "invoice_number": f"RE-2026-{i:04d}",
        "supplier": SUPPLIERS[(i - 1) % len(SUPPLIERS)],
        "vat_id": f"DE1234567{i:03d}",
        "date": f"{(i % 12) + 1:02d}.11.2026",
        "due_date": "30 days",
        "net_amount": net,
        "vat_rate": rate,
        "vat_amount": vat,
        "total": money(net + vat)
    })

# 15: Exact duplicate of invoice 3
duplicate = invoices[2].copy()
invoices.append(duplicate)

# 16: Incorrect VAT amount
bad_vat = invoices[0].copy()
bad_vat["invoice_number"] = "RE-2026-0016"
bad_vat["vat_amount"] = Decimal("10.00")
bad_vat["total"] = money(bad_vat["net_amount"] + 10)
invoices.append(bad_vat)

# 17: Missing supplier name
missing_supplier = invoices[1].copy()
missing_supplier["invoice_number"] = "RE-2026-0017"
missing_supplier["supplier"] = ""
invoices.append(missing_supplier)

# 18: Incorrect invoice total
bad_total = invoices[3].copy()
bad_total["invoice_number"] = "RE-2026-0018"
bad_total["total"] = Decimal("999.99")
invoices.append(bad_total)

# 19: Missing invoice number
missing_number = invoices[4].copy()
missing_number["invoice_number"] = ""
invoices.append(missing_number)

# 20: Invalid VAT rate for this dataset
bad_rate = invoices[5].copy()
bad_rate["invoice_number"] = "RE-2026-0020"
bad_rate["vat_rate"] = Decimal("25")
bad_rate["vat_amount"] = money(
    bad_rate["net_amount"] * Decimal("25") / 100
)
bad_rate["total"] = money(
    bad_rate["net_amount"] + bad_rate["vat_amount"]
)
invoices.append(bad_rate)

# Generate all PDF files
for index, invoice in enumerate(invoices, start=1):
    filename = f"invoice_{index:02d}.pdf"
    create_invoice(invoice, filename)

print("=" * 45)
print("INVOICE DATASET GENERATED SUCCESSFULLY")
print("=" * 45)
print(f"Total invoices generated: {len(invoices)}")
print(f"Output directory: {OUTPUT.resolve()}")
print("Files: invoice_01.pdf to invoice_20.pdf")
print("=" * 45)
