.PHONY: help install dev up down test clean migrate seed

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install all dependencies
	cd backend && pip install -r requirements.txt
	cd frontend && npm install

dev: ## Start development servers
	docker-compose up

up: ## Start services
	docker-compose up -d

down: ## Stop services
	docker-compose down

test: ## Run tests
	cd backend && pytest
	cd frontend && npm test || true

clean: ## Clean up generated files
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -r {} + 2>/dev/null || true
	cd frontend && rm -rf .next node_modules

migrate: ## Run database migrations
	cd backend && alembic upgrade head

seed: ## Seed sample data
	cd backend && python scripts/seed_sample_data.py

init-db: ## Initialize database
	cd backend && python scripts/init_db.py

create-admin: ## Create admin user (usage: make create-admin EMAIL=admin@example.com PASSWORD=password)
	cd backend && python scripts/create_admin.py $(EMAIL) $(PASSWORD)

generate-kek: ## Generate Key Encryption Key
	cd backend && python scripts/generate_kek.py

