.PHONY: install install-dev test lint format type-check run docker-build docker-run clean help

# Variables
PYTHON := python3
PIP := pip
PYTEST := pytest
RUFF := ruff
MYPY := mypy
UVICORN := uvicorn

# Default target
.DEFAULT_GOAL := help

help: ## Show this help message
	@echo "Usage: make [target]"
	@echo ""
	@echo "Targets:"
	@awk 'BEGIN {FS = ":.*##"; } /^[a-zA-Z_-]+:.*?##/ { printf "  %-20s %s\n", $$1, $$2 }' $(MAKEFILE_LIST)

install: ## Install production dependencies
	$(PIP) install -r requirements.txt

install-dev: ## Install development dependencies
	$(PIP) install -r requirements-dev.txt
	pre-commit install

test: ## Run tests with coverage
	$(PYTEST) tests/ -v --cov=. --cov-report=term-missing --cov-report=html

test-unit: ## Run unit tests only
	$(PYTEST) tests/unit/ -v

test-integration: ## Run integration tests only
	$(PYTEST) tests/integration/ -v

lint: ## Run linter (ruff)
	$(RUFF) check .

lint-fix: ## Fix linting issues automatically
	$(RUFF) check . --fix

format: ## Format code with ruff
	$(RUFF) format .

format-check: ## Check code formatting
	$(RUFF) format . --check

type-check: ## Run type checker (mypy)
	$(MYPY) . --ignore-missing-imports

check: lint type-check ## Run all checks (lint + type)

run: ## Run the development server
	$(UVICORN) api.main:app --reload --host 0.0.0.0 --port 8000

run-prod: ## Run the production server
	$(UVICORN) api.main:app --host 0.0.0.0 --port 8000 --workers 4

docker-build: ## Build Docker image
	docker build -t voice-agent:latest .

docker-run: ## Run Docker container
	docker run -p 8000:8000 --env-file .env voice-agent:latest

docker-compose-up: ## Start services with docker-compose
	docker-compose up -d

docker-compose-down: ## Stop services
	docker-compose down

clean: ## Clean up generated files
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name ".coverage" -delete
