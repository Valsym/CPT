<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use Illuminate\Support\Facades\Storage;

class CompetitorPriceController extends Controller
{


    public function storeOzon(Request $request)
    {
        $data = $request->input('prices');
        Storage::disk('local')->put('mob-ozon-last.txt', $data);
        return response()->json(['status' => 'ok']);
    }

}
