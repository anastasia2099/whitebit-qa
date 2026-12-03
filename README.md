# WhiteBIT QA · Public API

Автотести на Python і pytest для публічного API WhiteBIT v4. Запуск виконує запити до чинного API, доступного без акаунта й API-ключа. Для перевірок із конкретним ринком використовується ліквідна пара `BTC_USDT`. Ручні кейси торгівлі та матриця типів ордерів наведені в окремому файлі `WhiteBIT-QA-test-cases.xlsx`.

## Запуск

Потрібні Python 3.10+ та доступ до інтернету. З каталогу проєкту виконайте:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -v -rs
```

Для перевірок без live WebSocket виконайте `.venv/bin/python -m pytest -q -m 'not websocket'`. У PyCharm відкрийте каталог проєкту й оберіть `.venv/bin/python` як інтерпретатор.

## Структура проєкту

| Файл або каталог | Відповідальність |
| --- | --- |
| `pyproject.toml` | Налаштування pytest, виведення кроків у консоль і маркер live WebSocket. |
| `conftest.py` | Підключає фікстури фреймворку до pytest і вмикає детальні повідомлення для його перевірок. |
| `framework/settings.py` | Адреси REST і WebSocket, тайм-аути та спільні сценарні дані. |
| `framework/fixtures.py` | HTTP-сесії, локальний стакан, тестові дані та запис кроків у лог. |
| `framework/whitebit/` | REST-клієнт, WebSocket-клієнт і локальна модель стакана. |
| `framework/checks.py`, `response_checks.py`, `market_data_checks.py` | Порівняння значень, схеми та спільні перевірки відповідей. |
| `framework/depth_comparison.py` | Зіставлення знімків стакана з REST і WebSocket. |
| `tests/test_markets.py`, `test_ticker.py`, `test_order_book.py`, `test_recent_trades.py` | REST-перевірки, згруповані за призначенням API. |
| `tests/test_websocket_depth.py` | Live-порівняння стакана з REST. |
| `tests/test_local_order_book.py` | Локальна перевірка моделі стакана без підключення до мережі. |

Назви тестів описують очікувану поведінку. Параметризовані сценарії мають окремі назви у звіті pytest, наприклад `zero-uses-default-depth` і `sell-only`. Для перегляду списку без запуску використовуйте `.venv/bin/python -m pytest --collect-only -q`.

Фікстура `checks` приймає опис очікуваного результату разом із перевіркою. Для порівнянь використовуйте `checks.deep_equal(actual, expected, message)` або `checks.less_than(actual, limit, message)`. Кілька пов’язаних тверджень можна об’єднати під `with checks.expect(message):`. Опис з’являється в лозі перед перевіркою, а в разі помилки pytest показує його разом із фактичними значеннями.

Кожен тест отримує власну HTTP-сесію або екземпляр локального стакана, якщо він йому потрібен.

## Покриття

| API | Перевірки |
| --- | --- |
| [GET /markets](https://docs.whitebit.com/api-reference/market-data/market-info) | Обов’язкові поля й типи, точність у вигляді цілих чисел у рядках, унікальні назви ринків, присутність і конфігурація `BTC_USDT`. |
| [GET /ticker](https://docs.whitebit.com/api-reference/market-data/market-activity) | Типи задокументованих полів, повна форма відповіді для `BTC_USDT`, числові значення ціни, обсягу та зміни. |
| [GET /orderbook/{market}](https://docs.whitebit.com/api-reference/market-data/orderbook) | Схема знімка, `best bid < best ask`, сортування, унікальність цін, додатні обсяги, `limit` зі значеннями 1, 10, 100, 0 і без параметра. Невідомий ринок і нецілочисельний `limit` повертають HTTP 422. |
| [GET /trades/{market}](https://docs.whitebit.com/api-reference/market-data/recent-trades) | Схема, до 100 угод, унікальні ID, фільтри `buy` і `sell`. Невідомий ринок і непідтримуваний напрям повертають HTTP 422. |
| [WebSocket Depth](https://docs.whitebit.com/websocket/market-streams/depth) | Повний знімок, оновлення й видалення рівнів, відновлення після розриву послідовності, локальні топ-10 рівнів і звіряння з REST. |

Ціни й обсяги порівнюються через `Decimal`. Тест глибини очікує повну кількість рівнів для ліквідного `BTC_USDT`. Під час пробних запитів `limit=101` повертав 100 рівнів, а `limit=-1` — порожні сторони з HTTP 200. Обидва значення поза задокументованим діапазоном, тому контрактні тести не закріплюють таку поведінку.

REST і WebSocket зчитують стакан у різні моменти. Live-тест шукає точний збіг ціни й обсягу кожного рівня в обмеженому часовому вікні. Стабільна розбіжність дає помилку. Якщо під час усіх спроб книга змінювалася й зіставного знімка не було, pytest показує пропуск із причиною.

## Результат перевірки

2 грудня 2026 року, Python 3.12. Під час контрольного запуску пройшли всі 16 перевірок: 14 REST, 1 live WebSocket і 1 локальна перевірка моделі стакана. Ручні кейси підготовлено для контрольованого торгового середовища.
