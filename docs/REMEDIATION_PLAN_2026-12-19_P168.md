# REMEDIATION PLAN — P168 (2026-12-19, session 344)
## The invoicing app's mypy-0 closeout (15 raw) + the banking serializers family (46 raw) — the typing-sprint family's seventh rung

| Item | Value |
|---|---|
| Input | The P167 plan's §7 forward register ("the invoicing services/serializers layer [the views' own upstream — its own file-family sprint]" · "the test-file remainder") + the session-345 record (the owner's saved P167 log at `ad6cc40d`, over the pushed `ff4d8c2c`). `skills/` excluded. NO new standing ask this cycle (the docker/ trixie re-base landed P167). NO schema rung: **v1.2.44 HOLDS, the census stays 39/129/34** |
| Base | `ad6cc40d` (the owner's session-345 commit over the pushed `ff4d8c2c`) |
| Doctrine | The P162–P167 typing doctrine, unchanged: an annotation is a claim about EXISTING code, never a behavior change — the 2931-test suite polices live. All fixes at the source, never `# type: ignore`; the honest guard over the fabricated sentinel. The ratchet's rule: shrink-only, re-pin AFTER via `--update-baseline`. **The P165–P167 lessons live: the bare ruff gate re-runs IMMEDIATELY after every import edit; stub-only symbols under TYPE_CHECKING; `from __future__ import annotations` at the file head when needed; the measurement itself must be reproducible (the P167 normalized-basis correction — the docs claim ONLY the pinned raw ratchet)** |
| Standing gate at base | pytest **2931** (re-verified this session, first-run clean) · vitest **1075/1075** · tsc 0 · eslint 0 · ruff 0 (both gates) · mypy ratchet **raw 216** (the P167 pin; the only claimed basis) · mobile-nav 17/17 (verdict #134) · e2e:full 86/86 · rls_smoke 13/13 (the P167 records) |

---

## 0. The slice's honest scope (measured at `ad6cc40d`)

Two rows measured live, both SMALLER than the register's estimate:

**(a) The invoicing app — 15 raw to mypy-0.** P167 cleared the views
(32 raw); the register's "services/serializers layer" measured:
`tests/test_peppol_integration.py` **8** (6 `no-untyped-def` on
fixtures/helpers + 2 `union-attr` at line 100 —
`OrganisationPeppolSettings | None` attribute access) · `tasks.py`
**5** (the `@app.task` untyped-decorator chain: the decorated function
+ the `no-untyped-call` into `_send_invoice_email` + one bare def) ·
`services/contact_service.py` **2** (`no-untyped-def` args). The
prize: **the whole invoicing app joins core, gst and journal at
mypy-0** — the fourth app fully typed.

**(b) The banking serializers family — 46 raw.** The next biggest
non-test family in the ratchet scope: `bank_account.py` 16 ·
`payment.py` 15 · `bank_transaction.py` 10 · `allocation.py` 5. Class
census: **41 `no-untyped-def`** (the mechanical leg) + **15
`type-arg`** (the generic-parameterization leg —
`ModelSerializer[Payment]` / `Serializer[dict[str, Any]]`, the
journal-serializers precedent, already the codebase's established
form) + 1 `no-any-return` (bank_account 58: `Returning Any from
function declared to return "str | None"` — read the body; the honest
fix is an explicit str() or a real annotation at the source) + 1
union-attr + 1 untyped-decorator + 1 no-any-return in the payment
file — measure each before touching.

**Scope boundary (stated honestly):** the ratchet's SCOPE is
`["apps", "common", "config"]` (read live from
scripts/mypy_ratchet.py) — the TOP-LEVEL `tests/` tree (4486 raw) sits
OUTSIDE the pinned gate and is NOT this sprint's target; only the
in-ratchet `apps/*/tests/` files count. The banking app's own
non-serializer residual (views cleared P167? NO — banking views are
NOT yet typed: the family split is serializers-first this sprint,
registered forward) — measure before writing the plan's claim.

## 1. Leg A — the invoicing closeout (15 → the app's mypy-0)

TDD: the invoicing family suites green BEFORE (the contract), then:
1. `test_peppol_integration.py`: the 6 fixture/helper defs
   (`-> None` / the fixture's return type — the pytest-stubs'
   `FixtureFunctionMarker` shape; check how the already-typed test
   families in apps/journal/tests or apps/core/tests annotate
   fixtures — copy the ESTABLISHED form, never invent) + the 2
   union-attrs at line 100 (the honest narrow: `settings = ...; if
   settings is None: ...` OR the assert — check the repo's test-file
   convention for narrows, `assert x is not None` is the standard
   pytest idiom and `--strict` allows it in tests via the existing
   per-file ignores if any).
2. `tasks.py`: the celery `@app.task` decorator chain — read the
   app's task-file precedents (apps/core/tasks.py has 2 raw — NOT a
   precedent; check apps/peppol/tasks.py's shape: it has 5 raw too —
   so the celery typing precedent may NOT exist yet; if so, the
   honest form is `@app.task` with explicit annotations INSIDE the
   decorated function and the `_send_invoice_email` helper typed
   (which kills the no-untyped-call). The untyped-decorator finding
   itself: celery's stubs — if `celery[typedecl]` is not installed
   the decorator is untyped; check pyproject's celery extra BEFORE
   inventing (install-list first, then annotate; the finding's honest
   fix may be the missing stub package, NOT a code change).
3. `contact_service.py`: 2 bare defs (args) — the mechanical leg.

## 2. Leg B — the banking serializers family (46)

TDD: the banking family suite green BEFORE, then:
1. **The type-arg leg** (15): every serializer class gains its
   generic parameter — `ModelSerializer[<Model>]` /
   `Serializer[dict[str, Any]]` — the journal precedent, pure
   annotation, zero behavior change.
2. **The no-any-return at bank_account 58** — read the body first;
   if it returns a `getattr` chain or an ORM value, the honest fix is
   an explicit `str(...)` wrap or the true return annotation.
3. **The union-attr + the mechanical defs** (41) — the AST pass (the
   saved P166/P167 method), per-file, with the bare ruff gate
   immediately after each import edit.

## 3. The ratchet re-pin + the register

After the legs: the raw count re-measured; the baseline re-pinned via
`--update-baseline` (after, never before). Expected shrink: raw
216 → ~155 (−15 invoicing −46 banking serializers). The claims
carry ONLY the pinned raw basis (the P167 doctrine).

## 4. The verification matrix (the sprint's standing gate)

pytest **2931 unchanged** · vitest **1075/1075 unchanged** · tsc 0 ·
eslint 0 · ruff 0 both gates · mypy raw **re-pinned at the measured
count** · e2e:full **86/86** · rls_smoke 13/13 · translate PASS · env
sweep zero drift · mobile-nav 17/17 (verdict **#135**) · the corpus
gate 8/8 (the manifest + badge **4092 unchanged** — the typing sprint
adds zero tests by design) · the Docker batch gates PASS (P110 suite
+ the mirror's static contract) · the fresh-load honest (NO schema
rung — v1.2.44 HOLDS, the census 39/129/34).

## 5. Forward (registered, not executed)

1. **The banking app's non-serializer residual** (views + services —
   measured after this sprint, registered as its own family).
2. **The pdpa_service + core serializers family** (16 + 13 + 11 raw
   — the next-biggest non-test rows in the ratchet scope).
3. **The in-ratchet apps/*/tests/ families** (banking 74-file
   test_payment_deposit_posting_p48 etc.) — a dedicated test-typing
   sprint, after the product code.
4. **The standing product decisions** (the OVR catalogue + the myTax
   ADR rows — unchanged).
