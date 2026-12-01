<?php
// Tiny PayEasyWay client, no dependencies.
function payeasyway_base(): string { return getenv('PAYEASYWAY_URL') ?: 'https://payeasyway.pro/'; }

function payeasyway_sign(string $body, string $secret): string { return hash_hmac('sha256', $body, $secret); }

/** Check a webhook: compare over the raw body, in constant time. */
function payeasyway_verify(string $raw, string $signature, string $secret): bool {
    return $secret !== '' && hash_equals(payeasyway_sign($raw, $secret), $signature);
}

function payeasyway_create_invoice(float $usd, string $asset, string $orderId, ?string $callbackUrl = null): array {
    $payload = ['usd' => $usd, 'asset' => $asset, 'order_id' => $orderId];
    if ($callbackUrl) $payload['callback_url'] = $callbackUrl;
    $body = json_encode($payload, JSON_UNESCAPED_SLASHES); // sign exactly what is sent

    $context = stream_context_create(['http' => [
        'method' => 'POST',
        'header' => implode("\r\n", [
            'content-type: application/json',
            'x-api-key: ' . getenv('PAYEASYWAY_API_KEY'),
            'x-signature: ' . payeasyway_sign($body, (string) getenv('PAYEASYWAY_SECRET')),
        ]),
        'content' => $body,
        'ignore_errors' => true, // read the body of 4xx answers
        'timeout' => 15,
    ]]);
    $response = file_get_contents(payeasyway_base() . 'v1/invoices', false, $context);
    $data = json_decode((string) $response, true);
    if (!is_array($data) || isset($data['error'])) {
        throw new RuntimeException('PayEasyWay: ' . ($data['error'] ?? 'no answer'));
    }
    return $data;
}
