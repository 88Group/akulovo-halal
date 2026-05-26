# Yandex Business Point Automation

Этот репозиторий содержит сайт фермы живого скота Халяль в Акулово и локальные скрипты для подготовки карточки организации в Яндекс Бизнесе.

## Что делает проект

Проект готовит карточку организации и помогает полуавтоматически заполнить форму Яндекс Бизнеса.

Скрипты:

- читают `data/points.csv`;
- проверяют обязательные поля, телефон и адрес;
- создают JSON карточки;
- создают инструкцию оператору;
- создают тексты для WhatsApp и Telegram;
- создают ссылки для ручной проверки в Яндекс.Картах;
- открывают браузер и помогают заполнить форму Яндекс Бизнеса.

## Что проект не делает

- не обходит капчу;
- не взламывает авторизацию;
- не использует внутренние API;
- не отправляет заявку без человека;
- не создаёт фейковые карточки;
- не хранит логин и пароль в коде.

## Установка

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
playwright install chromium
```

## Настройка

Скопировать `.env.example` в `.env`.

```bash
copy .env.example .env
```

Файл `.env` не должен попадать в Git. Рекомендуемый способ работы с Яндексом: использовать уже авторизованный профиль браузера через `CHROME_USER_DATA_DIR`.

## Подготовка данных

Заполнить `data/points.csv`.

Обязательные поля:

- `name`
- `city`
- `address`
- `phone`
- `category`
- `work_hours`
- `description`

Телефон должен начинаться с `+7` и содержать 11 цифр. Пример: `+7 999 123-45-67`.

Адрес должен быть реальным адресом точки, куда клиент может приехать. Нельзя указывать только `Кубинка`, `по звонку`, `около рынка` или другой абстрактный адрес.

## Проверка CSV

```bash
python scripts/validate_card.py
```

## Генерация карточки

```bash
python scripts/generate_card.py
```

Выходные файлы:

- `output/yandex_business_card.json`
- `output/operator_instruction.md`
- `output/whatsapp_post.txt`
- `output/telegram_post.txt`

Для сохранения JSON по всем строкам CSV:

```bash
python scripts/generate_card.py --all
```

## Геокодирование

```bash
python scripts/geocode.py
```

Если `YANDEX_GEOCODER_API_KEY` не указан, скрипт не падает и сохраняет `output/geocoded_card.json` со статусом `skipped_no_api_key`.

Используется только официальный API-ключ Яндекс Геокодера.

## Создание ссылок проверки

```bash
python scripts/create_search_links.py
```

Файл `output/search_links.md` содержит ссылки для проверки в Яндекс.Картах:

- по названию;
- по адресу;
- по телефону;
- по запросу `бараны Кубинка`;
- по запросу `бараны для Курбана Кубинка`.

## Полуавтоматическое заполнение Яндекс Бизнеса

```bash
python scripts/browser_fill_yandex_business.py
```

Скрипт:

1. открывает `https://business.yandex.ru/`;
2. использует существующий профиль Chrome / Chromium, если указан `CHROME_USER_DATA_DIR`;
3. даёт войти в Яндекс ID вручную;
4. пытается заполнить поля карточки;
5. сохраняет отладочные артефакты, если поле не найдено;
6. всегда останавливается перед финальной отправкой.

Финальную заявку нужно проверить и отправить вручную.

## Логи и ошибки браузера

Лог:

```text
logs/browser_fill.log
```

Если поле в интерфейсе Яндекса не найдено:

```text
logs/fill_error_screenshot.png
logs/fill_error_page.html
```

## Команды для запуска

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
playwright install chromium

copy .env.example .env

python scripts/validate_card.py
python scripts/generate_card.py
python scripts/geocode.py
python scripts/create_search_links.py
python scripts/browser_fill_yandex_business.py
```

## Проверка после модерации

Открыть `output/search_links.md` и проверить появление точки в Яндекс.Картах.

Перед отправкой оператор должен проверить:

- название без ошибок;
- адрес точный;
- точка на карте стоит правильно;
- телефон рабочий;
- категория выбрана максимально близкая;
- описание не вводит клиента в заблуждение;
- фото реальные;
- график соответствует реальности;
- сезонность указана честно.
