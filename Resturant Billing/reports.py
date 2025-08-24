from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

def generate_bill_pdf(order_items, mode, total, discount, tax, grand_total, filename=None):
    if filename is None:
        filename = f"Bill_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, "Restaurant Bill")
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 80, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    c.drawString(50, height - 100, f"Mode: {mode}")

    y = height - 140
    c.drawString(50, y, "Items:")
    y -= 20
    for item in order_items:
        name, qty, unit_price, total_price = item
        c.drawString(60, y, f"{name} x{qty} @ {unit_price:.2f}")
        y -= 20

    y -= 10
    c.drawString(50, y, f"Subtotal: {total:.2f}")
    y -= 20
    c.drawString(50, y, f"Discount: {discount:.2f}")
    y -= 20
    c.drawString(50, y, f"Tax: {tax:.2f}")
    y -= 20
    c.drawString(50, y, f"Grand Total: {grand_total:.2f}")

    c.save()
    return filename

