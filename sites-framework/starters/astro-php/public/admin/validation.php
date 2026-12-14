<?php
declare(strict_types=1);

function plain_text(mixed $value, int $limit = 5000): string
{
    if (!is_string($value) || strlen($value) > $limit || preg_match('/[<>\x00]/', $value)) {
        throw new InvalidArgumentException('El texto contiene marcado o excede el límite.');
    }
    return trim($value);
}

function safe_image(mixed $value): string
{
    $value = plain_text($value, 300);
    if ($value !== '' && (!preg_match('~^/img/[a-zA-Z0-9/_-]+\.(svg|jpg|jpeg|png|webp|gif)$~', $value) || str_contains($value, '..'))) {
        throw new InvalidArgumentException('La imagen debe ser una ruta local bajo /img/.');
    }
    return $value;
}

function safe_markdown(mixed $value): string
{
    $value = plain_text($value, 100000);
    if (preg_match('/(?:javascript|vbscript|data)\s*:/i', $value)) throw new InvalidArgumentException('Markdown con protocolo no permitido.');
    return $value;
}

function normalize_settings(array $value): array
{
    $result = [];
    foreach (['phone_display', 'whatsapp', 'whatsapp_message', 'calendar_url', 'email'] as $key) {
        $result[$key] = plain_text($value[$key] ?? '', 500);
    }
    if ($result['whatsapp'] !== '' && !preg_match('/^[1-9][0-9]{7,14}$/', $result['whatsapp'])) throw new InvalidArgumentException('WhatsApp inválido.');
    if ($result['email'] !== '' && !filter_var($result['email'], FILTER_VALIDATE_EMAIL)) throw new InvalidArgumentException('Correo inválido.');
    $url = $result['calendar_url'];
    if ($url !== '/contacto' && $url !== '') {
        $parts = parse_url($url);
        if (!filter_var($url, FILTER_VALIDATE_URL) || ($parts['scheme'] ?? '') !== 'https' || isset($parts['user']) || isset($parts['pass'])) throw new InvalidArgumentException('La agenda requiere HTTPS sin credenciales.');
    }
    return $result;
}

function normalize_content(array $value): array
{
    $result = ['properties' => [], 'blog' => []];
    foreach (array_keys($result) as $collection) {
        $items = $value[$collection] ?? [];
        if (!is_array($items) || count($items) > 1000) throw new InvalidArgumentException('Colección inválida.');
        foreach ($items as $slug => $item) {
            if (!is_string($slug) || !preg_match('/^[a-z0-9]+(?:-[a-z0-9]+)*$/', $slug) || !is_array($item)) throw new InvalidArgumentException('Identificador de contenido inválido.');
            $entry = ['title' => plain_text($item['title'] ?? '', 300), 'body' => safe_markdown($item['body'] ?? ''), 'image' => safe_image($item['image'] ?? ''), 'updated_at' => plain_text($item['updated_at'] ?? '', 60)];
            if ($entry['title'] === '') throw new InvalidArgumentException('El título es obligatorio.');
            if ($collection === 'properties') {
                foreach (['summary', 'type', 'zone', 'location'] as $key) $entry[$key] = plain_text($item[$key] ?? '');
                foreach (['price', 'area'] as $key) {
                    $number = $item[$key] ?? null;
                    if (!is_int($number) && !is_float($number)) throw new InvalidArgumentException('Precio/superficie requieren números.');
                    if (!is_finite((float) $number) || ($key === 'area' ? $number <= 0 : $number < 0)) throw new InvalidArgumentException('Precio/superficie fuera de rango.');
                    $entry[$key] = $number;
                }
                foreach (['bedrooms', 'bathrooms'] as $key) {
                    $number = $item[$key] ?? null;
                    if ($number !== null && (!is_int($number) || $number < 0)) throw new InvalidArgumentException('Habitaciones/baños deben ser enteros no negativos.');
                    $entry[$key] = $number;
                }
                if (!in_array($item['currency'] ?? '', ['MXN', 'USD', 'EUR'], true) || !in_array($item['status'] ?? '', ['venta', 'preventa', 'entrega-inmediata', 'reservada'], true)) throw new InvalidArgumentException('Moneda o estado inválido.');
                $entry['currency'] = $item['currency']; $entry['status'] = $item['status'];
                foreach (['featured', 'demo'] as $key) {
                    if (isset($item[$key]) && !is_bool($item[$key])) throw new InvalidArgumentException('Bandera inválida.');
                    $entry[$key] = $item[$key] ?? ($key === 'demo');
                }
                foreach (['features', 'payment'] as $key) {
                    if (!is_array($item[$key] ?? []) || count($item[$key] ?? []) > 100) throw new InvalidArgumentException('Lista inválida.');
                    $entry[$key] = array_map(static fn($text) => plain_text($text, 1000), array_values($item[$key] ?? []));
                }
            } else {
                $entry['description'] = plain_text($item['description'] ?? '', 1000);
                $date = $item['date'] ?? '';
                $parsed = is_string($date) ? DateTimeImmutable::createFromFormat('!Y-m-d', $date) : false;
                if (!$parsed || $parsed->format('Y-m-d') !== $date) throw new InvalidArgumentException('Fecha inválida.');
                $entry['date'] = $date;
                if (isset($item['draft']) && !is_bool($item['draft'])) throw new InvalidArgumentException('Estado de borrador inválido.');
                $entry['draft'] = $item['draft'] ?? true;
            }
            $result[$collection][$slug] = $entry;
        }
    }
    return $result;
}

function normalize_state(array $state): array
{
    if (($state['version'] ?? null) !== 1) throw new InvalidArgumentException('Versión de estado inválida.');
    $clean = ['version' => 1];
    foreach (['copies', 'settings', 'content', 'media', 'trash'] as $key) {
        if (!array_key_exists($key, $state)) continue;
        if (!is_array($state[$key])) throw new InvalidArgumentException('Estado inválido.');
        $clean[$key] = $state[$key];
    }
    if (isset($clean['settings'])) $clean['settings'] = normalize_settings($clean['settings']);
    if (isset($clean['content'])) $clean['content'] = normalize_content($clean['content']);
    foreach ($clean['copies'] ?? [] as $id => $copy) {
        if (!is_string($id) || !preg_match('/^[a-zA-Z0-9._:-]+$/', $id) || !is_string($copy) || strlen($copy) > 10000) throw new InvalidArgumentException('Copy inválido.');
        $clean['copies'][$id] = sanitize_copy($copy);
    }
    foreach ($clean['media'] ?? [] as $filename => $metadata) {
        if (!is_string($filename) || basename($filename) !== $filename || !is_array($metadata)) throw new InvalidArgumentException('Metadatos inválidos.');
        safe_image('/img/' . $filename);
        $clean['media'][$filename] = ['caption' => plain_text($metadata['caption'] ?? '', 1000), 'updated_at' => plain_text($metadata['updated_at'] ?? '', 60)];
    }
    foreach ($clean['trash'] ?? [] as $entry) {
        if (!is_array($entry) || !in_array($entry['collection'] ?? '', ['properties', 'blog'], true) || !is_string($entry['id'] ?? null)) throw new InvalidArgumentException('Papelera inválida.');
        normalize_content([$entry['collection'] => [$entry['id'] => $entry['item'] ?? null]]);
    }
    return $clean;
}
