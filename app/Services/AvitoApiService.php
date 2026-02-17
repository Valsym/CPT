<?php

namespace App\Services;

use Exception;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Storage;

/**
 * Этот сервис инкапсулирует всю работу с API Авито: получение токена,
 *  запрос товаров, обработку пагинации.
 */
class AvitoApiService
{
    protected $clientId;
    protected $clientSecret;
    protected $tokenCacheKey = 'avito_access_token';

    public function __construct()
    {
        $this->clientId = config('avito.client_id');
        $this->clientSecret = config('avito.client_secret');
    }

    /**
     * Получить действующий токен (из кэша или запросить новый)
     */
    protected function getToken(): string
    {
        return Cache::remember($this->tokenCacheKey, now()->addMinutes(50), function () {
            return $this->requestNewToken();
        });
    }

    /**
     * Запросить новый токен у Авито
     */
    protected function requestNewToken(): string
    {
        $response = Http::asForm()->post('https://api.avito.ru/token', [
            'grant_type' => 'client_credentials',
            'client_id' => $this->clientId,
            'client_secret' => $this->clientSecret,
        ]);

        if ($response->failed()) {
            Log::error('Failed to get Avito token', ['response' => $response->body()]);
            throw new Exception('Не удалось получить токен Авито');
        }

        $data = $response->json();
        return $data['access_token'];
    }

    /**
     * Получить список товаров с Авито
     */
    public function getItems(string $status = 'active', bool $debug = false, bool $echo = false, bool $force = false): array
    {
        $perPage = $debug ? 12 : 50;
        $maxPages = $debug ? 1 : 5;

        $allItems = [];
        $page = 1;

        do {
            $items = $this->fetchItemsPage($status, $page, $perPage);
            if (empty($items)) {
                break;
            }

            foreach ($items as $item) {
                $title = $item['title'] ?? 'no title';
                $price = $item['price'] ?? 0;
                $url = $item['url'] ?? '';
                $allItems[$title] = [$price, $url];

                if ($echo) {
                    $this->info("$title|$price|$url");
                }
            }

            $page++;
        } while ($page <= $maxPages && count($items) === $perPage);

        // Сохраняем в файл (можно через Storage)
        $this->saveItemsToFile($allItems, $status);

        return $allItems;
    }

    protected function fetchItemsPage(string $status, int $page, int $perPage): array
    {
        $token = $this->getToken();
        $url = 'https://api.avito.ru/core/v1/items?' . http_build_query([
                'page' => $page,
                'per_page' => $perPage,
                'status' => $status,
            ]);

        $response = Http::withToken($token)->get($url);

        if ($response->status() === 401) {
            // Token expired - очистим кэш и получим новый
            Cache::forget($this->tokenCacheKey);
            $token = $this->getToken();
            $response = Http::withToken($token)->get($url);
        }

        if ($response->failed()) {
            Log::error('Avito API error', ['status' => $response->status(), 'body' => $response->body()]);
            return [];
        }

        return $response->json('resources') ?? [];
    }

    protected function saveItemsToFile(array $items, string $status): void
    {
        $filename = $status === 'active' ? 'my-avito-last-act.txt' : 'my-avito-last-old.txt';
        $content = collect($items)->map(fn($data, $title) => "$title|{$data[0]}|{$data[1]}")->implode("\n");
        Storage::disk('local')->put($filename, $content);
    }

    private function info(string $string)
    {
        echo "$string\n";
    }
}
