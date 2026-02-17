<?php

namespace App\Services;

use Illuminate\Support\Facades\Storage;
use Illuminate\Support\Collection;

/**
 * Чтение файлов конкурентов.
 */
class CompetitorDataService
{
    public function getVvpData(): Collection
    {
        return $this->readDataFile('vvp-last.txt');
    }

    public function getMobOzonData(): Collection
    {
        return $this->readDataFile('mob-ozon-last.txt');
    }

    protected function readDataFile(string $filename): Collection
    {
        if (!Storage::disk('local')->exists($filename)) {
            return collect();
        }

        $lines = explode("\n", trim(Storage::disk('local')->get($filename)));
        $data = collect();

        foreach ($lines as $line) {
            if (strlen($line) < 3) continue;
            $parts = explode('|', $line);
            $name = trim($parts[0]);
            $price = (int) preg_replace('/\s+/', '', $parts[1] ?? 0);
            $data->put($name, $price);
        }

        return $data->unique();
    }
}
