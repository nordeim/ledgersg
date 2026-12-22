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
# Start PostgreSQL and Redis (Docker)
docker-compose up -d db redis

# Or use local PostgreSQL/Redis

# Run the schema script (only once)
psql -U ledgersg -d ledgersg_dev < database_schema.sql
```

### Run Development Server

```bash
# Start API server
make dev

# Or with Docker
docker-compose up -d api
```

The API will be available at `http://localhost:8000`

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
└── database_schema.sql    # PostgreSQL schema v1.2.100 (the sole schema authority — the header's own figure)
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
