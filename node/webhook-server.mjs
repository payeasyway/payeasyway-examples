// PAYEASYWAY_SECRET=... node webhook-server.mjs   (listens on PORT, default 3000)
import http from 'node:http';
import { verify } from './payeasyway.mjs';

const delivered = new Set(); // in production: a database table with a unique key on invoice.id

http.createServer((req, res) => {
  const chunks = [];
  let size = 0;
  req.on('data', (chunk) => {
    size += chunk.length;
    if (size > 65536) req.destroy();
    else chunks.push(chunk);
  });
  req.on('end', () => {
    const raw = Buffer.concat(chunks); // verify the raw body, not JSON.stringify(parsed)
    if (!verify(raw, req.headers['x-signature'], process.env.PAYEASYWAY_SECRET)) {
      return res.writeHead(401).end('bad signature');
    }
    const { event, invoice } = JSON.parse(raw);
    if (event === 'invoice.paid' && !delivered.has(invoice.id)) {
      delivered.add(invoice.id);
      console.log('paid order', invoice.order_id, invoice.usd, 'USD'); // deliver here
    } else {
      console.log('event', event, invoice.id);
    }
    return res.writeHead(200).end('ok');
  });
}).listen(process.env.PORT ?? 3000);
