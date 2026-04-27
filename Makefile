# ─── AI Talent Intelligence System ───────────────────────────────────────
# Developer shortcuts for common operations
# Usage: make <target>
# ─────────────────────────────────────────────────────────────────────────

.PHONY: help up down build logs test lint clean status

# ── Default target ──────────────────────────────────────────────────────
help: ## Show this help message
	@echo.
	@echo   AI Talent Intelligence System
	@echo   ─────────────────────────────
	@echo.
	@echo   make up        Start all services
	@echo   make down      Stop all services
	@echo   make build     Rebuild and start
	@echo   make logs      Follow backend logs
	@echo   make test      Run test suite
	@echo   make lint      Run linter
	@echo   make status    Show container status
	@echo   make clean     Remove containers and volumes
	@echo.

# ── Docker ──────────────────────────────────────────────────────────────
up: ## Start all services in detached mode
	docker compose up -d

down: ## Stop all services
	docker compose down

build: ## Rebuild images and start
	docker compose up --build -d

logs: ## Follow backend logs
	docker compose logs -f backend

status: ## Show running containers
	docker compose ps

clean: ## Remove containers, volumes, and images
	docker compose down -v --rmi local

# ── Testing ─────────────────────────────────────────────────────────────
test: ## Run pytest test suite
	python -m pytest tests/ -v --tb=short

# ── Code Quality ────────────────────────────────────────────────────────
lint: ## Run ruff linter
	python -m ruff check backend/ tests/
