# VK Micro Habits Bot — «Мелкодел»

VK-бот для маленьких ежедневных дел: регистрация, ежедневная рассылка, кнопка «✅ Сделано!», streak, 1 жизнь в неделю, статистика, лидерборд, уровни, монеты, ачивки, категории, сложность, вечерние напоминания и деплой на Render через GitHub.

## Что исправлено в этой сборке

- Убран платный Render Postgres из `render.yaml`, поэтому Blueprint больше не должен просить карту.
- Убран Render cron service из бесплатного `render.yaml`, потому что cron — отдельный платный тип сервиса.
- Убран `preDeployCommand`, который не работает на free tier.
- Зафиксирован Python `3.11.9` через `.python-version`, `runtime.txt` и `PYTHON_VERSION`, чтобы Render не ставил Python 3.14 и не ломал `pydantic-core`.
- Включён внутренний scheduler (`ENABLE_INTERNAL_SCHEDULER=true`) для рассылок внутри web-сервиса.
- Добавлен ручной cron endpoint: `/cron/run?token=CRON_SECRET`, чтобы можно было подключить внешний бесплатный пингер.

## Важное про бесплатный Render

Бесплатный вариант в `render.yaml` использует SQLite-файл `bot.sqlite3` внутри web-сервиса. Это подходит для теста и запуска без карты. Для настоящего продакшена лучше подключить PostgreSQL: Render Postgres, Neon, Supabase или другой внешний Postgres и указать `DATABASE_URL`.

На бесплатном Render web-сервис может засыпать, поэтому ежедневные рассылки могут приходить не идеально по минутам. Чтобы улучшить стабильность бесплатно, подключи внешний cron-пингер на URL:

```text
https://YOUR_RENDER_SERVICE.onrender.com/cron/run?token=YOUR_CRON_SECRET
```

## Структура

```text
app/
  main.py          # FastAPI app + VK webhook
  bot_logic.py     # логика бота
  jobs.py          # ежедневные рассылки и напоминания
  scheduler.py     # внутренний scheduler
  models.py        # SQLAlchemy модели
  seed.py          # задания и ачивки
  content.py       # тексты, задания, категории
  keyboards.py     # VK keyboard JSON
  vk_client.py     # VK API wrapper
  cli.py           # init-db / run-due
render.yaml        # бесплатный Render Blueprint
render.production.yaml # платный вариант с Render Postgres + cron
requirements.txt
.env.example
.python-version
runtime.txt
```

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python -m app.cli init-db
uvicorn app.main:app --host 0.0.0.0 --port 10000 --reload
```

Для локального VK webhook нужен публичный HTTPS URL. Можно использовать ngrok/cloudflared и указать в VK:

```text
https://YOUR_PUBLIC_URL/vk/callback
```

## Переменные окружения

Обязательные для работы VK-бота:

```env
VK_GROUP_TOKEN=...
VK_CONFIRMATION_TOKEN=...
VK_SECRET=...
VK_GROUP_ID=123456789
```

Опциональные:

```env
DATABASE_URL=sqlite:///./bot.sqlite3
BOT_NAME=Мелкодел
VK_API_VERSION=5.199
DEFAULT_TIMEZONE=Europe/Moscow
DEFAULT_DAILY_TIME=09:00
DEFAULT_REMINDER_TIME=20:00
ENABLE_INTERNAL_SCHEDULER=true
ADMIN_TOKEN=...
CRON_SECRET=...
PUBLIC_BASE_URL=https://your-service.onrender.com
PYTHON_VERSION=3.11.9
```

## Где взять VK-переменные

### `VK_GROUP_TOKEN`

VK → твоё сообщество → Управление → Работа с API → Ключи доступа → Создать ключ. Нужны права на сообщения.

### `VK_CONFIRMATION_TOKEN`

VK → Управление → Работа с API → Callback API → строка подтверждения сервера. Её VK показывает при добавлении сервера.

### `VK_SECRET`

Придумываешь сам и вставляешь одинаково в Render и в VK Callback API.

Пример:

```text
vkbot_7fK92mQpL4xZs18TnR6yAaD3wE9hBc
```

### `VK_GROUP_ID`

Если ссылка сообщества выглядит так:

```text
vk.com/club123456789
```

то:

```env
VK_GROUP_ID=123456789
```

## Деплой на Render через GitHub, бесплатно

1. Залей проект в GitHub.
2. В Render выбери **New → Blueprint**.
3. Выбери репозиторий.
4. Render прочитает `render.yaml` и создаст только бесплатный web service.
5. Вставь обязательные env-переменные:
   - `VK_GROUP_TOKEN`
   - `VK_CONFIRMATION_TOKEN`
   - `VK_SECRET`
   - `VK_GROUP_ID`
6. После деплоя возьми адрес сервиса, например:

```text
https://vk-micro-habits-bot.onrender.com
```

7. В VK Callback API укажи URL:

```text
https://vk-micro-habits-bot.onrender.com/vk/callback
```

8. Включи события:
   - `message_new`
   - `message_event`

## Проверка после деплоя

Открой:

```text
https://YOUR_RENDER_SERVICE.onrender.com/healthz
```

Должен быть ответ:

```json
{"status":"ok"}
```

Потом напиши в сообщения группы:

```text
начать
```

## Ручной/внешний запуск рассылок

Через POST с header:

```bash
curl -X POST https://YOUR_RENDER_SERVICE.onrender.com/internal/run-due \
  -H "X-Cron-Secret: YOUR_CRON_SECRET"
```

Или через GET, удобно для внешних cron-сервисов:

```text
https://YOUR_RENDER_SERVICE.onrender.com/cron/run?token=YOUR_CRON_SECRET
```

`YOUR_CRON_SECRET` можно посмотреть или задать в Render → Environment.

## Админ-статистика

```text
https://YOUR_RENDER_SERVICE.onrender.com/admin/stats?token=YOUR_ADMIN_TOKEN
```

## Команды пользователя в VK

```text
начать
статистика
лидерборд
задание
настройки
неделя
помощь
сделано
08:30
```

## Продакшен-вариант

В проекте есть `render.production.yaml`. Он оставлен как пример для нормального продакшена с PostgreSQL и cron job. Для бесплатного запуска его использовать не надо.

## Тесты

```bash
pytest -q
```
