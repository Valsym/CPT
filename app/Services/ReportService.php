<?php

namespace App\Services;

use Illuminate\Support\Facades\Storage;

/**
 * Генерация отчёта.
 */
class ReportService
{
    public function generate(array $rows, int $mobo): void
    {
        $header = $this->buildHeader($mobo);
        $content = $header . "\n" . implode("\n", $rows);
        Storage::disk('local')->put('check-all.txt', $content);
    }

    protected function buildHeader(int $mobo): string
    {
        $base = "\n------------------------------------------------------\n" . date("d-m-Y H:i") . "\n";
        if ($mobo === 1) {
            return $base . "myname|status|vendorCode|MobName|str_vasha|vasha|boc|rrc|myid|myprice|mydelta|total|vvprice|my_vvp";
        } elseif ($mobo === 2) {
            return $base . "myname|status|vendorCode|MobName|str_vasha|vasha|boc|rrc|myid|myprice|mydelta|total|vvprice|mobprice";
        } else {
            return $base . "myname|status|vendorCode|MobName|str_vasha|vasha|boc|rrc|myid|myprice|mydelta|total|mobprice|my_mob";
        }
    }
}
