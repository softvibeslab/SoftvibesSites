<?php
declare(strict_types=1);
// Development-only router. PHP's built-in server does not enforce .htaccess.
$root = realpath(__DIR__ . '/../dist');
$url = rawurldecode((string) parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH));
if ($root === false || str_contains($url, "\0") || preg_match('~(^|/)\.|^/admin/(storage/|config\.|bootstrap\.php|lib\.php|validation\.php)~', $url)) {
    http_response_code(404); exit('No encontrado');
}
$file = realpath($root . $url);
if ($file !== false && is_dir($file)) $file = realpath($file . (str_starts_with($url, '/admin') ? '/index.php' : '/index.html'));
if ($file === false || !str_starts_with($file, $root . DIRECTORY_SEPARATOR) || !is_file($file)) { http_response_code(404); exit('No encontrado'); }
if (pathinfo($file, PATHINFO_EXTENSION) === 'php') { require $file; return true; }
return false;
