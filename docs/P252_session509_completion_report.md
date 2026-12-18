# LedgerSG P252 — Session 509 Completion Report (2026-12-18)

**Status: COMPLETE — the full certification green.** backend pytest **4411/4411 (exit 0, zero skips)** · vitest **1343/1343 (165 files)** · e2e **86/86 (the 52nd consecutive mobile-nav proof)** · tsc/eslint clean · badge **5840** · schema holds **v1.2.86** · census holds **48/157** (a docs-only wave — NO schema rung). Committed & pushed to `main`.

## The wave (the idempotency status-prose drift closure, per [docs/REMEDIATION_PLAN_2026-12-18_P252.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-18_P252.md))

The P251 plan's §2.3 promised the 409-vs-400 doc-side alignment "in the same wave"; the register tail recorded it CLOSED, but the seven prose sites were never edited. This wave lands the promise honestly.

### The finding, precisely

The `idempotency_payload_mismatch` refusal raises `common.exceptions.ValidationError` — **HTTP 400** (the `wrap_response` envelope) — while SEVEN prose sites said "typed 409":
1. `apps/backend/database_schema.sql` — the §17b rung banner comment
2. `apps/backend/database_schema.sql` — the `request_hash` column's COMMENT ON COLUMN
3. `apps/gst/services/return_service.py` — the `_allocation_request_hash` docstring
4. `apps/gst/services/return_service.py` — the replay-check comment above the raise
5. `apps/core/models/settlement_allocation.py` — the model field comment
6. `tests/gst/test_settlement_integrity_p243.py` — the module header
7. `tests/gst/test_settlement_integrity_p243.py` — the b2 test docstring

### The scope limit (verified at the code, pinned by the gate)

The OTHER "typed 409" prose is TRUE and stays untouched: `overlapping_period` / `overlapping_filed_period` / `allocation_already_reversed` / the P149 second-payment refusal raise `DuplicateResource` (the literal 409), and the PDPA retention-floor refusal answers a literal `HTTP_409_CONFLICT` Response.

### The TDD gate (`tests/security/test_idempotency_prose_truth_p252.py`, 7 rows RED-first all green)

- **The a-family** — the drift class dies structurally: no line in the schema file, the app code, or the test tree may name the idempotency code beside the wrong status (the gate never audits itself — its own docstrings describe the class).
- **The b-family** — the P243 row re-proved at the service seam: the changed-payload replay raises the 400-class refusal (never the stale row's success); the identical replay still answers the ORIGINAL row.
- **The c-family** — the scope limit pinned: the true-409 family's prose must survive any future "simplification".

The touched P243 family re-certified green beside it (16/16).

## The corpus re-pin (the P252 label; backend +7, no other class moves)

The manifest P252/session_509 (4411/1343/86, badge 5840); the CHANGELOG 3.99.85; the version cells 3.99.85; the README badge + rows; the AGENTS/PAD header matrices + Key Metrics + Test Breakdown; the CLAUDE backend cell; the TESTING guide tail; the Hostinger skill's three figure rows; the sandbox setup skill header; the DEPLOYMENT §7 expected-output comment; the poster's full family (meta description, census tiles, stat-note, foot-prov, sprint tile, BOTH plan links); the docker runner's expect-lines; the z-summary's live counts + session pointer + the P252 wave entry; the z-sandbox SKILL's wave label; the API guide's P252 addendum (the corrected status named; the true-409 family explicitly untouched) + the Last-Updated stamp.

## The mobile-nav standing row (the 52nd proof)

The demo substrate re-seeded through the real flows (register → the outbox token → `verify-email/confirm` → login → create-org); the agent-browser live check at the 375px viewport — the drawer opens `expanded=true`, the links visible, the Reports navigation lands (the Tailwind v4 standalone-`translate` discipline holding); the screenshots **2927-2931** under `docs/screenshots/`; the e2e 86/86 via `npm run test:e2e:full`.

## The register after the wave

- **CLOSED**: the `idempotency_payload_mismatch` status-prose drift (the P251 §2.3 promise, landed).
- **REGISTERED**: the docker/ z-mirror's in-container re-verification (needs a Docker host; the configs carry the current counts).
- **IGNORED**: the dev/demo-posture family (the owner's standing instruction — no z_sandbox env changes).
