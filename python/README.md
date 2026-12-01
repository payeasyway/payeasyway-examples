# Python

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

python create_invoice.py 10 ton:USDT      # create an invoice
BOT_TOKEN=... python bot.py               # Telegram bot, webhook on :8080/webhook
```

The bot needs a public HTTPS address (ports 80 or 443 outside) that forwards to `/webhook`.
Register the shop with the platform type "Telegram bot" and set `webhook_url` to that address.
