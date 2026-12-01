<?php
// Webhook entry point. Local check: php -S 127.0.0.1:3000 webhook.php
require __DIR__ . '/payeasyway.php';

$raw = (string) file_get_contents('php://input'); // raw body
if (!payeasyway_verify($raw, $_SERVER['HTTP_X_SIGNATURE'] ?? '', (string) getenv('PAYEASYWAY_SECRET'))) {
    http_response_code(401);
    exit('bad signature');
}

$data = json_decode($raw, true);
$invoice = $data['invoice'];
if ($data['event'] === 'invoice.paid') {
    // One delivery per invoice. In production use a UNIQUE column in your database.
    $marker = sys_get_temp_dir() . '/payeasyway-' . preg_replace('/\W/', '', $invoice['id']);
    $handle = @fopen($marker, 'x'); // fails if the file already exists
    if ($handle) {
        fclose($handle);
        error_log("paid order {$invoice['order_id']} {$invoice['usd']} USD"); // deliver here
    }
} else {
    error_log("event {$data['event']} {$invoice['id']}");
}
echo 'ok'; // 2xx = accepted
