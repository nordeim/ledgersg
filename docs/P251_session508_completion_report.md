# LedgerSG P251 — Session 508 Completion Report (2026-12-18)

**Status: COMPLETE — the full certification green.** backend pytest **4404/4404 (exit 0, zero skips)** · vitest **1343/1343 (165 files)** · e2e **86/86 (the 51st consecutive mobile-nav proof)** · tsc/eslint clean · badge **5833** · schema **v1.2.86** · census **48/157**. Committed & pushed to `main`.

## The wave (the logout access-token scoping + the two validated residuals, per [docs/REMEDIATION_PLAN_2026-12-18_P251.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-18_P251.md))

The register's last design row (the LSG18-M01 family — "access token survives logout", carried since the five 2026-12-18 reports) + the P243 ADR-4 transmission half (the UEN gate) + the LSG18-L02 remainder (the strict-serializer posture).

### 1. The sid-keyed lineage revocation (schema rung v1.2.86)

- **`core.session_revoke`** — one table, THREE §17b policies, NO DELETE, the audit trigger; the census MOVES **47/154 → 48/157**; both banners + the VERSION CHANGELOG row; `scripts/apply_p251_rung.py` (env-parameterized, idempotent).
- **`logout_user`** writes the lineage's revocation row — the sid read from a `decode(verify=False)` payload (the SIGNATURE gate holds; the blacklist gate is skipped so an already-blacklisted predecessor still records the kill).
- **The resource layer** (`CORSJWTAuthentication.get_user`, beside the P243 `tv` epoch check) refuses every access token whose sid names a revoked lineage with the typed 401 `access_revoked` — **exactly the logged-out lineage dies**; the other devices' sessions (a DIFFERENT sid) keep working. The check adds ONE indexed EXISTS SELECT per authenticated request — the P113 budget note documents the cost (`invoicing/documents/` 5 → 6).
- **The rotation cross-artifact fence** — a revoked-lineage refresh token cannot mint a successor: the typed `refresh_revoked`, fenced BEFORE the blacklist lookup (the logout blacklists its own presented token; the honest lineage-scoped refusal must surface for the retained-successor case).
- **The sessions console** gains `sid` + `lineage_revoked` — the outstanding successors of a dead lineage show the honest state, never a live imposture.
- **9 TDD rows RED-first all green** (`tests/security/test_logout_sid_scoping_p251.py`).

### 2. The UEN VERIFIED gate on the Peppol pre-dispatch

Knob ON (`require_verified_uen_filing`) + a PENDING/EXPIRED claim → `transmit_invoice` refuses with the typed `uen_claim_unverified` BEFORE the transmission-log row (a refused attempt leaves no transmission evidence). VERIFIED/LEGACY proceed; knob OFF (the default) keeps the demo/sandbox posture. **5 TDD rows RED-first all green** (`tests/peppol/test_transmission_uen_gate_p251.py`).

### 3. The strict calculate serializer

`POST /gst/calculate/` refuses unknown body-field NAMES with the typed 400 naming the offending key and the accepted set — never the silent drop that computed a plausible-but-wrong statutory answer (the audit's `is_inclusive` probe). **2 TDD rows RED-first all green** (`tests/gst/test_calculate_strict_fields_p251.py`).

## The corpus re-pin

The manifest P251/session_508 (4404/1343/86, badge 5833); 35+ test modules re-pinned (the census 48/157, the header v1.2.86); the docker health contract's fakes + pins; the runner expect-lines (4404/1343/86 + the census 48/157); the z-summary (live counts + the P250/P251 wave entries); the README badge + the database cell v1.2.86; the AGENTS/PAD header matrices + Key Metrics + version cells 3.99.84; the CHANGELOG 3.99.84; the API guide's P251 addendum (the real dispatch route `documents/{id}/send-invoicenow/` — the routes gate caught my own invented route); the TOKEN_THEFT_RUNBOOK §3.3 (the ≤15-minute window is CLOSED for the logged-out lineage); the poster's figures.

## The live proofs

- The demo substrate re-seeded through the real flows: register → the outbox token → `verify-email/confirm` → login → create the org. **The strict-serializer refusals observed LIVE on my own first two attempts** (`currency_code`, then `industry` — both answered the typed unknown-field 400, exactly the Module C contract).
- The screenshots **2919-2926** under `docs/screenshots/`: the dashboard, reports, invoices, ledger, banking, settings, the mobile nav OPEN at the 375px viewport + navigated (the 51st consecutive mobile-nav proof; the Tailwind v4 standalone-`translate` discipline holding).
- The vitest/tsc/eslint gates re-certified at 1343/1343/165 files, exit 0.

## The register after the wave

The logout-scoping row is **CLOSED** (the register's last design row landed). The dev/demo-posture family stays **IGNORED** per the owner's standing instruction (the z_sandbox dev/demo environment is unchanged).
