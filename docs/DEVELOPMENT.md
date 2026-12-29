# Руководство разработчика

## Локальный запуск

1. Скопируйте `.env.example` в `.env` и задайте уникальный пароль PostgreSQL.
2. Запустите `docker compose up --build`.
3. API доступен на `http://localhost:8000`, Swagger — `/docs`, веб-клиент — `http://localhost:8080`.
4. При старте API выполняется `alembic upgrade head`. Миграции — единственный штатный способ изменения схемы.

## Backend без Docker

Из каталога `backend`:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL='postgresql+psycopg://allsource:password@localhost:5432/allsource'
alembic upgrade head
uvicorn app.main:app --reload
pytest
```

## Модель данных

- `organizations` — контуры владения данными (задел для многопользовательской изоляции).
- `sources` — каталог открытых, документальных, публичных и разрешённых архивных источников.
- `claims` — утверждения со ссылкой на первичный источник и статусом проверки.
- `audit_events` — журнал действий над объектами.

## Текущие ограничения перед production

API пока не имеет OIDC-аутентификации и полноценной авторизации по организациям. Поэтому не публикуйте его в недоверенной сети и не используйте для конфиденциальных данных. Следующий обязательный этап — подключение провайдера идентификации, tenant-scoping на каждом запросе, управление ролями, rate limiting, резервное копирование и проверка восстановления.
