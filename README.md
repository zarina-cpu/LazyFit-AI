# LazyFit AI

Фитнес-приложение для ленивых: каталог упражнений, недельный план, AI-импорт упражнений из ссылок, фото и видео, AI-тренер в чате, статистика.

## Архитектура

```
Браузер ──► Vercel (Next.js 15) ──► Render (FastAPI) ──► Supabase Postgres
   │              │  (прокси lib/fastapi.js,                  ▲
   │              │   X-Internal-Secret = AUTH_SECRET)        │
   │              └── Prisma ─────────────────────────────────┘
   │
   └── прямая загрузка медиа (signed upload URL) ──► Supabase Storage (бакет uploads)

FastAPI ──► Gemini (лёгкий SDK google-genai): разбор видео/фото, генерация кадров анимации
```

| Часть | Где живёт | Что делает |
| --- | --- | --- |
| Фронтенд `app/`, `components/`, `lib/` | Vercel | UI, NextAuth, чтение каталога и плана через Prisma, API-роуты-прокси |
| Бэкенд `backend/` | Render | Бизнес-логика, AI (Gemini), выдача подписанных ссылок на загрузку |
| База данных | Supabase Postgres | Одна база для Prisma (фронт) и SQLAlchemy (бэк) |
| Медиа | Supabase Storage, бакет `uploads` | Видео и фото упражнений, кадры анимации |

**Загрузка медиа.** Браузер просит у FastAPI подписанную ссылку (`POST /api/uploads/sign`, это маленький JSON) и грузит файл напрямую в бакет. На бэкенд уходит только публичный URL. Тяжёлые видео не проходят ни через Vercel (лимит тела запроса 4,5 МБ), ни через память Render (512 МБ). FastAPI стримит файл из бакета на диск и отдаёт его в Gemini Files API.

**Gemini.** Только `google-genai`, без opencv, moviepy и torch. Это держит образ в рамках 512 МБ на Render. Без `GEMINI_API_KEY` работает демо-режим.

## Локальный запуск

Нужны Node.js 20+ и Python 3.12.

1. Скопируйте `.env.example` в `.env` и заполните. Prisma не умеет переключать провайдер по окружению, поэтому и локально нужен Postgres: отдельный dev-проект Supabase или свой Postgres.
2. Установите зависимости и подготовьте базу:

```powershell
npm install
npm run setup
pip install -r backend/requirements.txt
```

`npm run setup` делает `prisma generate`, `prisma db push` и `seed`.

3. Запустите оба сервиса:

```powershell
npm run dev
```

```powershell
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Фронтенд: http://localhost:3000, бэкенд: http://127.0.0.1:8000 (`/health` для проверки).

Если `SUPABASE_URL` не задан, загрузки пишутся на диск в `public/uploads` (только для локальной разработки).

## Деплой

Порядок важен: сначала Supabase, затем Render, затем Vercel. Нужен один и тот же `AUTH_SECRET` на Render и Vercel, сгенерируйте длинную случайную строку.

### 1. Supabase

1. Создайте проект. Запомните пароль базы.
2. **Project Settings → Database → Connection string**, вкладка **Pooler**. Понадобятся две строки:
   - **Transaction pooler** (порт 6543) для `DATABASE_URL` на Vercel. Добавьте в конец `?pgbouncer=true&connection_limit=1`.
   - **Session pooler** (порт 5432) для `DIRECT_URL` и для `SQLALCHEMY_URL` на Render. Прямое подключение Supabase работает по IPv6, а Render ходит по IPv4, поэтому нужен именно pooler.
3. **Storage → New bucket**: имя `uploads`, **Public bucket** включён, лимит размера 50 MB, разрешённые типы `image/*, video/*`.
4. **Project Settings → API**: возьмите `Project URL`, `anon public` и `service_role` ключи.
5. Создайте таблицы и заполните каталог с вашего компьютера (в `.env` должны быть прод-строки):

```powershell
npm run db:push
npm run db:seed
```

### 2. Render (бэкенд)

1. **New → Blueprint**, выберите репозиторий. Render прочитает `render.yaml`.
2. Заполните переменные, помеченные как секреты: `SQLALCHEMY_URL`, `AUTH_SECRET`, `GEMINI_API_KEY`, `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `CORS_ORIGINS`.
3. После деплоя проверьте `https://<сервис>.onrender.com/health`, ответ `{"ok": true}`.

### 3. Vercel (фронтенд)

1. **Add New → Project**, импортируйте репозиторий (Framework: Next.js, команда сборки `npm run build` уже есть в `package.json`).
2. Добавьте переменные окружения (таблица ниже).
3. Когда Vercel выдаст адрес, вернитесь в Render и укажите его в `CORS_ORIGINS` (`https://<проект>.vercel.app`).

## Переменные окружения

| Переменная | Vercel | Render | Описание |
| --- | :-: | :-: | --- |
| `DATABASE_URL` | да | | Supabase transaction pooler (6543) для Prisma |
| `DIRECT_URL` | да | | Supabase session pooler (5432) для миграций |
| `SQLALCHEMY_URL` | | да | Supabase session pooler (5432), формат `postgresql://...` |
| `AUTH_SECRET` | да | да | **Одинаковый** на обоих сервисах |
| `AUTH_URL` | да | | Адрес фронтенда, `https://<проект>.vercel.app` |
| `AUTH_TRUST_HOST` | да | | `true` |
| `AUTH_GOOGLE_ID`, `AUTH_GOOGLE_SECRET` | опц. | | Вход через Google |
| `FASTAPI_URL` | да | | `https://<сервис>.onrender.com` |
| `NEXT_PUBLIC_APP_URL` | да | | Адрес фронтенда |
| `NEXT_PUBLIC_SUPABASE_URL` | да | | Project URL |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | да | | Публичный anon-ключ |
| `SUPABASE_URL` | | да | Project URL |
| `SUPABASE_SERVICE_ROLE_KEY` | | да | **Секрет.** Только на Render, не в `NEXT_PUBLIC_*` |
| `SUPABASE_BUCKET` | | да | `uploads` |
| `MAX_UPLOAD_MB` | | да | Лимит файла, по умолчанию 50 |
| `GEMINI_API_KEY` | | да | Без ключа работает демо-режим |
| `CORS_ORIGINS` | | да | Адреса фронтенда через запятую |

## Ограничения

- Free-план Render засыпает без трафика, первый запрос после паузы идёт около 50 секунд.
- При `ENVIRONMENT=production` бэкенд не стартует, если `AUTH_SECRET` не задан, равен значению по умолчанию или короче 32 символов.
- Файл упражнения не больше 50 МБ (лимит Free-плана Supabase Storage).
- Генерация кадров анимации идёт в фоне: у нового упражнения они появляются через несколько секунд после импорта.
- Каталог `public/exercise-demos` лежит в репозитории и отдаётся Vercel как статика.

## Структура

```
app/            страницы и API-роуты Next.js
components/     React-компоненты
lib/            Prisma, прокси к FastAPI, клиент Supabase
prisma/         схема и seed
backend/app/    FastAPI: routers/, services/ (ai, gemini, storage), models.py
render.yaml     Render Blueprint
```
