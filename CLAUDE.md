# LazyFit AI

Фитнес-приложение: Next.js 15 (фронтенд, `app/`) + FastAPI (`backend/app`), Supabase Postgres (Prisma на фронте, SQLAlchemy на бэке), медиа в Supabase Storage. Деплой: Vercel (фронт) + Render (бэк) + Supabase, подробности в [README.md](README.md).

Запуск:

- фронтенд: `npm run dev` (http://localhost:3000)
- бэкенд: `cd backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`

## MCP-сервер

Для работы с GitHub используется официальный сервер `@modelcontextprotocol/server-github`.

- **Запуск:** через `npx` (`npx -y @modelcontextprotocol/server-github`)
- **Транспорт:** stdio
- **Токен доступа:** переменная `GITHUB_ACCESS_TOKEN` в файле `.env` в корне проекта (в git не попадает). Лаунчер `scripts/github-mcp.mjs` читает её и передаёт серверу как `GITHUB_PERSONAL_ACCESS_TOKEN`.
- **Конфигурация:** `.mcp.json` запускает `node scripts/github-mcp.mjs`.

### Рутина для автоматизации (одна команда)

1. **Проверка структуры репозитория и коммитов** — просмотр дерева файлов и последних коммитов, поиск отклонений от ожидаемой структуры.
2. **Поиск дубликатов в Issues** — перед созданием задачи искать похожие открытые и закрытые Issues по ключевым словам.
3. **Автосоздание новых задач** — если дубликата нет, создать Issue с описанием и лейблами.

Репозиторий: https://github.com/zarina-cpu/LazyFit-AI
