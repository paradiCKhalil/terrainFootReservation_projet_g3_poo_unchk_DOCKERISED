.PHONY: help install install-dev run start-dev test lint format security clean docker-build docker-up docker-down logs

help:
	@echo "🏟️  SenStade Football Reservation Platform - Commands"
	@echo ""
	@echo "🚀 Getting Started:"
	@echo "  make install          - Install production dependencies"
	@echo "  make install-dev      - Install dev dependencies and setup environment"
	@echo "  make run              - Run application locally (development)"
	@echo ""
	@echo "🧪 Testing & Quality:"
	@echo "  make test             - Run all tests with pytest"
	@echo "  make test-cov         - Run tests with coverage report"
	@echo "  make test-fast        - Run tests without slow tests"
	@echo "  make test-unit        - Run unit tests only"
	@echo "  make test-integration - Run integration tests only"
	@echo "  make lint             - Run all linters (flake8, mypy)"
	@echo "  make format           - Format code (black, isort)"
	@echo "  make security         - Run security scans (bandit, safety)"
	@echo "  make quality          - Run all quality checks"
	@echo ""
	@echo "🐳 Docker:"
	@echo "  make docker-build     - Build Docker image"
	@echo "  make docker-up        - Start Docker containers"
	@echo "  make docker-down      - Stop Docker containers"
	@echo "  make docker-logs      - View Docker logs"
	@echo "  make docker-test      - Run tests in Docker"
	@echo ""
	@echo "🧹 Maintenance:"
	@echo "  make clean            - Clean all cache and build files"
	@echo "  make clean-db         - Remove test database"
	@echo "  make reset            - Full reset (clean + remove venv)"
	@echo ""

install:
	pip install --upgrade pip
	pip install -r requirements.txt

install-dev:
	bash dev-setup.sh

run:
	python3 -m uvicorn App.www.senstade:app --reload --host 0.0.0.0 --port 8000

start-dev:
	source venv/bin/activate && python -m uvicorn App.www.senstade:app --reload --host 0.0.0.0 --port 8000

test:
	pytest tests/ -v

test-cov:
	pytest tests/ -v --cov=App --cov-report=html --cov-report=term
	@echo "📊 Coverage report generated in htmlcov/index.html"

test-fast:
	pytest tests/ -v -m "not slow"

test-unit:
	pytest tests/ -v -m "unit"

test-integration:
	pytest tests/ -v -m "integration"

lint:
	flake8 App --max-line-length=120 --extend-ignore=E203,W503
	mypy App --ignore-missing-imports

format:
	black App/
	isort App/ --profile black

security:
	@echo "🔒 Running Bandit security scan..."
	bandit -r App -v
	@echo ""
	@echo "🔒 Running Safety dependency check..."
	safety check

quality: lint format security

docker-build:
	docker-compose build

docker-up:
	bash start.sh

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-test:
	docker-compose up -d
	sleep 5
	docker-compose exec -T app bash -c "pytest tests/ -v"
	docker-compose down

pre-commit-install:
	pip install pre-commit
	pre-commit install
	pre-commit run --all-files

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache .mypy_cache .coverage htmlcov build dist *.egg-info

clean-db:
	mysql -u root -p -e "DROP DATABASE IF EXISTS senstade_test;"

reset: clean
	rm -rf venv/

migrate:
	python -c "from App.www.database import init_db; init_db()"

docs:
	@echo "📖 API Documentation available at: http://localhost:8000/docs"
	@echo "📖 Alternative UI at: http://localhost:8000/redoc"

requirements-freeze:
	pip freeze > requirements.txt

requirements-upgrade:
	pip install --upgrade pip-tools
	pip-compile requirements.in -o requirements.txt

.PHONY: help install install-dev run start-dev test test-cov test-fast test-unit test-integration lint format security quality docker-build docker-up docker-down docker-logs docker-test pre-commit-install clean clean-db reset migrate docs requirements-freeze requirements-upgrade
