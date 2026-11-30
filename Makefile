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

.PHONY: help substrate-reset substrate-reset-full

help:
	@echo "LedgerSG repo-level targets:"
	@echo "  make substrate-reset       the substrate trilogy in one gated command"
	@echo "                             (the GC -> the compactor -> the verification)"
	@echo "  make substrate-reset-full  the same, with the idempotent bootstrap"
	@echo "                             prepended (the fresh-DB recovery path)"

substrate-reset:
	$(PYTHON) scripts/reset_substrate.py

substrate-reset-full:
	$(PYTHON) scripts/reset_substrate.py --full
