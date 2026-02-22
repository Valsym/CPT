# Запуск из виртуального окружения:
# Устанавливаем python3-venv
# apt install -y python3.12-venv
# Создаём виртуальное окружение
# python3 -m venv venv
# Активируем его
# source venv/bin/activate
# python node-scripts/ozon_parser.py "https://<ссылка на страницу магазина селлера на маркетплейсе>" /var/www/html/storage/app/result.txt

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json
import time
import random
import sys

def random_sleep(min_sec=2, max_sec=5):
    """Случайная задержка как у человека"""
    time.sleep(random.uniform(min_sec, max_sec))

# --- Настройки ---
url = sys.argv[1]  # Получаем URL из аргумента командной строки
cookies_file = 'ozon_cookies.json'  # Файл с куками (лежит в корне проекта)
output_file = sys.argv[2] if len(sys.argv) > 2 else 'mob-ozon-last.txt'

# 1. Запускаем браузер в "невидимом" режиме
print("🔄 Запуск браузера...")
options = uc.ChromeOptions()
options.add_argument('--headless')  # можно убрать, если хотите видеть браузер
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument(f'--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36')

driver = uc.Chrome(options=options)

try:
    # 2. Загружаем куки из файла
    print("🍪 Загрузка кук...")
    with open(cookies_file, 'r') as f:
        cookies = json.load(f)
    for cookie in cookies:
        # Убираем лишние поля, которые могут помешать
        if 'sameSite' in cookie and cookie['sameSite'] not in ['Strict', 'Lax', 'None']:
            del cookie['sameSite']
        try:
            driver.add_cookie(cookie)
        except Exception as e:
            print(f"  Пропущена кука: {e}")

    # 3. Переходим на страницу
    print(f"🌐 Переход на {url}...")
    driver.get(url)
    random_sleep(3, 6)

    # 4. Прокручиваем страницу до загрузки всех товаров
    print("⬇️ Прокрутка страницы...")
    last_height = driver.execute_script("return document.body.scrollHeight")
    scroll_attempts = 0
    while scroll_attempts < 15:  # Максимум 15 попыток
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        random_sleep(2, 4)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height
        scroll_attempts += 1

    # 5. Собираем данные (ваш XPath, адаптированный под Selenium)
    print("📦 Сбор данных...")
    # Ждём появления хотя бы одного товара
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//div[@data-widget='tileGridDesktop']//span[contains(@class, 'tsBody500Medium')]"))
    )

    # Находим все названия
    titles = driver.find_elements(By.XPATH, "//div[@data-widget='tileGridDesktop']//span[contains(@class, 'tsBody500Medium')]")
    results = []

    for title_elem in titles:
        try:
            title = title_elem.text.strip()
            # Ищем карточку товара, содержащую этот заголовок
            card = title_elem.find_element(By.XPATH, "./ancestor::div[@data-index]")
            # Ищем цену внутри карточки
            price_elem = card.find_element(By.XPATH, ".//span[contains(@class, 'price') or contains(@data-widget, 'webPrice')]")
            price = price_elem.text.replace('₽', '').replace(' ', '').replace('\u2009', '')
            if title and price:
                results.append(f"{title}|{price}")
        except Exception as e:
            print(f"  Ошибка при парсинге элемента: {e}")

    # Удаляем дубликаты
    unique_results = list(dict.fromkeys(results))

    # 6. Сохраняем в файл
    print(f"💾 Сохранение {len(unique_results)} товаров...")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(unique_results))

    print("✅ Готово!")

finally:
    driver.quit()
