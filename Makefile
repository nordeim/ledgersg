# LedgerSG — the repo-root Makefile (P55: the substrate-reset entry point)
#
# The substrate trilogy's single command (the INFO-54-1, closed by P55):
#   make substrate-reset       the GC -> the compactor -> the verification
#                              (the demo book canonical + the probe set at 0)
#   make substrate-reset-full  the idempotent bootstrap prepended (the §9
#                              fresh-DB recovery path; a no-op reuse on a
#                              healthy book — the full path idempotent over
#                              its own recovery)
#
# The backend-local targets (dev/test/lint/...) live in apps/backend/Makefile;
# this file exists because the composed tools are repo-level (scripts/) and
# the entry point's story is repo-level ("clone -> make substrate-reset").

PYTHON ?= $(shell if [ -x apps/backend/.venv/bin/python ]; then echo apps/backend/.venv/bin/python; else echo python3; fi)

.PHONY: help substrate-reset substrate-reset-full schema-parity

help:
	@echo "LedgerSG repo-level targets:"
	@echo "  make substrate-reset       the substrate trilogy in one gated command"
	@echo "                             (the GC -> the compactor -> the verification)"
	@echo "  make substrate-reset-full  the same, with the idempotent bootstrap"
	@echo "                             prepended (the fresh-DB recovery path)"
	@echo "  make schema-parity         the P298 mechanical fresh-vs-live catalog"
	@echo "                             parity gate (a scratch DB loaded from"
	@echo "                             database_schema.sql diffed against the live"
	@echo "                             test_ledgersg_dev across 11 normalized"
	@echo "                             dimensions; needs PGUSER/PGPASSWORD/psql)"

# P298/Wave H — the mechanical schema-parity gate (the audits' M-05
# residual: the populated-ladder harness was executed green by the
# validation sessions but was ad-hoc; this is the mechanical half every
# future wave rides — the inline-vs-standalone rung duplication class
# the 2026-12-21_2 report's DB-01 proved real answers exit 1 here).
# Requires the rootless PG stack up (docs/setup_pg_z.sh) + PGUSER/PGPASSWORD.
schema-parity:
	$(PYTHON) scripts/schema_parity_check.py

substrate-reset:
	$(PYTHON) scripts/reset_substrate.py

substrate-reset-full:
	$(PYTHON) scripts/reset_substrate.py --full
