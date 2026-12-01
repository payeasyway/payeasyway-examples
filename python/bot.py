"""Telegram bot that sells one item for crypto (aiogram 3).

The bot polls Telegram and, in the same process, receives PayEasyWay webhooks on /webhook.
Register the shop as a Telegram bot and set its webhook_url to the public address of /webhook.

Environment: BOT_TOKEN, PAYEASYWAY_API_KEY, PAYEASYWAY_SECRET, PAYEASYWAY_CALLBACK_URL,
optional PRICE_USD, ASSET, PORT.
"""
import asyncio
import json
import logging
import os
import sqlite3
import uuid

from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from aiohttp import web

from payeasyway import create_invoice, payment_page, verify

PRICE_USD = float(os.environ.get("PRICE_USD", "5"))
ASSET = os.environ.get("ASSET", "ton:USDT")
log = logging.getLogger("bot")
dp = Dispatcher()


def open_db(path="orders.db"):
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, chat_id INTEGER, usd REAL, delivered INTEGER DEFAULT 0)")
    return db


db = open_db()


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(f"Send /buy to pay {PRICE_USD:g} USD in crypto.")


@dp.message(Command("buy"))
async def buy(message: Message):
    order_id = uuid.uuid4().hex
    # The order is saved first, so a fast webhook always finds it.
    with db:
        db.execute("INSERT INTO orders (id, chat_id, usd) VALUES (?, ?, ?)", (order_id, message.chat.id, PRICE_USD))
    try:
        invoice = await asyncio.to_thread(
            create_invoice, PRICE_USD, ASSET, order_id, os.environ.get("PAYEASYWAY_CALLBACK_URL")
        )
    except Exception:
        log.exception("invoice not created")
        await message.answer("Could not create the invoice. Please send /buy again in a minute.")
        return
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Pay", url=payment_page(invoice["id"]))]]
    )
    await message.answer(
        f"Send exactly {invoice['amount']} {invoice['asset']} ({invoice['network']}) to\n{invoice['address']}\n\n"
        "I will write here as soon as the network confirms the payment.",
        reply_markup=keyboard,
    )


def paid_order(data: dict):
    """Return (chat_id, order_id) once for a paid order of the right amount, otherwise None."""
    if data.get("event") != "invoice.paid":
        log.info("event %s: handle by your own rules", data.get("event"))
        return None
    invoice = data["invoice"]
    row = db.execute("SELECT chat_id, usd FROM orders WHERE id = ?", (invoice.get("order_id"),)).fetchone()
    if not row or float(invoice["usd"]) < row[1]:
        return None
    with db:
        done = db.execute("UPDATE orders SET delivered = 1 WHERE id = ? AND delivered = 0", (invoice["order_id"],))
    return (row[0], invoice["order_id"]) if done.rowcount == 1 else None


async def webhook(request: web.Request):
    raw = await request.read()
    if not verify(raw, request.headers.get("x-signature", ""), os.environ["PAYEASYWAY_SECRET"]):
        return web.Response(status=401, text="bad signature")
    order = paid_order(json.loads(raw))
    if order:
        chat_id, order_id = order
        try:
            # Deliver your goods here.
            await request.app["bot"].send_message(chat_id, "Payment received. Thank you!")
        except Exception:
            # Not delivered: forget the mark and answer 500, the platform will repeat the webhook.
            with db:
                db.execute("UPDATE orders SET delivered = 0 WHERE id = ?", (order_id,))
            log.exception("delivery failed")
            return web.Response(status=500)
    return web.Response(text="ok")


async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(os.environ["BOT_TOKEN"])
    app = web.Application()
    app["bot"] = bot
    app.router.add_post("/webhook", webhook)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.environ.get("PORT", "8080"))).start()
    try:
        await dp.start_polling(bot)
    finally:
        await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
