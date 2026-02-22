# Запуск из виртуального окружения аналогично selenium_parser.py

from playwright.sync_api import sync_playwright
import json
import time
import random
import sys

def random_sleep(min_sec=2, max_sec=5):
    time.sleep(random.uniform(min_sec, max_sec))

url = sys.argv[1]
cookies_file = 'ozon_cookies.json'  # файл с куками в корне проекта
output_file = sys.argv[2] if len(sys.argv) > 2 else 'mob-ozon-last.txt'

with sync_playwright() as p:
    print("🔄 Запуск браузера...")
    browser = p.chromium.launch(
        headless=True,
        args=['--no-sandbox', '--disable-dev-shm-usage']
    )
    context = browser.new_context(
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
        viewport={'width': 1920, 'height': 1080}
    )

    # Загружаем куки
    print("🍪 Загрузка и очистка кук...")
    with open(cookies_file, 'r') as f:
        raw_cookies = json.load(f)

    # Приводим куки к формату, понятному Playwright
    cleaned_cookies = []
    for cookie in raw_cookies:
        clean = {}
        for key in ['name', 'value', 'domain', 'path', 'expires', 'httpOnly', 'secure', 'sameSite']:
            if key in cookie:
                if key == 'sameSite':
                    # Приводим к допустимому значению
                    if cookie['sameSite'] not in ['Strict', 'Lax', 'None']:
                        clean['sameSite'] = 'Lax'  # значение по умолчанию
                    else:
                        clean['sameSite'] = cookie['sameSite']
                elif key == 'expires':
                    # Playwright ожидает число (timestamp в секундах)
                    if isinstance(cookie['expires'], (int, float)):
                        clean['expires'] = int(cookie['expires'])
                    elif isinstance(cookie['expires'], str) and cookie['expires'].isdigit():
                        clean['expires'] = int(cookie['expires'])
                    # если не число, пропускаем поле
                else:
                    clean[key] = cookie[key]
        if clean:
            cleaned_cookies.append(clean)

    context.add_cookies(cleaned_cookies)

    page = context.new_page()

    print(f"🌐 Переход на {url}...")
    page.goto(url, wait_until='networkidle', timeout=60000)
    random_sleep(3, 6)

    # --- Отладка ---
    print(f"📄 Заголовок страницы: {page.title()}")
    # Выводим первые 500 символов HTML для анализа
    html = page.content()
    print("📄 Фрагмент HTML:", html[:500])
    # ----------------
#     # Сохраняем скриншот для отладки
#     page.screenshot(path='/tmp/ozon-debug.png')
#     print("📸 Скриншот сохранён в /tmp/ozon-debug.png")
#     # Печатаем заголовок страницы
#     page_title = page.title()
#     print(f"📄 Заголовок страницы: {page_title}")
#     if "ограничен" in page_title.lower() or "captcha" in page_title.lower():
#         print("⚠️ Обнаружена блокировка или капча. Куки, вероятно, устарели.")
#         # Здесь можно выйти или попробовать другой подход

    # Прокрутка до полной загрузки
    print("⬇️ Прокрутка страницы...")
    last_height = page.evaluate('document.body.scrollHeight')
    scroll_attempts = 0
    while scroll_attempts < 15:
        page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
        random_sleep(2, 4)
        new_height = page.evaluate('document.body.scrollHeight')
        if new_height == last_height:
            break
        last_height = new_height
        scroll_attempts += 1

    # Сбор данных
    print("📦 Сбор данных...")
    page.wait_for_selector('div[data-widget="tileGridDesktop"] span.tsBody500Medium', timeout=10000)
    titles = page.query_selector_all('div[data-widget="tileGridDesktop"] span.tsBody500Medium')

    results = []
    for title_elem in titles:
        try:
            title = title_elem.inner_text().strip()
            # Ищем карточку товара (общий родитель с data-index)
            card = title_elem.evaluate_handle('el => el.closest("[data-index]")').as_element()
            if card:
                price_elem = card.query_selector('span[class*="price"], span[data-widget*="webPrice"]')
                if price_elem:
                    price = price_elem.inner_text().replace('₽', '').replace(' ', '').replace('\u2009', '')
                    results.append(f"{title}|{price}")
        except Exception as e:
            print(f"  Ошибка при парсинге: {e}")

    # Убираем дубликаты
    unique_results = list(dict.fromkeys(results))

    # Сохраняем
    print(f"💾 Сохранение {len(unique_results)} товаров...")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(unique_results))

    browser.close()
    print("✅ Готово!")

