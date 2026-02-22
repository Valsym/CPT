import puppeteer from 'puppeteer-extra';
import StealthPlugin from 'puppeteer-extra-plugin-stealth';

puppeteer.use(StealthPlugin());

const sellerUrl = process.argv[2];
if (!sellerUrl) {
    console.error('Usage: node ozon-parser.js <seller-page-url>');
    process.exit(1);
}

const browser = await puppeteer.launch({
    headless: true,
    args: [
        '--no-sandbox',
        '--disable-setuid-sandbox',
        '--disable-blink-features=AutomationControlled',
        '--disable-web-security',
        '--disable-features=IsolateOrigins,site-per-process',
        '--disable-dev-shm-usage',
        '--disable-accelerated-2d-canvas',
        '--disable-gpu',
        '--window-size=1920,1080',
        '--proxy-server=http://5.129.206.247:8888'
    ],
});

const page = await browser.newPage();

// Устанавливаем максимально реалистичный User-Agent и заголовки
await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36');
await page.setExtraHTTPHeaders({
    'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
    'Accept-Encoding': 'gzip, deflate, br',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
    'Cache-Control': 'max-age=0',
});

// Устанавливаем размер окна как у обычного пользователя
await page.setViewport({ width: 1920, height: 1080 });

console.error(`Navigating to ${sellerUrl}...`);

// Переходим на страницу с ожиданием загрузки
await page.goto(sellerUrl, { waitUntil: 'networkidle2', timeout: 90000 });

// Сохраняем скриншот для отладки (опционально)
await page.screenshot({ path: '/tmp/ozon-debug.png', fullPage: true });
console.error('Screenshot saved to /tmp/ozon-debug.png');

// Случайная задержка после загрузки
await new Promise(resolve => setTimeout(resolve, 3000 + Math.random() * 3000));

// Ждём появления основного контейнера с товарами (используем data-атрибут вместо класса)
try {
    await page.waitForSelector('[data-widget="tileGridDesktop"]', { timeout: 20000 });
    console.error('Container with data-widget="tileGridDesktop" found.');
} catch (e) {
    console.error('Container not found. Check if page loaded correctly.');
    await browser.close();
    process.exit(1);
}

// Прокрутка страницы до полной загрузки товаров
let previousHeight;
let scrollAttempts = 0;
const maxScrollAttempts = 40;

while (scrollAttempts < maxScrollAttempts) {
    previousHeight = await page.evaluate('document.body.scrollHeight');
    await page.evaluate('window.scrollTo(0, document.body.scrollHeight)');
    // Случайная задержка 2-5 секунд
    await new Promise(resolve => setTimeout(resolve, 2000 + Math.random() * 3000));
    const newHeight = await page.evaluate('document.body.scrollHeight');
    if (newHeight === previousHeight) {
        // Если высота не меняется, пробуем ещё раз с большей задержкой
        await new Promise(resolve => setTimeout(resolve, 4000 + Math.random() * 3000));
        const finalHeight = await page.evaluate('document.body.scrollHeight');
        if (finalHeight === previousHeight) break;
    }
    scrollAttempts++;
}

console.error('Scrolling finished. Extracting data...');

// Сбор данных (адаптируем ваш код под evaluate)
const items = await page.evaluate(() => {
    const results = [];
    // Используем XPath, как в вашем скрипте
    const xpath = '//div[@data-widget="tileGridDesktop"]//div[@data-index]//span[contains(@class, "tsBody500Medium")]';
    const evaluator = document.evaluate(xpath, document.body, null, XPathResult.ANY_TYPE, null);
    let element = evaluator.iterateNext();
    while (element) {
        const title = element.textContent.trim();
        // Ищем цену в родительских элементах
        const tile = element.closest('[data-index]');
        let price = '0';
        if (tile) {
            // Пробуем найти цену по разным селекторам
            const priceElement = tile.querySelector('[data-widget="webPrice"], span[class*="price"]');
            if (priceElement) {
                price = priceElement.textContent.replace(/[^\d]/g, '');
            }
        }
        if (title && price && price !== '0') {
            results.push(`${title}|${price}`);
        }
        element = evaluator.iterateNext();
    }
    return results;
});

