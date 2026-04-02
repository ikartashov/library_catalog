.PHONY: help install dev db-up db-down migrate test lint format typecheck

help:
	@echo "Available commands:"
	@echo "  make install      - Install dependencies"
	@echo "  make dev          - Run development server"
	@echo "  make db-up        - Start PostgreSQL"
	@echo "  make db-down      - Stop PostgreSQL"
	@echo "  make migrate      - Apply migrations"
	@echo "  make test         - Run tests"
	@echo "  make lint         - Run linter"
	@echo "  make format       - Format code"
	@echo "  make typecheck    - Run type checking"

install:
	poetry install

dev:
	poetry run python -m uvicorn main:app --reload

db-up:
	docker-compose up -d

db-down:
	docker-compose down

migrate:
	poetry run alembic upgrade head

test:
	poetry run pytest -v

lint:
	poetry run ruff check src/

format:
	poetry run black src/
	poetry run ruff check src/ --fix

typecheck:
	cd src && poetry run mypy --explicit-package-bases .
	poetry run pyright src/