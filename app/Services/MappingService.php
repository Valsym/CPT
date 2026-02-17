<?php

namespace App\Services;

use Illuminate\Support\Collection;

/**
 * Работа с соответствиями. Можно загружать массивы из файлов-конфигов.
 */
class MappingService
{
    protected array $vvpMap;
    protected array $myMap;
    protected array $mobMap;

    public function __construct()
    {
        // Загружаем из файлов (например, config/mappings/vvp.php)
        $this->vvpMap = config('mappings.vvp');
        $this->myMap = config('mappings.my');
        $this->mobMap = config('mappings.mob');
    }

    public function getVvpData()
    {
        return $this->vvpMap;
    }

    public function getMobData()
    {
        return $this->mobMap;
    }

    /**
     * Найти название товара конкурента VVP по артикулу
     */
    public function findVvpNameByArticle(string $article): ?string
    {
        return $this->findNameByArticle($article, $this->vvpMap);
    }

    /**
     * Найти цену конкурента VVP по артикулу (используя данные из файла)
     */
    public function getVvpPriceByArticle(string $article, Collection $vvpData): int
    {
        $name = $this->findVvpNameByArticle($article);
        return $name ? ($vvpData->get($name) ?? 0) : 0;
    }

    // Аналогично для mob и my
    /**
     * Найти название товара конкурента VVP по артикулу
     */
    public function findMyNameByArticle(string $article): ?string
    {
        return $this->findNameByArticle($article, $this->myMap);
    }

    /**
     * Найти цену конкурента VVP по артикулу (используя данные из файла)
     */
    public function getMyPriceByArticle(string $article, Collection $myData): int
    {
        $name = $this->findMyNameByArticle($article);
        return $name ? ($myData->get($name) ?? 0) : 0;
    }
    /**
     * Найти название товара конкурента VVP по артикулу
     */
    public function findMobNameByArticle(string $article): ?string
    {
        return $this->findNameByArticle($article, $this->mobMap);
    }

    /**
     * Найти цену конкурента VVP по артикулу (используя данные из файла)
     */
    public function getMobPriceByArticle(string $article, Collection $mobData): int
    {
        $name = $this->findMobNameByArticle($article);
        return $name ? ($mobData->get($name) ?? 0) : 0;
    }

    protected function findNameByArticle(string $article, array $map): ?string
    {
        foreach ($map as $name => [$art, $extra]) {
            if (strcasecmp(trim($art), trim($article)) === 0) {
                return $name;
            }
        }
        return null;
    }
}
