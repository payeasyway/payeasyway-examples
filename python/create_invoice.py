"""python create_invoice.py [usd] [asset]"""
import os
import sys
import time

from payeasyway import create_invoice, payment_page

usd = float(sys.argv[1]) if len(sys.argv) > 1 else 10
asset = sys.argv[2] if len(sys.argv) > 2 else "ton:USDT"
invoice = create_invoice(usd, asset, f"A-{int(time.time())}", os.environ.get("PAYEASYWAY_CALLBACK_URL"))
print(invoice["id"], invoice["amount"], invoice["asset"], invoice["address"])
print(payment_page(invoice["id"]))
