<?php
declare(strict_types=1);

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(204);
    exit;
}

$path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH);

if ($path === '/api/health' && $_SERVER['REQUEST_METHOD'] === 'GET') {
    echo json_encode([
        'status' => 'ok',
        'service' => 'CIC-IoT2023 PHP REST API',
        'ml_service_configured' => getenv('ML_SERVICE_URL') !== false
    ]);
    exit;
}

if (($path === '/api/predict' || $path === '/predict') && $_SERVER['REQUEST_METHOD'] === 'POST') {

    if (!isset($_FILES['file']) || $_FILES['file']['error'] !== UPLOAD_ERR_OK) {
        http_response_code(400);
        echo json_encode(['error' => 'No CSV file uploaded or file upload failed']);
        exit;
    }

    $file = $_FILES['file'];

    if (strtolower(pathinfo($file['name'], PATHINFO_EXTENSION)) !== 'csv') {
        http_response_code(400);
        echo json_encode(['error' => 'Please upload a CSV file']);
        exit;
    }

    $model = $_POST['model'] ?? 'random_forest';

    if (!in_array($model, ['random_forest', 'xgboost'], true)) {
        http_response_code(400);
        echo json_encode(['error' => 'Invalid model selected']);
        exit;
    }

    $mlBase = rtrim(getenv('ML_SERVICE_URL') ?: 'http://ml-service:5000', '/');

    $postFields = [
        'file' => new CURLFile(
            $file['tmp_name'],
            'text/csv',
            $file['name']
        ),
        'model' => $model
    ];

    $ch = curl_init($mlBase . '/predict');

    curl_setopt_array($ch, [
        CURLOPT_POST => true,
        CURLOPT_POSTFIELDS => $postFields,
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_CONNECTTIMEOUT => 10,
        CURLOPT_TIMEOUT => 120
    ]);

    $response = curl_exec($ch);
    $curlError = curl_error($ch);
    $status = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);

    curl_close($ch);

    if ($response === false) {
        http_response_code(502);
        echo json_encode([
            'error' => 'Unable to reach ML inference service',
            'details' => $curlError
        ]);
        exit;
    }

    http_response_code($status > 0 ? $status : 502);
    echo $response;
    exit;
}

http_response_code(404);
echo json_encode([
    'error' => 'Route not found',
    'available' => ['/api/health', '/api/predict']
]);
