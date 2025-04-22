<?php
header('Content-Type: application/json');

$data = json_decode(file_get_contents('php://input'), true);
if (isset($data['name']) && isset($data['email']) && isset($data['phone'])) {
    // Здесь можно добавить код для сохранения клиента в базу данных
    echo json_encode(['status' => 'success', 'message' => 'Клиент добавлен']);
} else {
    echo json_encode(['status' => 'error', 'message' => 'Недостаточно данных']);
}
?>