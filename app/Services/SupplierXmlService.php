<?php

namespace App\Services;

use Exception;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Storage;
use SimpleXMLElement;

/**
 * Загрузка и парсинг XML поставщика с кэшированием.
 */
class SupplierXmlService
{
    protected $xmlUrl;
    protected $cacheFile;

    public function __construct()
    {
        $this->xmlUrl = config('supplier.xml_url');
        $this->cacheFile = 'catalog.xml';
    }

    public function load(): SimpleXMLElement
    {
        $this->refreshIfNeeded();

        $xmlString = Storage::disk('local')->get($this->cacheFile);
        return new SimpleXMLElement($xmlString);
    }

    protected function refreshIfNeeded(): void
    {
        $cachePath = Storage::disk('local')->path($this->cacheFile);
        $filemtime = file_exists($cachePath) ? filemtime($cachePath) : 0;

        // Если файла нет или он старше 3600 секунд
        if ((time() - $filemtime) > 3600) {
            $this->downloadXml();
        }
    }

    protected function downloadXml(): void
    {
        $response = Http::get($this->xmlUrl);
        if ($response->failed()) {
            throw new Exception('Не удалось загрузить XML поставщика');
        }
        Storage::disk('local')->put($this->cacheFile, $response->body());
    }
}
