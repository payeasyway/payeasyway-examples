// Tiny PayEasyWay client: no dependencies, Node.js 18+.
import { createHmac, timingSafeEqual } from 'node:crypto';

const BASE = process.env.PAYEASYWAY_URL ?? 'https://payeasyway.pro/';

export const sign = (body, secret) => createHmac('sha256', secret).update(body).digest('hex');

/** Check a webhook: compare over the raw body, in constant time. No secret: nothing is valid. */
export function verify(raw, signature, secret) {
  if (!secret) return false;
  const expected = Buffer.from(sign(raw, secret));
  const got = Buffer.from(signature ?? '');
  return got.length === expected.length && timingSafeEqual(got, expected);
}

export async function createInvoice({ usd, asset, orderId, callbackUrl }) {
  // Sign exactly the bytes that are sent. JSON.stringify drops undefined fields.
  const body = JSON.stringify({ usd, asset, order_id: orderId, callback_url: callbackUrl });
  const res = await fetch(`${BASE}v1/invoices`, {
    method: 'POST',
    headers: {
      'content-type': 'application/json',
      'x-api-key': process.env.PAYEASYWAY_API_KEY,
      'x-signature': sign(body, process.env.PAYEASYWAY_SECRET),
    },
    body,
    signal: AbortSignal.timeout(15000),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(`PayEasyWay ${res.status}: ${data.error}`);
  return data;
}

export const paymentPage = (id) => `${BASE}#/pay/${id}`;
