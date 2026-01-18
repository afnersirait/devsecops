.PHONY: help install install-dev test lint format security-scan docker-build docker-up docker-down clean

help:
	@echo "DevSecOps Security Automation - Makefile Commands"
	@echo ""
	@echo "Development:"
	@echo "  make install          - Install production dependencies"
	@echo "  make install-dev      - Install development dependencies"
	@echo "  make test             - Run tests with coverage"
	@echo "  make lint             - Run linters"
	@echo "  make format           - Format code"
	@echo ""
	@echo "Security:"
	@echo "  make security-scan    - Run comprehensive security scan"
	@echo "  make scan-container   - Scan Docker containers"
	@echo "  make scan-code        - Scan source code"
	@echo "  make scan-secrets     - Scan for secrets"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build     - Build Docker images"
	@echo "  make docker-up        - Start Docker services"
	@echo "  make docker-down      - Stop Docker services"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean            - Clean build artifacts"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt
	pre-commit install

test:
	pytest tests/ -v --cov=src --cov-report=html --cov-report=term

test-unit:
	pytest tests/ -v -m unit

test-integration:
	pytest tests/ -v -m integration

lint:
	flake8 src/ tests/
	mypy src/
	pylint src/

format:
	black src/ tests/
	isort src/ tests/

security-scan:
	@echo "Running comprehensive security scan..."
	./scripts/run-security-scan.sh

scan-container:
	@echo "Scanning containers..."
	./scripts/scan-container.sh $(IMAGE)

scan-code:
	@echo "Scanning code..."
	bandit -r src/ -f json -o reports/bandit.json
	semgrep scan --config=auto --json --output=reports/semgrep.json .

scan-secrets:
	@echo "Scanning for secrets..."
	gitleaks detect --source . --report-path reports/gitleaks.json
	detect-secrets scan . > reports/detect-secrets.json

docker-build:
	docker-compose -f docker/docker-compose.yml build

docker-up:
	docker-compose -f docker/docker-compose.yml up -d

docker-down:
	docker-compose -f docker/docker-compose.yml down

docker-logs:
	docker-compose -f docker/docker-compose.yml logs -f

k8s-deploy:
	kubectl apply -f k8s/namespace.yaml
	kubectl apply -f k8s/

k8s-delete:
	kubectl delete -f k8s/

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	rm -rf build/ dist/ htmlcov/ .coverage

setup-vault:
	@echo "Setting up Vault..."
	./scripts/vault/init-vault.sh

setup-tools:
	@echo "Installing security tools..."
	sudo ./scripts/install-tools.sh

pre-commit:
	pre-commit run --all-files

ci:
	make lint
	make test
	make security-scan
