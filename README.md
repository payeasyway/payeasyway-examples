# PayEasyWay integration examples

Minimal working examples of accepting crypto payments with [PayEasyWay](https://payeasyway.pro/):
create an invoice, verify the webhook signature, and a Telegram bot that sells an item.

| Folder | What is inside | Requirements |
|---|---|---|
| [`python/`](python/) | API client, **Telegram bot with payment (aiogram 3)** | Python 3.10+, aiogram 3 |
| [`node/`](node/) | create an invoice, webhook receiver | Node.js 18+, no dependencies |
| [`php/`](php/) | create an invoice, webhook entry point | PHP 8.0+ |

Documentation: <https://payeasyway.pro/docs/> · [quickstart](https://payeasyway.pro/docs/quickstart.html) ·
[API](https://payeasyway.pro/docs/api/) · [webhooks](https://payeasyway.pro/docs/webhooks.html) ·
[authorization and signing](https://payeasyway.pro/docs/auth.html)

## Before you start

1. Sign in at <https://payeasyway.pro/>, create a shop and pass moderation.
2. Save the API key and the signing secret: they are shown once.
3. Put them into environment variables. **Never commit them** and never call the API from a browser or a mobile app.

```bash
export PAYEASYWAY_API_KEY=...
export PAYEASYWAY_SECRET=...
export PAYEASYWAY_CALLBACK_URL=https://your.domain/webhook   # your shop's domain, or the host of webhook_url
```

## How a payment works

1. Your server sends `POST v1/invoices` with the price in USD, an asset key such as `ton:USDT` or `trc20:USDT`
   and your order number. The raw body is signed with HMAC-SHA256 (`x-signature`).
2. Show the buyer the address and the exact amount, or send them to `https://payeasyway.pro/#/pay/<invoice id>`.
3. When the transfer is confirmed, your server receives `invoice.paid`. **Verify the signature over the raw body**,
   deliver once per invoice and answer `2xx`. The platform repeats the webhook until it gets `2xx`.

`invoice.paid_late` and `invoice.funds_credited` mean that money reached your balance outside the normal flow
(late payment, overpayment, top-up). What to do with the order is your decision; the examples only log them.

These examples are deliberately small. In production add a database, retries, logging and HTTPS.
