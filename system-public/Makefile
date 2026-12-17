# Jengo Business Public System - Makefile

.PHONY: help install test lint format clean docker-build docker-run demo docs

help:
	@echo "Jengo Business Public System - Available Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install          Install dependencies"
	@echo "  make install-dev      Install with dev dependencies"
	@echo ""
	@echo "Testing:"
	@echo "  make test             Run tests"
	@echo "  make test-cov         Run tests with coverage"
	@echo "  make test-watch       Run tests in watch mode"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint             Run linters (flake8, pylint)"
	@echo "  make format           Format code (black)"
	@echo "  make type-check       Run type checker (mypy)"
	@echo "  make check-all        Run all checks (lint + format + type)"
	@echo ""
	@echo "Demos:"
	@echo "  make demo-constitutional   Run Constitutional AI demo"
	@echo "  make demo-policy           Run Policy Engine demo"
	@echo "  make demo-agents           Run Agent Orchestrator demo"
	@echo "  make demo-all              Run all demos"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build     Build Docker image"
	@echo "  make docker-test      Run tests in Docker"
	@echo "  make docker-shell     Open development shell in Docker"
	@echo ""
	@echo "Docs:"
	@echo "  make docs             Generate documentation"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean            Remove cache and build files"

# Setup
install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -e .[dev,docs]

# Testing
test:
	pytest tests/ -v

test-cov:
	pytest tests/ -v --cov=src --cov-report=html --cov-report=term

test-watch:
	pytest-watch tests/ -v

# Code Quality
lint:
	flake8 src/ tests/
	pylint src/

format:
	black src/ tests/

format-check:
	black --check src/ tests/

type-check:
	mypy src/

check-all: format-check lint type-check test

# Demos
demo-constitutional:
	python -m src.constitutional

demo-policy:
	python -m src.policy

demo-agents:
	python -m src.agents

demo-all: demo-constitutional demo-policy demo-agents

# Docker
docker-build:
	docker-compose build

docker-test:
	docker-compose run --rm jengo

docker-shell:
	docker-compose run --rm dev-shell

docker-demo-constitutional:
	docker-compose run --rm demo-constitutional

docker-demo-policy:
	docker-compose run --rm demo-policy

docker-demo-agents:
	docker-compose run --rm demo-agents

# Documentation
docs:
	cd docs && make html

# Cleanup
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.log" -delete
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov
	rm -rf build
	rm -rf dist
	rm -rf *.egg-info
	rm -rf docs/_build
