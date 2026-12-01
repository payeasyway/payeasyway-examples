"""Tiny PayEasyWay client: standard library only."""
import hashlib
import hmac
import json
import os
import urllib.error
import urllib.request

BASE = os.environ.get("PAYEASYWAY_URL", "https://payeasyway.pro/")


def sign(body: bytes, secret: str) -> str:
    return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def verify(raw: bytes, signature: str, secret: str) -> bool:
    """Check a webhook: compare over the raw body, in constant time. No secret: nothing is valid."""
    if not secret:
        return False
    return hmac.compare_digest(sign(raw, secret).encode(), (signature or "").encode())


def create_invoice(usd, asset, order_id, callback_url=None) -> dict:
    payload = {"usd": usd, "asset": asset, "order_id": order_id}
    if callback_url:
        payload["callback_url"] = callback_url
    # Sign exactly the bytes that are sent.
    body = json.dumps(payload, separators=(",", ":")).encode()
    request = urllib.request.Request(
        BASE + "v1/invoices",
        data=body,
        headers={
            "content-type": "application/json",
            "user-agent": "payeasyway-example",
            "x-api-key": os.environ["PAYEASYWAY_API_KEY"],
            "x-signature": sign(body, os.environ["PAYEASYWAY_SECRET"]),
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        text = error.read().decode(errors="replace")
        raise RuntimeError(f"PayEasyWay {error.code}: {text}") from None


def payment_page(invoice_id: str) -> str:
    return f"{BASE}#/pay/{invoice_id}"