await browser.close();

const uniqueItems = [...new Set(items)];
console.log(uniqueItems.join('\n'));


// import puppeteer from 'puppeteer-extra';
// import StealthPlugin from 'puppeteer-extra-plugin-stealth';
//
// puppeteer.use(StealthPlugin());
//
// const sellerUrl = process.argv[2];
// if (!sellerUrl) {
//     console.error('Usage: node ozon-parser.js <seller-page-url>');
//     process.exit(1);
// }
//
// const browser = await puppeteer.launch({
//     headless: true,
//     args: [
//         '--no-sandbox',
//         '--disable-setuid-sandbox',
//         '--disable-blink-features=AutomationControlled',
//         '--disable-web-security',
//         '--disable-features=IsolateOrigins,site-per-process',
//         '--window-size=1280,800',
//     ],
// });
//
// const page = await browser.newPage();
//
// // Устанавливаем viewport под размер окна
// await page.setViewport({ width: 1280, height: 800 });
//
// // Реалистичный User-Agent (можно ротировать)
// await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36');
//
// // Дополнительные заголовки
// await page.setExtraHTTPHeaders({
//     'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
//     'Accept-Encoding': 'gzip, deflate, br',
//     'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
//     'Sec-Ch-Ua': '"Chromium";v="122", "Not(A:Brand";v="24", "YaBrowser";v="24.6", "Yowser";v="2.5"',
//     'Sec-Ch-Ua-Mobile': '?0',
//     'Sec-Ch-Ua-Platform': '"Windows"',
//     'Upgrade-Insecure-Requests': '1',
// });
//
// // Функция случайной задержки
// const randomDelay = (min = 2000, max = 4000) =>
//     new Promise(resolve => setTimeout(resolve, Math.floor(Math.random() * (max - min + 1) + min)));
//
// console.error(`Navigating to ${sellerUrl}...`);
//
// let retries = 3;
// let success = false;
//
// while (retries-- > 0 && !success) {
//     try {
//         await page.goto(sellerUrl, { waitUntil: 'networkidle2', timeout: 60000 });
//         success = true;
//     } catch (e) {
//         console.error(`Attempt failed, retries left: ${retries}`);
//         if (retries === 0) throw e;
//         await randomDelay(5000, 10000);
//     }
// }
//
// // Ждём появления основного контейнера с товарами
// try {
//     await page.waitForSelector('#contentScrollPaginator', { timeout: 15000 });
//     console.error('Content container found.');
// } catch (e) {
//     console.error('Container #contentScrollPaginator not found. Check page structure.');
//     // Сохраним скриншот для отладки
//     await page.screenshot({ path: '/tmp/ozon-error.png', fullPage: true });
//     console.error('Screenshot saved to /tmp/ozon-error.png');
//     await browser.close();
//     process.exit(1);
// }
//
// // Прокрутка страницы до полной загрузки товаров
// let previousHeight;
// let scrollAttempts = 0;
// const maxScrollAttempts = 30;
//
// while (scrollAttempts < maxScrollAttempts) {
//     previousHeight = await page.evaluate('document.body.scrollHeight');
//     await page.evaluate('window.scrollTo(0, document.body.scrollHeight)');
//     await randomDelay(3000, 5000);
//     const newHeight = await page.evaluate('document.body.scrollHeight');
//     if (newHeight === previousHeight) {
//         await randomDelay(4000, 6000);
//         const finalHeight = await page.evaluate('document.body.scrollHeight');
//         if (finalHeight === previousHeight) break;
//     }
//     scrollAttempts++;
// }
//
// console.error('Scrolling finished. Extracting data...');
//
// // Сбор данных
// const items = await page.evaluate(() => {
//     const results = [];
//     const xpath = '//div[@id="contentScrollPaginator"]//div[@data-index]//span[@class="tsBody500Medium"]';
//     const evaluator = document.evaluate(xpath, document.body, null, XPathResult.ANY_TYPE, null);
//     let element = evaluator.iterateNext();
//     while (element) {
//         const title = element.textContent.trim();
//         const parent1 = element.parentElement?.parentElement;
//         if (parent1) {
//             let prev1 = parent1.previousElementSibling;
//             let price1 = prev1?.querySelector('span')?.textContent || '0';
//             if (price1.includes('Стало дешевле') || price1.startsWith('Осталось')) {
//                 prev1 = prev1?.previousElementSibling;
//                 price1 = prev1?.querySelector('span')?.textContent || '0';
//             }
//             price1 = price1.replace(/[^\d]/g, '');
//             if (title && price1) {
//                 results.push(`${title}|${price1}`);
//             }
//         }
//         element = evaluator.iterateNext();
//     }
//     return results;
// });
//
// await browser.close();
//
// const uniqueItems = [...new Set(items)];
// console.log(uniqueItems.join('\n'));


