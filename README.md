# Library Catalog API

REST API для управления библиотечным каталогом книг.

## Технологический стек

- **FastAPI** — современный веб-фреймворк
- **PostgreSQL** — база данных
- **SQLAlchemy 2.0** — ORM
- **Pydantic** — валидация данных
- **Alembic** — миграции БД
- **Docker** — контейнеризация

## Структура проекта
```
src/library_catalog/
├── api/          # API Layer (endpoints, schemas, DI)
├── core/         # Core (config, database, exceptions)
├── data/         # Data Layer (models, repositories)
├── domain/       # Domain Layer (services, exceptions, mappers)
└── external/     # External clients (Open Library API)
```

## Запуск
```bash
# 1. Установить зависимости
poetry install

# 2. Запустить БД
docker-compose up -d

# 3. Применить миграции
alembic upgrade head

# 4. Запустить приложение
python -m uvicorn main:app --reload
```

## API документация

http://localhost:8000/docs (Swagger UI)
http://localhost:8000/redoc (ReDoc)

## Эндпоинты

### Книги
- `GET /api/v1/books` — Список книг (с пагинацией и фильтрацией)
- `POST /api/v1/books` — Создать книгу
- `GET /api/v1/books/{book_id}` — Получить книгу
- `PATCH /api/v1/books/{book_id}` — Обновить книгу
- `DELETE /api/v1/books/{book_id}` — Удалить книгу

### Здоровье
- `GET /api/v1/health` — Health check

## Архитектура

Приложение следует многослойной архитектуре:

1. **API Layer** — HTTP endpoints, валидация, DI
2. **Domain Layer** — бизнес-логика, сервисы, exceptions
3. **Data Layer** — CRUD операции, репозитории
4. **Database** — PostgreSQL

