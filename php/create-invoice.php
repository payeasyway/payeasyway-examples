<?php
// php create-invoice.php [usd] [asset]
require __DIR__ . '/payeasyway.php';

$invoice = payeasyway_create_invoice((float) ($argv[1] ?? 10), $argv[2] ?? 'ton:USDT', 'A-' . time(), getenv('PAYEASYWAY_CALLBACK_URL') ?: null);
echo "{$invoice['id']} {$invoice['amount']} {$invoice['asset']} {$invoice['address']}\n";
echo payeasyway_base() . "#/pay/{$invoice['id']}\n";