/*import puppeteer from 'puppeteer';

const sellerUrl = process.argv[2]; // ожидаем полный URL страницы продавца
if (!sellerUrl) {
    console.error('Usage: node ozon-parser.js <seller-page-url>');
    process.exit(1);
}

const browser = await puppeteer.launch({
    headless: true,
    args: [
        '--no-sandbox',
        '--disable-setuid-sandbox',
        '--disable-blink-features=AutomationControlled',
    ],
});

const page = await browser.newPage();
await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36');
await page.setExtraHTTPHeaders({
    'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
});

console.error(`Navigating to ${sellerUrl}...`);
await page.goto(sellerUrl, { waitUntil: 'networkidle2', timeout: 60000 });

// Функция для случайной задержки (чтобы не нагружать сервер)
const randomDelay = (min = 2000, max = 4000) =>
    new Promise(resolve => setTimeout(resolve, Math.floor(Math.random() * (max - min + 1) + min)));

// Ждём появления основного контейнера с товарами
try {
    await page.waitForSelector('#contentScrollPaginator', { timeout: 15000 });
    console.error('Content container found.');
} catch (e) {
    console.error('Container #contentScrollPaginator not found. Check page structure.');
    await browser.close();
    process.exit(1);
}

// Прокрутка страницы до полной загрузки товаров
let previousHeight;
let scrollAttempts = 0;
const maxScrollAttempts = 30;

while (scrollAttempts < maxScrollAttempts) {
    previousHeight = await page.evaluate('document.body.scrollHeight');
    await page.evaluate('window.scrollTo(0, document.body.scrollHeight)');
    await randomDelay(2000, 4000);
    const newHeight = await page.evaluate('document.body.scrollHeight');
    if (newHeight === previousHeight) {
        // Если высота не меняется, пробуем ещё раз с большей задержкой
        await randomDelay(4000, 6000);
        const finalHeight = await page.evaluate('document.body.scrollHeight');
        if (finalHeight === previousHeight) break;
    }
    scrollAttempts++;
}

console.error('Scrolling finished. Extracting data...');

// Теперь собираем данные. Используем ваш алгоритм, адаптированный под evaluate
const items = await page.evaluate(() => {
    const results = [];
    // Используем XPath как в вашем скрипте
    const xpath = '//div[@id="contentScrollPaginator"]//div[@data-index]//span[@class="tsBody500Medium"]';
    const evaluator = document.evaluate(xpath, document.body, null, XPathResult.ANY_TYPE, null);
    let element = evaluator.iterateNext();
    while (element) {
        const title = element.textContent.trim();
        // Ищем цену
        const parent1 = element.parentElement?.parentElement;
        if (parent1) {
            let prev1 = parent1.previousElementSibling;
            let price1 = prev1?.querySelector('span')?.textContent || '0';
            // Обработка особых случаев (как в вашем коде)
            if (price1.includes('Стало дешевле') || price1.startsWith('Осталось')) {
                prev1 = prev1?.previousElementSibling;
                price1 = prev1?.querySelector('span')?.textContent || '0';
            }
            // Очищаем цену от лишних символов
            price1 = price1.replace(/[^\d]/g, '');
            if (title && price1) {
                results.push(`${title}|${price1}`);
            }
        }
        element = evaluator.iterateNext();
    }
    return results;
});

await browser.close();

// Удаляем дубликаты (как в вашем скрипте через Set)
const uniqueItems = [...new Set(items)];

// Выводим результат в stdout (каждая строка — товар)
console.log(uniqueItems.join('\n'));
*/