# import undetected_chromedriver as uc
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# import json
# import time
# import random
# import sys
#
# def random_sleep(min_sec=2, max_sec=5):
#     time.sleep(random.uniform(min_sec, max_sec))
#
# url = sys.argv[1]
# cookies_file = 'ozon_cookies.json'  # должен лежать в корне проекта
# output_file = sys.argv[2] if len(sys.argv) > 2 else 'mob-ozon-last.txt'
#
# print("🔄 Запуск браузера...")
# options = uc.ChromeOptions()
# options.add_argument('--headless')
# options.add_argument('--no-sandbox')
# options.add_argument('--disable-dev-shm-usage')
# options.add_argument('--disable-gpu')
# options.add_argument('--disable-blink-features=AutomationControlled')
# options.add_argument(f'--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36')
#
# driver = uc.Chrome(options=options, driver_executable_path='/usr/local/bin/chromedriver')
# # Не указываем binary_location — undetected_chromedriver сам найдёт или скачает Chrome
# # driver = uc.Chrome(options=options)
#
# try:
#     print("🍪 Загрузка кук...")
#     with open(cookies_file, 'r') as f:
#         cookies = json.load(f)
#     for cookie in cookies:
#         if 'sameSite' in cookie and cookie['sameSite'] not in ['Strict', 'Lax', 'None']:
#             del cookie['sameSite']
#         try:
#             driver.add_cookie(cookie)
#         except Exception as e:
#             print(f"  Пропущена кука: {e}")
#
#     print(f"🌐 Переход на {url}...")
#     driver.get(url)
#     random_sleep(3, 6)
#
#     print("⬇️ Прокрутка страницы...")
#     last_height = driver.execute_script("return document.body.scrollHeight")
#     scroll_attempts = 0
#     while scroll_attempts < 15:
#         driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
#         random_sleep(2, 4)
#         new_height = driver.execute_script("return document.body.scrollHeight")
#         if new_height == last_height:
#             break
#         last_height = new_height
#         scroll_attempts += 1
#
#     print("📦 Сбор данных...")
#     WebDriverWait(driver, 10).until(
#         EC.presence_of_element_located((By.XPATH, "//div[@data-widget='tileGridDesktop']//span[contains(@class, 'tsBody500Medium')]"))
#     )
#
#     titles = driver.find_elements(By.XPATH, "//div[@data-widget='tileGridDesktop']//span[contains(@class, 'tsBody500Medium')]")
#     results = []
#
#     for title_elem in titles:
#         try:
#             title = title_elem.text.strip()
#             card = title_elem.find_element(By.XPATH, "./ancestor::div[@data-index]")
#             price_elem = card.find_element(By.XPATH, ".//span[contains(@class, 'price') or contains(@data-widget, 'webPrice')]")
#             price = price_elem.text.replace('₽', '').replace(' ', '').replace('\u2009', '')
#             if title and price:
#                 results.append(f"{title}|{price}")
#         except Exception as e:
#             print(f"  Ошибка при парсинге элемента: {e}")
#
#     unique_results = list(dict.fromkeys(results))
#
#     print(f"💾 Сохранение {len(unique_results)} товаров...")
#     with open(output_file, 'w', encoding='utf-8') as f:
#         f.write('\n'.join(unique_results))
#
#     print("✅ Готово!")
#
# finally:
#     driver.quit()



