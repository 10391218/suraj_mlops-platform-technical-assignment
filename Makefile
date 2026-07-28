.PHONY: help install install-backend install-frontend test test-backend test-frontend run run-backend run-frontend build clean docker-build docker-up docker-down lint format

help:
	@echo "Available commands:"
	@echo "  make install              - Install all dependencies"
	@echo "  make install-backend      - Install backend dependencies"
	@echo "  make install-frontend     - Install frontend dependencies"
	@echo "  make test                 - Run all tests"
	@echo "  make test-backend         - Run backend tests"
	@echo "  make test-frontend        - Run frontend tests"
	@echo "  make run                  - Run both backend and frontend"
	@echo "  make run-backend          - Run backend only"
	@echo "  make run-frontend         - Run frontend only"
	@echo "  make build                - Build for production"
	@echo "  make lint                 - Run linters"
	@echo "  make format               - Format code"
	@echo "  make docker-build         - Build Docker images"
	@echo "  make docker-up            - Start Docker containers"
	@echo "  make docker-down          - Stop Docker containers"
	@echo "  make clean                - Clean build artifacts"

install: install-backend install-frontend

install-backend:
	cd backend && pip install -r requirements.txt

install-frontend:
	cd frontend && npm install

test: test-backend test-frontend

test-backend:
	cd backend && pytest tests/ -v --cov=app --cov-report=html

test-frontend:
	cd frontend && npm run test

run: run-backend run-frontend

run-backend:
	cd backend && python main.py

run-frontend:
	cd frontend && npm start

build:
	cd frontend && npm run build

lint:
	cd backend && pylint app/ || true
	cd frontend && npm run lint || true

format:
	cd backend && black app/ tests/ || true
	cd backend && isort app/ tests/ || true

docker-build:
	docker compose build

docker-up:
	docker compose up -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f

clean:
	rm -rf backend/__pycache__
	rm -rf backend/.pytest_cache
	rm -rf backend/htmlcov
	rm -rf backend/*.db
	rm -rf frontend/dist
	rm -rf frontend/node_modules
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
