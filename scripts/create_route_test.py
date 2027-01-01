
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from pathlib import Path

output = Path("incoming/route_approved_test.pdf")

pdf = canvas.Canvas(str(output), pagesize=A4)

lines = [
    ("BUSINESS INVOICE", 790),
    ("Synthetic training document - not a real invoice", 765),
    ("Supplier", 720),
    ("Route Test Supplies GmbH", 700),
    ("Germany", 685),
    ("VAT ID: DE123456789", 670),
    ("Customer", 720),
    ("NordTech Manufacturing GmbH", 700),
    ("Industriestrasse 25, 90441 Nuremberg, Germany", 685),
    ("Invoice Number: ROUTE-TEST-APPROVED-001", 620),
    ("Invoice Date: 01.01.2027", 600),
    ("Payment Due: 30 days", 580),
    ("Description Net Amount (EUR)", 525),
    ("Industrial components and supplies 100.00", 485),
    ("Net Amount: 100.00", 435),
    ("VAT Rate: 19%", 415),
    ("VAT Amount: 19.00", 395),
    ("TOTAL (EUR): 119.00", 355),
    ("Payment terms: 30 days", 100),
    ("Training dataset for invoice automation testing.", 80)
]

for text, y in lines:
    pdf.setFont("Helvetica-Bold" if y == 790 else "Helvetica", 10)
    pdf.drawString(50, y, text)

pdf.save()

print("Created:", output.resolve())