# import undetected_chromedriver as uc
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# import json
# import time
# import random
# import sys
#
# def random_sleep(min_sec=2, max_sec=5):
#     """Случайная задержка как у человека"""
#     time.sleep(random.uniform(min_sec, max_sec))
#
# # --- Настройки ---
# url = sys.argv[1]  # Получаем URL из аргумента командной строки
# cookies_file = 'ozon_cookies.json'  # Файл с куками (лежит в корне проекта)
# output_file = sys.argv[2] if len(sys.argv) > 2 else 'mob-ozon-last.txt'
#
# # 1. Запускаем браузер в "невидимом" режиме
# print("🔄 Запуск браузера...")
# options = uc.ChromeOptions()
# options.add_argument('--headless')  # можно убрать, если хотите видеть браузер
# options.add_argument('--no-sandbox')
# options.add_argument('--disable-dev-shm-usage')
# options.add_argument(f'--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36')
#
# driver = uc.Chrome(options=options)
#
# try:
#     # 2. Загружаем куки из файла
#     print("🍪 Загрузка кук...")
#     with open(cookies_file, 'r') as f:
#         cookies = json.load(f)
#     for cookie in cookies:
#         # Убираем лишние поля, которые могут помешать
#         if 'sameSite' in cookie and cookie['sameSite'] not in ['Strict', 'Lax', 'None']:
#             del cookie['sameSite']
#         try:
#             driver.add_cookie(cookie)
#         except Exception as e:
#             print(f"  Пропущена кука: {e}")
#
#     # 3. Переходим на страницу
#     print(f"🌐 Переход на {url}...")
#     driver.get(url)
#     random_sleep(3, 6)
#
#     # 4. Прокручиваем страницу до загрузки всех товаров
#     print("⬇️ Прокрутка страницы...")
#     last_height = driver.execute_script("return document.body.scrollHeight")
#     scroll_attempts = 0
#     while scroll_attempts < 15:  # Максимум 15 попыток
#         driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
#         random_sleep(2, 4)
#         new_height = driver.execute_script("return document.body.scrollHeight")
#         if new_height == last_height:
#             break
#         last_height = new_height
#         scroll_attempts += 1
#
#     # 5. Собираем данные (ваш XPath, адаптированный под Selenium)
#     print("📦 Сбор данных...")
#     # Ждём появления хотя бы одного товара
#     WebDriverWait(driver, 10).until(
#         EC.presence_of_element_located((By.XPATH, "//div[@data-widget='tileGridDesktop']//span[contains(@class, 'tsBody500Medium')]"))
#     )
#
#     # Находим все названия
#     titles = driver.find_elements(By.XPATH, "//div[@data-widget='tileGridDesktop']//span[contains(@class, 'tsBody500Medium')]")
#     results = []
#
#     for title_elem in titles:
#         try:
#             title = title_elem.text.strip()
#             # Ищем карточку товара, содержащую этот заголовок
#             card = title_elem.find_element(By.XPATH, "./ancestor::div[@data-index]")
#             # Ищем цену внутри карточки
#             price_elem = card.find_element(By.XPATH, ".//span[contains(@class, 'price') or contains(@data-widget, 'webPrice')]")
#             price = price_elem.text.replace('₽', '').replace(' ', '').replace('\u2009', '')
#             if title and price:
#                 results.append(f"{title}|{price}")
#         except Exception as e:
#             print(f"  Ошибка при парсинге элемента: {e}")
#
#     # Удаляем дубликаты
#     unique_results = list(dict.fromkeys(results))
#
#     # 6. Сохраняем в файл
#     print(f"💾 Сохранение {len(unique_results)} товаров...")
#     with open(output_file, 'w', encoding='utf-8') as f:
#         f.write('\n'.join(unique_results))
#
#     print("✅ Готово!")
#
# finally:
#     driver.quit()
