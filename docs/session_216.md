# Session 216 — P98: The Golden-Test Batch + the Docker Agent Ergonomics

**Date:** 2026-12-06 · **Plan:** `docs/REMEDIATION_PLAN_2026-12-06_P98.md` · **Prior:** P97 (`0674bcbd`, pushed)

## The environment

The full-wipe rebuild (PG 17 via the idempotent setup script, both dev databases + the schema, Redis 7.2.5 built from source, the backend venv + the web node_modules + chromium-1208 in parallel via the marker-file pattern, both dev servers via `scripts/daemonize.py`, the canonical demo substrate). **Baseline before any change:** pytest **1511P/0F/0S** · vitest **845/845** · mobile-nav **17/17** + translate · env sweep zero drift · mypy ratchet **595/823** (reproduced).

## The remediation (TDD RED-first)

1. **T0 — the lint-mechanical opener (its own commit `0176a5fb`)** — `make lint-mechanical` was **RED at HEAD**: one I001 in `apps/peppol/models.py` introduced by the P97 semantic commit (`git log -L` proof; the format sweep at `b0314e10` runs `ruff format`, which never sorts imports — the sweep's own blind spot). One line moved, the gate 1 → 0, the full suite re-run green (1511) proving behavior-neutrality.
2. **T1 — M-02: the fiscal-close contract published + pinned (5 tests)** — close posts NO journal (the flag-flip hard lock; any future retained-earnings posting must change the test deliberately), the books carry forward (the trial balance identical across the boundary), the lock refuses entries in the closed year, the reopen guard, the named-open-periods 400.
3. **T2 — M-04: the FX-to-GL golden book (4 tests) — the RED run exposed THREE real defects, all fixed:**
   - the recognition entry's balancing leg landed on the FX ACCOUNT itself (the P&L impact netted to zero, AR left carrying the residual) — the leg now restores the AR/AP CONTROL account;
   - `create_made` never recognized FX (`fx_gain_loss` hardcoded 0.0000) — the MADE twin now recognizes with the inverted sign (paying more base than booked is a LOSS);
   - the trial-balance/account-balance reads summed the TRANSACTION-currency columns instead of the schema's `base_debit/base_credit` "for reporting" columns — an FX book's trial balance mixed USD with SGD while labelled in the base currency. Fixed (SGD-only books byte-identical — the full suite re-run green the proof).
4. **The Docker agent-ergonomics batch (its own commit `1cbfbfe5`)** — the orchestrator's `seed` + `manage` subcommands (the turnkey `up && seed && smoke` path), the api service's OWN compose healthcheck, beat's redis dependency, the env-driven `POSTGRES_TEST_DB`, and the health check's BOTH-DATABASES probe (31 domain objects in each dev database, asserted inside the db container) — pinned by the NEW standing gate `test_docker_backend_stack_p98.py` (6 tests, static).

## The gate (POST-change, all green)

pytest **1526P/0F/0S ×2** (1511 + 9 + 6) · vitest **845/845** · **e2e:full 63/63** · `ruff check .` **0 tree-wide** · lint-mechanical **0** · format-check **0** · mypy ratchet **595 FLAT** · env sweep **zero drift** · mobile-nav **17/17** + translate (the THIRTY-SIXTH consecutive sprint, no TailwindCSS v4 bug) · rls_smoke **13/13 as `ledgersg_app`** · build:server + prod-csp **5/5** · the corpus manifest **1511 → 1526, badge 2419 → 2434** (the six surfaces in the same batch) · screenshots **832-839** pixel-verified on the reset canonical substrate.

## The honest notes

- No schema change (v1.2.7 carries forward).
- The vitest/playwright configs were verified aligned and green as-is — the sprint is backend-only; modifying a green, ratcheted config without cause would violate the no-speculative-scaffolding convention.
- `.env.example` zero drift (no new keys this sprint); included in the commit as required.
- The live Docker build-and-boot proof stays registered (no daemon in this sandbox — the four static stack gates + the health self-test remain the ceiling).
- **Registered forward:** A11 (F5 Boxes 16–21), A14 (account security), A18 (number at approval), M-03 (PDPA), M-06/M-07/M-08, L-04, F-13, the SECURITY DEFINER read functions, the live Docker proof.
