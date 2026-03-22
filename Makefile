.PHONY: help dev stop build migrate test lint format clean logs

help:
	@echo "AI Interviewer Platform — Available Commands"
	@echo "--------------------------------------------"
	@echo "  make dev          Start all services (docker-compose up)"
	@echo "  make stop         Stop all services"
	@echo "  make build        Rebuild all Docker images"
	@echo "  make migrate      Run Alembic migrations"
	@echo "  make seed         Seed database with sample data"
	@echo "  make test         Run backend test suite"
	@echo "  make lint         Run ruff + mypy linters"
	@echo "  make format       Auto-format backend code (ruff format)"
	@echo "  make logs         Tail all service logs"
	@echo "  make clean        Remove all containers and volumes"

dev:
	docker-compose up -d postgres redis kafka zookeeper
	@echo "Waiting for infrastructure to be healthy..."
	@sleep 5
	docker-compose up -d

stop:
	docker-compose down

build:
	docker-compose build --no-cache

migrate:
	docker-compose exec backend alembic upgrade head

seed:
	docker-compose exec backend python -m app.scripts.seed_db

test:
	docker-compose exec backend pytest tests/ -v --tb=short --asyncio-mode=auto

lint:
	docker-compose exec backend ruff check app/
	docker-compose exec backend mypy app/ --ignore-missing-imports

format:
	docker-compose exec backend ruff format app/
	docker-compose exec backend ruff check app/ --fix

logs:
	docker-compose logs -f backend celery-scoring-worker celery-audio-worker celery-frame-worker celery-report-worker

clean:
	docker-compose down -v --remove-orphans
	docker system prune -f

# Local dev without Docker (requires local postgres/redis/kafka)
dev-local-backend:
	cd backend && uvicorn app.main:app --reload --port 8000

dev-local-frontend:
	cd frontend && npm run dev

dev-local-worker:
	cd backend && celery -A app.workers.celery_app worker --queues=answer_scoring,report_generation --concurrency=2 --loglevel=info
