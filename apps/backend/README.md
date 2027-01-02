# LedgerSG Backend API

Enterprise-grade accounting API for Singapore SMBs.

## Quick Start

### Prerequisites

- Python 3.12+ (the pyproject's `requires-python` pin)
- PostgreSQL 16+
- Redis 7+
- Docker (optional)

### Installation

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# Install dependencies
pip install -e ".[dev]"

# Copy environment file
cp .env.example .env
# Edit .env with your settings
```

### Database Setup

```bash
# Or use local PostgreSQL/Redis

# Load the schema into a FRESH database (only once; ON_ERROR_STOP is the
# Docker-entrypoint contract). The file REFUSES a populated database
# (the P332 guard) unless -v ledgersg_force_reload=1 is passed deliberately.
psql -v ON_ERROR_STOP=1 -U ledgersg -d ledgersg_dev -f database_schema.sql
```

### Run Development Server

```bash
# Start API server
make dev

```

The API will be available at `http://localhost:8000`

## Docker: the contained backend stack (no host venv)

`backend_api_service_docker.sh` boots the backend services ONLY — PostgreSQL 17
(`ledgersg_dev` + `test_ledgersg_dev`, both loaded from `database_schema.sql`
on an empty volume), Redis, the API, the celery worker and beat — per
`docker-compose.yml`. `apps/web` is deliberately excluded (run it natively).

```bash
./backend_api_service_docker.sh onboard   # up + seed + smoke + health: the one-command path
./backend_api_service_docker.sh up        # boot and wait for health (secrets minted into .docker.env, git-ignored)
./backend_api_service_docker.sh seed      # the demo substrate through the published API (idempotent)
./backend_api_service_docker.sh smoke     # health 200 + a demo login roundtrip
./backend_api_service_docker.sh health    # every service + both databases + the rung probes (--json for agents)
./backend_api_service_docker.sh test      # the whole backend gate inside a throw-away api container
./backend_api_service_docker.sh db test_ledgersg_dev   # psql (default: ledgersg_dev)
./backend_api_service_docker.sh query 'SELECT count(*) FROM core.app_user'
./backend_api_service_docker.sh logs api 200
./backend_api_service_docker.sh down      # stop (volumes kept)
```

- **API**: `http://127.0.0.1:8000/api/v1/` — health at
  `http://127.0.0.1:8000/api/v1/health/` (loopback by default;
  `LEDGERSG_DOCKER_API_BIND=0.0.0.0` publishes it for a cloud host).
- **Secrets**: generated into `apps/backend/.docker.env` (random; never
  committed). The API serves as the least-privilege `ledgersg_app` role.
  P351 adds the two MFA enrolment keys to the mint (`MFA_ENCRYPTION_KEY`
  — the Fernet envelope key; `MFA_RECOVERY_PEPPER`): without them the
  contained stack's MFA enrolment was fail-closed (`begin_enrollment`'s
  seal dies on the empty key; the P350 serving-posture mint gate refuses
  an un-peppered confirm). A pre-P351 `.docker.env` gains both on the
  next orchestrator run (the idempotent append — no `reinit`).
- **Substrate**: `seed` runs `scripts/bootstrap_demo_substrate_session40.sh
  http://127.0.0.1:8000` with the api container's log streamed as
  `E2E_BACKEND_LOG` (the email-verify token rides `docker logs`).
- **Tests in the container**: `test` mounts the repo root read-only at
  `/repo` and runs the suite from `/repo/apps/backend` against
  `test_ledgersg_dev` (the superuser posture, testing settings).
- **Stale volume**: initdb runs only on an empty volume, so a volume first
  booted on an older schema rung is flagged by `health` — apply the current
  rung host-side (`python3 scripts/apply_p332_rung.py`, both databases) or
  `./backend_api_service_docker.sh reinit` (DESTROYS the volumes). A bare
  schema reload over a populated database always refuses (the P332 guard).
- **Exit contract**: `health`/`smoke` return 0 ok, 1 failed, 2 skipped (no
  Docker daemon).

## Development Commands

```bash
# Run tests
make test

# Run tests with coverage
make test-cov

# Run linter
make lint

# Format code
make format

# Type checking
make typecheck

# Migrations are PERMANENTLY DISABLED (SQL-First — the schema is
# database_schema.sql; `make migrate` is a deliberate exit-1 guard)

# Django shell
make shell
```

## Project Structure

```
apps/backend/
├── config/                 # Django configuration
│   ├── settings/          # base, dev, prod, test
│   ├── urls.py            # URL routing
│   ├── wsgi.py            # WSGI entry
│   └── celery.py          # Celery configuration
├── common/                # Shared utilities
│   ├── models.py          # Base model classes
│   ├── decimal_utils.py   # Financial precision utilities
│   ├── middleware/        # Tenant & audit middleware
│   ├── db/                # Custom DB backend
│   └── exceptions.py      # Custom exceptions
├── apps/                  # Business modules
│   ├── core/              # Auth, Org, Users, Fiscal
│   ├── coa/               # Chart of Accounts
│   ├── gst/               # GST tax codes & calculations
│   ├── journal/           # General Ledger
│   ├── invoicing/         # Contacts, Invoices
│   ├── banking/           # Bank accounts, payments
│   ├── peppol/            # InvoiceNow integration
│   └── reporting/         # Reports
└── database_schema.sql    # PostgreSQL schema v1.2.109 (the sole schema authority — the header's own figure)
```

## Architecture

### Design Principles

1. **Unmanaged Models**: Django models use `managed = False` — schema is DDL-managed
2. **Service Layer**: Business logic in `services/`, thin views as controllers
3. **RLS Security**: Row-Level Security via PostgreSQL session variables
4. **Decimal Precision**: All money as `NUMERIC(19,4)` with `ROUND_HALF_UP` (73 columns across the schema — the DB-derived census)
5. **Atomic Requests**: Every view in single transaction for RLS

### Database Schema

- **core**: Organisation, users, roles, fiscal
- **coa**: Chart of Accounts
- **gst**: Tax codes, rates, F5 returns
- **journal**: General Ledger (immutable)
- **invoicing**: Contacts, invoices, documents
- **banking**: Bank accounts, payments
- **audit**: Immutable audit trail

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /api/v1/health/` | Health check |
| `POST /api/v1/auth/register/` | User registration |
| `POST /api/v1/auth/login/` | User login (JWT) |
| `GET /api/v1/organisations/` | List organisations |
| `GET /api/v1/{org_id}/invoicing/documents/` | List invoice documents |

The full API surface (every route, envelope, and status code): [`API_CLI_Usage_Guide.md`](../../API_CLI_Usage_Guide.md).

## Testing

```bash
# Run all tests (the canonical invocation — `--reuse-db --no-migrations`
# ride the pytest.ini addopts; the test DB is test_ledgersg_dev)
pytest

# Run a specific test file (the real layout is tests/<family>/)
pytest tests/integration/test_auth_api.py

# Run with coverage
pytest --cov=apps --cov-report=html
```

## License

AGPL-3.0
