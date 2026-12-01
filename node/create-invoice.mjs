// node create-invoice.mjs [usd] [asset]
import { createInvoice, paymentPage } from './payeasyway.mjs';

const [usd = '10', asset = 'ton:USDT'] = process.argv.slice(2);
const invoice = await createInvoice({ usd: Number(usd), asset, orderId: `A-${Date.now()}`, callbackUrl: process.env.PAYEASYWAY_CALLBACK_URL });
console.log(invoice.id, invoice.amount, invoice.asset, invoice.address);
console.log(paymentPage(invoice.id));
