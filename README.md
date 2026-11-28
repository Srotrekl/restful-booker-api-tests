# Restful Booker API Test Framework

[![API Tests](https://github.com/Srotrekl/restful-booker-api-tests/actions/workflows/tests.yml/badge.svg)](https://github.com/Srotrekl/restful-booker-api-tests/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/python-3.11%20|%203.12%20|%203.13-blue.svg)](https://www.python.org/downloads/)
[![pytest](https://img.shields.io/badge/pytest-8.x-green.svg)](https://docs.pytest.org/)
[![Pydantic v2](https://img.shields.io/badge/pydantic-v2-red.svg)](https://docs.pydantic.dev/)
[![Allure](https://img.shields.io/badge/report-Allure-orange.svg)](https://allurereport.org/)

An API test framework for the [Restful Booker](https://restful-booker.herokuapp.com/apidoc/index.html) API, built with pytest, Pydantic v2, Faker, and Allure reporting.

---

## Why I built this

API tests are easy to write badly: they repeat raw HTTP calls, share data between runs and only check status codes. I built this project to practise a layered structure with schema validation, generated test data and cleanup, because I want to understand how an API test suite stays readable as it grows.

---

## Architecture

```
restful-booker-api-tests/
├── .github/workflows/
│   ├── newman.yml                  # Postman collection run via Newman
│   └── tests.yml                   # Lint, test matrix, merged Allure report
├── tests/
│   ├── fixtures/                   # External test data (JSON, CSV)
│   │   ├── test-data.json
│   │   └── test-data.csv
│   ├── helpers.py                  # Data loading utilities
│   ├── test_health.py
│   ├── test_auth.py
│   ├── test_auth_data_driven.py    # Data-driven auth tests
│   ├── test_booking_create.py
│   ├── test_booking_create_data_driven.py  # Data-driven create tests
│   ├── test_booking_read.py
│   ├── test_booking_update.py
│   ├── test_booking_delete.py
│   └── test_muj_prvni.py           # First basic API tests
├── services/
│   └── booking_service.py          # Service Object: all HTTP interactions
├── models/
│   └── booking.py                  # Pydantic v2 request/response models
├── utils/
│   └── data_factory.py             # Faker-powered test data builders
├── conftest.py                     # Session/function-scoped pytest fixtures
├── pytest.ini                      # Pytest configuration and marker registry
├── requirements.txt                # Pinned dependencies
├── Makefile                        # All commands in one place
├── Dockerfile                      # Containerized test runner
├── docker-compose.yml              # Local dev/test environment
└── docker-compose.ci.yml           # CI-optimized compose
```

### Layer Responsibilities

| Layer | Responsibility |
|---|---|
| `tests/` | Assert business logic; never construct raw HTTP |
| `services/` | Construct and send HTTP requests; return raw `Response` |
| `models/` | Validate request/response schemas with Pydantic v2 |
| `utils/` | Generate realistic test data using Faker |
| `tests/fixtures/` | External test data for data-driven tests |
| `conftest.py` | Provide shared fixtures; manage create/teardown lifecycle |

---

## API Under Test

[Restful Booker](https://restful-booker.herokuapp.com/apidoc/index.html) — a demo booking API designed for automation practice.

| Method | Endpoint | Auth | Notes |
|---|---|---|---|
| `GET` | `/ping` | No | Health check; returns 201 |
| `POST` | `/auth` | No | Returns token or `{"reason": "Bad credentials"}` |
| `GET` | `/booking` | No | List all IDs; filterable by name/dates |
| `GET` | `/booking/{id}` | No | Get single booking |
| `POST` | `/booking` | No | Create; returns 200 with `{bookingid, booking}` |
| `PUT` | `/booking/{id}` | `Cookie: token=` | Full replace |
| `PATCH` | `/booking/{id}` | `Cookie: token=` | Partial update |
| `DELETE` | `/booking/{id}` | `Cookie: token=` | Delete; returns 201 |

---

## Getting Started

### Prerequisites

- Python 3.11+ (tested on 3.11, 3.12, 3.13)
- Java 17+ (required by Allure CLI for report generation)
- Docker (optional, for containerized test runs)
- Make (optional, for convenience commands)

### Install

```bash
git clone https://github.com/Srotrekl/restful-booker-api-tests.git
cd restful-booker-api-tests
pip install -r requirements.txt
```

Or with Make:

```bash
make install
```

---

## Running Tests

### Quick Commands (Makefile)

```bash
make test               # All tests
make test-smoke         # Smoke tests (~8 tests)
make test-regression    # Regression suite
make test-negative      # Negative/error tests
make test-edge          # Edge case tests
make test-parallel      # Parallel execution
make help               # Show all available commands
```

### Direct pytest

```bash
pytest                          # Full suite
pytest -m smoke                 # Smoke tests
pytest -m regression            # Regression suite
pytest -m negative              # Negative tests
pytest -m edge_case             # Edge cases
pytest -m "smoke or negative"   # Combined markers
pytest -n auto                  # Parallel execution
```

---

## Data-Driven Tests

Tests that iterate over external data files for broader coverage with less code.

**JSON-driven auth tests** (`tests/test_auth_data_driven.py`):
- Loads credentials from `tests/fixtures/test-data.json`
- Tests 6 authentication scenarios (valid, wrong password, empty fields, non-existent user)

**JSON-driven booking creation** (`tests/test_booking_create_data_driven.py`):
- Loads booking payloads from JSON — 3 valid booking scenarios with different edge cases

**CSV-driven booking creation** (`tests/test_booking_create_data_driven.py`):
- Loads booking data from `tests/fixtures/test-data.csv`
- Tests 4 creation scenarios (standard, no extras, minimal data, boundary values)

Helper module `tests/helpers.py` provides `load_json()` and `load_csv()`.

---

## Docker

```bash
# All tests
make docker-test

# Smoke tests only
make docker-test-smoke

# CI mode (no volume mounts)
make docker-test-ci
```

Or direct docker compose:

```bash
docker compose up --build --abort-on-container-exit test-runner
docker compose -f docker-compose.ci.yml up --build --abort-on-container-exit
```

---

## Allure Reporting

```bash
# All-in-one: run tests + generate + open report
make report

# Or step by step:
make test-allure        # Run tests with Allure collection
make report-generate    # Generate HTML report
make report-open        # Open in browser
```

---

## CI/CD Pipeline

The workflow (`.github/workflows/tests.yml`) runs on every push/PR to `main` and `develop`.

```
Push / PR / Nightly cron
        ↓
┌─────────────────────┐
│       Lint           │  ← ruff check + format
└─────────┬───────────┘
          ↓
┌─────────────────────────────┐
│  Test Matrix (3 jobs)       │
│  Python: 3.11, 3.12, 3.13  │
└─────────┬───────────────────┘
          ↓
┌─────────────────────────┐
│   Merge Allure Report   │
│   Upload as artifact    │
└─────────────────────────┘
```

A second workflow (`.github/workflows/newman.yml`) runs the Postman collection with Newman on every push and PR.

---

## Test Coverage

| Area | Smoke | Regression | Negative | Edge Case | Data-Driven |
|---|:---:|:---:|:---:|:---:|:---:|
| Health (`GET /ping`) | ✓ | ✓ | | | |
| Auth (`POST /auth`) | ✓ | | ✓ | | ✓ |
| Create (`POST /booking`) | ✓ | ✓ | ✓ | ✓ | ✓ |
| Read (`GET /booking`) | ✓ | ✓ | ✓ | | |
| Full Update (`PUT /booking/{id}`) | ✓ | | ✓ | | |
| Partial Update (`PATCH /booking/{id}`) | | ✓ | ✓ | ✓ | |
| Delete (`DELETE /booking/{id}`) | ✓ | ✓ | ✓ | ✓ | |

**Total: 54 tests** (`pytest --collect-only -q`)

---

## Key Design Decisions

| Decision | Reason |
|---|---|
| **Service Object pattern** | All HTTP logic isolated in one class. Tests stay clean. |
| **Pydantic v2 models** | Strict schema validation — catch API contract changes instantly. |
| **Faker data generation** | Every test run uses unique, realistic data. |
| **Data-driven tests** | Maximize coverage from external JSON/CSV without code duplication. |
| **Session-scoped HTTP session** | Reuse TCP connections — faster for remote Heroku host. |
| **`safe_delete` teardown** | DELETE tests don't break fixture cleanup. |
| **Allure steps & attachments** | Reports readable by non-technical stakeholders. |

---

## Dependencies

| Package | Version | Purpose |
|---|---|---|
| pytest | 8.3.4 | Test runner |
| pytest-xdist | 3.6.1 | Parallel test execution |
| requests | 2.32.3 | HTTP client |
| pydantic | 2.10.6 | Schema validation (v2) |
| faker | 33.3.1 | Test data generation |
| allure-pytest | 2.13.5 | Allure report integration |
| python-dateutil | 2.9.0.post0 | Date arithmetic for edge cases |
| ruff | 0.9.7 | Linter and formatter |

---

## What I learned

- Restful Booker does not always follow common HTTP conventions: `/ping` and `DELETE` return 201, and a failed login returns 200 with a `reason` field. Assertions have to check the response body, not only the status code.
- Putting HTTP calls into a service object and validating responses with Pydantic keeps the tests short and makes a changed response shape fail with a clear message.
- A green pipeline can be misleading. This workflow had `continue-on-error` on the test step, so failing tests would not have failed the build, and an unpinned `ruff` later broke the lint job without any code change.

## How I built it

This is a self-study project built with AI assistance (Claude Code). I designed the test scenarios, gave the instructions, and reviewed and verified the results.

## What I'd improve next

- Tighten the negative and edge case tests that currently accept several status codes (for example 200, 400, 422 or 500). They record behaviour but can hardly fail, so each one should assert the observed behaviour or be marked as a known issue.
- Run the suite against a local Restful Booker container so results do not depend on the availability and shared data of the public instance.
