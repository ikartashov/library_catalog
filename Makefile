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
	python -m uvicorn main:app --reload

db-up:
	docker-compose up -d

db-down:
	docker-compose down

migrate:
	alembic upgrade head

test:
	pytest -v

lint:
	ruff check src/

format:
	black src/
	ruff check src/ --fix

typecheck:
	mypy src/
	pyright src/