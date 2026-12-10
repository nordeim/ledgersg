# REMEDIATION PLAN — P169 (2026-12-20, session 345)
## The core/common non-test remainder (66 raw, six files) — the typing-sprint family's eighth rung

| Item | Value |
|---|---|
| Input | The P168 plan's §5 forward register ("the pdpa_service + core serializers family [16 + 13 + 11 raw — the next-biggest non-test rows in the ratchet scope]"). `skills/` excluded. NO new standing ask this cycle. NO schema rung: **v1.2.44 HOLDS, the census stays 39/129/34** |
| Base | `dbf442e1` (the owner's session-347 commit over the pushed `38497daa`) |
| Doctrine | The P162–P168 typing doctrine, unchanged: an annotation is a claim about EXISTING code, never a behavior change — the 2931-test suite polices live. All fixes at the source, never `# type: ignore`; the honest guard over the fabricated sentinel. The ratchet's rule: shrink-only, re-pin AFTER via `--update-baseline`. The P165–P168 lessons live: the bare ruff gate re-runs IMMEDIATELY after every import edit; DRF `validate_x`'s value is whatever ITS field delivers (never a default — read the field); `ModelSerializer[<Model>]` generics from each file's OWN Meta.model; claims carry ONLY the pinned raw ratchet |
| Standing gate at base | pytest **2931** (re-verified this session, first-run clean) · vitest **1075/1075** · tsc 0 · eslint 0 · ruff 0 (both gates) · mypy ratchet **raw 162** (the P168 pin) · mobile-nav 17/17 (verdict #135) · e2e:full 86/86 · rls_smoke 13/13 (the P168 records) |

---

## 0. The slice's honest scope (measured at `dbf442e1`)

The register's row, live-measured: the core/common non-test
remainder is **66 raw across six files** — the next-biggest non-test
rows in the ratchet scope, all registered:

| File | Raw | The families (to verify per-site) |
|---|---|---|
| `apps/core/services/pdpa_service.py` | 16 | the pdpa sweep/retention service — defs + likely date/Decimal surfaces |
| `apps/core/serializers/auth.py` | 13 | the auth-surface serializers — register/login/token flows (the P164 auth-surface doctrine's own file) |
| `common/exceptions.py` | 12 | the repo's ONE exceptions module — defs + generics |
| `apps/core/serializers/pdpa.py` | 11 | the pdpa request/consent serializers |
| `common/middleware/tenant_context.py` | 8 | the P163 tenant-context file's residual |
| `apps/core/services/breach_log_service.py` | 6 | the breach-clock service |

**Out of scope this sprint (stated honestly):** `apps/banking/tests/`
(the 324-raw test family — the register's dedicated test-typing
sprint, AFTER the product code); the banking app's ONE non-test
residual `bank_account_service.py` (4 raw — a P170 quick-leg
candidate); the small test rows in core/common tests (26+18+5).

## 1. Leg A — pdpa_service + the pdpa serializers (27)

TDD: the pdpa/breach family suites green BEFORE, then the per-site
honest shapes. This is the PDPA compliance core — the annotations are
claims about the data-retention sweep, consent records and breach
logs. Read each def's body before annotating (the P168 lesson: never
a default; the field/body tells the truth).

## 2. Leg B — the auth serializers (13)

The P164 auth-surface doctrine's own family: register/login/token
serializers. The DRF surfaces' true shapes per field (the P168
lesson); the user-union narrow doctrine (P165/P166) where the
IsAuthenticated gate applies.

## 3. Leg C — common's three files (22)

`common/exceptions.py` (12 — the repo's ONE exceptions module; the
honest form: the exception classes' own `__init__` signatures and the
message/param surfaces); `common/middleware/tenant_context.py` (8 —
the P163 file's residual); `common/pagination.py` if it is in the
measured set (3 — read at execution).

## 4. Leg D — breach_log_service (6)

The breach-clock service — the P131 seam's service layer. Same
per-site doctrine.

## 5. The ratchet re-pin + the register

After the legs: raw re-measured, re-pinned via `--update-baseline`.
Expected shrink: raw 162 → ~96 (−66). The claims carry ONLY the
pinned raw basis.

## 6. The verification matrix (the sprint's standing gate)

pytest **2931 unchanged** · vitest **1075/1075 unchanged** · tsc 0 ·
eslint 0 · ruff 0 both gates · mypy raw **re-pinned at the measured
count** · e2e:full **86/86** · rls_smoke 13/13 · translate PASS · env
sweep zero drift · mobile-nav 17/17 (verdict **#136**) · the corpus
gate 8/8 (the manifest + badge **4092 unchanged** — the typing sprint
adds zero tests by design) · the Docker batch gates PASS · the
fresh-load honest (NO schema rung — v1.2.44 HOLDS, the census
39/129/34).

## 7. Forward (registered, not executed)

1. **The test-typing sprint** (the in-ratchet `apps/*/tests/`
   families: banking 324 · peppol 305 · reporting 225 · core/common
   test rows 49) — the dedicated sprint, now that the product code's
   non-test remainder is nearly closed.
2. **The banking non-test quick-leg** (`bank_account_service.py`
   4 raw + any stragglers — the banking app's own closeout to
   join the four fully-typed apps).
3. **The small common rows** (pagination 3 · views 3 ·
   decimal_utils 2 · db/backend 2 — a quick-leg batch).
4. **The standing product decisions** (the OVR catalogue + the myTax
   ADR rows — unchanged).
