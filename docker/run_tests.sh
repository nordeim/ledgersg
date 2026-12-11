#!/bin/bash
# File: /app/scripts/run_tests.sh

set -e

echo "🧪 Setting up test database..."

export PGPASSWORD=ledgersg_secret_to_change

# Drop test database if exists
dropdb -h localhost -U ledgersg test_ledgersg_dev 2>/dev/null || true

# Create test database
createdb -h localhost -U ledgersg test_ledgersg_dev

# Load schema — P192 (audit 1's AUD-14): ON_ERROR_STOP makes the
# schema's own PG ≥ 16 guard the hard refusal it was designed to be
# (under default psql flags the DO-block raise is advisory and a
# pre-16 host half-loads everything else, appearing to succeed)
psql -v ON_ERROR_STOP=1 -h localhost -U ledgersg -d test_ledgersg_dev -f /app/database_schema.sql

echo "✓ Test database ready"

# Run tests
cd /app/apps/backend
pytest --reuse-db --no-migrations
