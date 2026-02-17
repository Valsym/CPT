<?php

use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;

Route::post('/competitor-prices/ozon', [App\Http\Controllers\Api\CompetitorPriceController::class, 'storeOzon']);

// Как пользоваться маршрутом:
// curl -X POST http://your-site.com/api/upload-ozon \
//  -H "Content-Type: application/json" \
//  -d @ozon_products.json // если в корне проекта
// или
// -d @C:\Users\Ler2\Downloads\ozon_products.json
Route::post('/upload-ozon', function (Request $request) {
    // Получаем данные из тела запроса (ожидается JSON)
    $items = $request->json()->all();

    // Проверяем, что данные — это массив
    if (!is_array($items)) {
        return response()->json(['error' => 'Invalid data format, expected array'], 400);
    }

    // Преобразуем массив товаров в строки для файла mob-ozon-last.txt
    $lines = [];
    foreach ($items as $item) {
        // Ожидаем, что каждый элемент содержит 'name' и 'price'
        if (isset($item['name']) && isset($item['price'])) {
            // Убираем лишние пробелы и приводим цену к числу без форматирования
            $name = trim($item['name']);
            $price = (float) $item['price'];
            $lines[] = "{$name}|{$price}";
        }
    }

    // Сохраняем в файл (путь: storage/app/vvp-last.txt)
    $content = implode("\n", $lines);
    file_put_contents(storage_path('app/private/mob-ozon-last.txt'), $content);

    return response()->json([
        'success' => true,
        'count' => count($lines),
        'file' => 'mob-ozon-last.txt'
    ]);
});

