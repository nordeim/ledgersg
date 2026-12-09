# P114 — Session 252 Final Report (pushed to main @ 55f5a35b)

## What was delivered

**P114: The PDPA Erasure Fail-Closed Gate** (R2-M-04 — the audit's exact remedy: "409 + retention-until date on blocked erase; anonymise-in-place alternative; RED-first tests"), executed TDD RED-first (13 backend tests), pushed as 2 commits (`04ba9d86` feat + `55f5a35b` docs) via the SSH wrapper to `git@github.com:nordeim/ledgersg.git` (remote verified @ 55f5a35b == HEAD, working tree clean, operator key shredded).

### The gate
`POST /api/v1/{org}/invoicing/contacts/{id}/erase/` now carries the `mode` body parameter:
- **`mode=anonymise`** (default): the long-standing P102 behavior, byte-identical — plus `retention_until` in the response (the DPO console's clock: when full deletion becomes lawful).
- **`mode=delete`** (the hard-erase request, fail-closed): while ANY anchored document is inside the IRAS floor ("5 years after the year of transaction", the `tax_point_date` basis), the response is **409** with `retention_until`, `blocked_by` (each blocking document named), and `alternative: "anonymise"`. A contact with surviving payment allocations gets the same 409 with `blocked_reason: "payment_allocations"` + `allocation_count` (the payment trail can never be hard-deleted). Only a fully past-floor contact is hard-deleted (200; journal entries survive via SET_NULL; the append-only DELETE audit row is the surviving evidence trail; a repeat call is the honest 404).

### The honest execution-time corrections
1. The plan's "transmission log survives" premise was **wrong at the DB level** — the raw SQL FK is `ON DELETE CASCADE` (the Django UUIDField hides it; validated against pg_constraint). The DB's own semantics pinned honestly; the DELETE audit row's `old_data` (the deleted document numbers) is the surviving evidence.
2. `DATA_DELETE` is not in the event_log CHECK's vocabulary — the emission uses the constraint's own `DELETE` (the unallocate precedent).
3. The audit emission rides the still-live contact row (the P96 live-row org-derivation doctrine — emitting after the delete aborts the transaction).

### Incidents recovered live (both root-caused)
- My direct-Django probes polluted the shared test DB (the empty-UEN UNIQUE collision — 66 failures); purged, re-ran green.
- **The recurring test-DB wipe root-caused**: the e2e:full globalSetup recreates the test DB — pytest and e2e:full must never run concurrently (602 failures when raced; this also explains the cross-session wipes).

### Verification matrix (all green)
backend **1927 ×2** (45.45s/45.91s) · vitest **920/920** · tsc 0 · eslint 0 · ruff 0 · mypy 690≤823 · **e2e:full 81/81** (7.9m) · rls_smoke 13/13 · corpus 4/4 (badge 2915→**2928**) · Docker static gates 57/57 · env sweep zero drift · **mobile-nav 17/17 — the 55th consecutive verdict: NO TailwindCSS v4 bug** (re-verified post-change) · screenshots **1120-1127 pixel-verified**.

### Docs batch
P114 plan (with the honest corrections); PDPA retention matrix row-4 enforcement note; README/AGENTS/CLAUDE heads (CLAUDE 2.111.0) + README row (v0.7.9, 1927); DEPLOYMENT preamble; API guide 3.48.0 + P114 addendum (the mode parameter with curl examples); both posters; sandbox skill §8; `.env.example` P114 entry (zero drift); worklog + session_252 log.

### Forward register (P115 candidates)
Live Docker build-and-boot proof (daemon-equipped host) · PINT-SG official artefacts + live AP round-trip (R1-M-06) · MFA/TOTP (R2-M-03's code leg) · L-06 hermetic posture · PAD/doc-corpus archival · P109 apportionment residuals · F7 annual consolidation · F8 straddling supplies.

Key artifacts: docs/REMEDIATION_PLAN_2026-12-07_P114.md · docs/session_252.md · worklog.md · docs/screenshots/1120-1127_session252.png · apps/backend/tests/security/test_pdpa_erasure_gate_p114.py
