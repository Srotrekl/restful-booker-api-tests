.PHONY: install test test-smoke test-regression test-negative test-edge test-parallel \
       report-generate report-open lint format docker-test docker-test-ci clean help

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
install:  ## Install all dependencies
	pip install -r requirements.txt

# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------
test:  ## Run all tests
	pytest -v --tb=short

test-smoke:  ## Run smoke tests only
	pytest -m smoke -v --tb=short

test-regression:  ## Run regression tests only
	pytest -m regression -v --tb=short

test-negative:  ## Run negative tests only
	pytest -m negative -v --tb=short

test-edge:  ## Run edge case tests only
	pytest -m edge_case -v --tb=short

test-parallel:  ## Run tests in parallel (auto workers)
	pytest -n auto -v --tb=short

test-allure:  ## Run tests with Allure result collection
	pytest --alluredir=allure-results -v --tb=short

# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------
report-generate:  ## Generate Allure HTML report
	allure generate allure-results -o allure-report --clean

report-open:  ## Open Allure report in browser
	allure open allure-report

report: test-allure report-generate report-open  ## Run tests + generate + open report

# ---------------------------------------------------------------------------
# Code quality
# ---------------------------------------------------------------------------
lint:  ## Run linter (ruff)
	ruff check .

format:  ## Auto-format code (ruff)
	ruff format .

# ---------------------------------------------------------------------------
# Docker
# ---------------------------------------------------------------------------
docker-test:  ## Run all tests in Docker
	docker compose up --build --abort-on-container-exit test-runner

docker-test-smoke:  ## Run smoke tests in Docker
	docker compose up --build --abort-on-container-exit test-smoke

docker-test-ci:  ## Run tests in CI Docker config
	docker compose -f docker-compose.ci.yml up --build --abort-on-container-exit

# ---------------------------------------------------------------------------
# Cleanup
# ---------------------------------------------------------------------------
clean:  ## Remove generated files
	rm -rf allure-results allure-report report.html __pycache__ .pytest_cache
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

# ---------------------------------------------------------------------------
# Help
# ---------------------------------------------------------------------------
help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-22s\033[0m %s\n", $$1, $$2}'
