# LedgerSG Backend Makefile

.PHONY: help install dev test test-cov lint format typecheck migrate shell celery celery-beat docker-up docker-down clean

# Default target
help:
	@echo "LedgerSG Backend - Available Commands:"
	@echo ""
	@echo "  make install      - Install dependencies"
	@echo "  make dev          - Start development server"
	@echo "  make test         - Run test suite"
	@echo "  make test-cov     - Run tests with coverage"
	@echo "  make lint         - Run ruff linter (full report)"
	@echo "  make lint-mechanical - Ruff gate: closed classes at 0, whole tree (P30+P31)"
	@echo "  make lint-scripts    - Ruff gate: the closed classes + E501/S110 over scripts/ (P59+P61)"
	@echo "  make format       - Run ruff formatter"
	@echo "  make typecheck    - Run mypy"
	@echo "  make lint-mypy    - Mypy ratchet gate: the shrink-only pin (P57/BE-M1)"
	@echo "  make warnings-ratchet - Warnings ratchet gate: shrink-only (P266)"
	@echo "  make migrate      - Run Django migrations"
	@echo "  make shell        - Django shell with IPython"
	@echo "  make celery       - Start Celery worker"
	@echo "  make celery-beat  - Start Celery beat scheduler"
	@echo "  make docker-up    - Start Docker containers"
	@echo "  make docker-down  - Stop Docker containers"
	@echo "  make clean        - Remove Python cache files"
	@echo ""

# Installation
install:
	pip install -e ".[dev]"

# Development server
dev:
	python manage.py runserver

# Testing (the canonical invocation — DEPLOYMENT.md §7; bare pytest
# prompts against the dev DB)
test:
	pytest --reuse-db --no-migrations

test-cov:
	pytest --reuse-db --no-migrations --cov=apps --cov=common --cov-report=html --cov-report=term

# Linting and formatting
# make lint stays the FULL report (the semantic findings are the
# registered deferred batch); lint-mechanical is the P30/CFG-M3 +
# P31/CFG-M3 + P32/CFG-M3 unified RATCHET — the closed classes
# (whitespace, import order, unused imports, the settings star-import
# contract, B904 exception chaining, the P32 dead-code/shadow/name/
# suppress set) must stay at 0 across the WHOLE tree (production +
# tests). The same command runs in CI (ci.yml backend-tests) — a
# gate nobody runs is a rubber stamp.
lint:
	ruff check .

lint-mechanical:
	ruff check --select W291,W293,I001,F401,F403,F405,B904,F841,F811,F402,E741,A001,N806,N802,B007,B009,B017,B905,C408,SIM103,SIM105,SIM108,SIM110,SIM117,SIM118,SIM300,UP015,UP017,S608,E402,S105,S106,S108 apps common config tests

# P59/BE-P59-M2 — the scripts/ tree joins the mechanical gate. The P58
# L-batch survived precisely because NOTHING linted scripts/ (INFO-P58-1:
# ruff covered apps/common/config/tests, mypy covered apps/common/config
# — the probes and substrate tools sat outside both). Same closed-class
# selector as lint-mechanical, scoped to ../../scripts (the repo's
# tooling tree, evaluated from the backend dir where ruff's venv lives).
# The NON-mechanical remainder stays REGISTERED, not fixed: E501x27
# (line-wrapping churn), S603/S606 (subprocess shapes — intentional in
# dev tooling), S108/S110/SIM105/F541/E702 (case-by-case).
lint-scripts:
	# P61: E501 joins the closed set — the scripts-tree register is 0
	# (the three wrap scripts carry file-level `# ruff: noqa: E501`;
	# their long lines ARE the wrap-pair data)
	ruff check --select W291,W293,I001,F401,F403,F405,B904,F841,F811,F402,E741,E501,S110,SIM105,F541 ../../scripts

format:
	ruff format .

format-check:
	ruff format --check .

typecheck:
	mypy apps common config

# P57/BE-M1 — the mypy ratchet: the shrink-only gate over the PRODUCTION
# scope (apps common config, /tests/ excluded — the two-tree convention).
# The pin lives in scripts/.mypy_baseline (repo root); the count may NEVER
# grow — a shrink sprint re-pins DOWNWARD via --update-baseline.
# `make typecheck` above stays the developer-facing full-strict report;
# this target is the GATE (exit 0 at <= pin, exit 1 on any regression).
lint-mypy:
	python3 ../../scripts/mypy_ratchet.py

# P199 — the mypy TESTS ratchet: the two-tree convention UPGRADED from
# "excluded" to "PINNED, shrink-only" (the debt grew untracked 4045/275
# [P183] -> 4647/325; the birth pin lands at the measured post-slice
# count — the fixture-typed annotator's first shrink). The pin lives in
# scripts/.mypy_tests_baseline (repo root); the count may NEVER grow.
lint-mypy-tests:
	python3 ../../scripts/mypy_ratchet.py --tests

# P266 — the third-party warnings shrink-only ratchet (R15/F1's
# registered fallback lane, built): the Django-removal family ships as
# pytest errors (the ini line), the third-party families stay `default`
# and this gate counts them over the fixed census family set. The pin
# lives in scripts/.warnings_baseline (repo root); NEVER upward.
warnings-ratchet:
	python3 ../../scripts/warnings_ratchet.py

# Database
# P11/M-13: the SQL-First architecture forbids migrations — the schema is
# database_schema.sql (loaded by docs/setup_pg_z.sh / DEPLOYMENT.md).
# These targets previously shipped the exact commands DEPLOYMENT.md
# warns against; they now refuse truthfully instead of silently
# contradicting the architecture.
migrate:
	@echo "ERROR: this architecture is SQL-First — the schema is loaded from database_schema.sql (see docs/DEPLOYMENT.md). Migrations are permanently disabled (managed=False mirrors)."
	@exit 1

migrations:
	@echo "ERROR: makemigrations is forbidden in this architecture — the schema is database_schema.sql (see docs/DEPLOYMENT.md)."
	@exit 1

shell:
	python manage.py shell_plus

# Celery
celery:
	celery -A config worker -l info

celery-beat:
	celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler

# Docker
docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-build:
	docker-compose build

docker-logs:
	docker-compose logs -f

# Cleanup
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name ".coverage" -delete
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/

# All checks (for CI)
check: lint format-check typecheck test
	@echo "All checks passed!"
