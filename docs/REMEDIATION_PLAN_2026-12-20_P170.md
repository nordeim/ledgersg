# REMEDIATION PLAN — P170 (2026-12-20, session 346)
## The product-code non-test CLOSEOUT (98 raw, 39 files → 0) — the typing campaign's ninth rung: the product code goes mypy-0

| Item | Value |
|---|---|
| Input | The P169 plan's §5 forward register: "the banking non-test quick-leg (bank_account_service 4 raw) · the small common rows (pagination 3 · views 3 · decimal_utils 2 · db/backend 2)". Live-measured at `e656fa34`: those rows are real but the non-test remainder spans **98 raw across 39 files** — the register's rows under-counted; this sprint closes them ALL. `skills/` excluded. NO new standing ask this cycle. NO schema rung: **v1.2.44 HOLDS, the census stays 39/129/34** |
| Base | `e656fa34` (the owner's session-349 commit over the pushed `c5d70935`) |
| Doctrine | The P162–P169 typing doctrine, unchanged: an annotation is a claim about EXISTING code, never a behavior change — the 2931-test suite polices live. All fixes at the source, never a stale `# type: ignore`; the honest guard over the fabricated sentinel. The ratchet's rule: shrink-only, re-pin AFTER via `--update-baseline`. The P165–P169 lessons live: the bare ruff gate re-runs IMMEDIATELY after every import edit; DRF `validate_x`'s value is whatever ITS field delivers (never a default — read the field); `ModelSerializer[<Model>]` generics from each file's OWN Meta.model; the UUID-pk coercion lesson (P169: NEVER int()-coerce a JWT claim into an ORM lookup — the verbatim value + a typed local); claims carry ONLY the pinned raw ratchet |
| Standing gate at base | pytest **2931** (re-verified this session, first-run clean) · vitest **1075/1075** · tsc 0 · eslint 0 · ruff 0 (both gates) · mypy ratchet **raw 98** (the P169 pin) · mobile-nav 17/17 (verdict #136) · e2e:full 86/86 · rls_smoke 13/13 (the P169 records) |

---

## 0. The slice's honest scope (measured at `e656fa34`)

The register's quick-leg rows, live-corrected: the non-test
remainder is **98 raw across 39 files** — closing ALL of them makes
the product code (`apps/*/` minus tests + `common/` + `config/`)
**mypy-0**, the campaign's milestone before the dedicated test-typing
sprint. The families:

| Family | Raw | Notes (verify per-site at execution) |
|---|---|---|
| `apps/peppol/services/xml_mapping_service.py` | 11 | the biggest single file — the XML mapping surfaces |
| `apps/coa/serializers.py` | 6 | generics + a ReturnDict/list shape |
| `apps/peppol/tasks.py` + `acknowledgement_service.py` + `ap_storecove_adapter.py` + `serializers.py` + `ap_adapter_base.py` | 14 | the peppol app's non-test tail |
| `config/settings/production.py` | 4 | the production settings module (1c-adjacent) |
| `common/middleware/audit_context.py` + `common/db/routers.py` + `common/views.py` + `common/pagination.py` + `common/decimal_utils.py` + `common/db/backend/base.py` + `common/renderers.py` + `common/models.py` | 17 | the small common rows (the register's own) |
| `apps/reporting/services/aged_service.py` + `apps/journal/services/journal_service.py` + `apps/gst/services/tax_code_service.py` | 10 | the typed apps' service tails |
| `apps/banking/services/*` | 7 | bank_account 4 (the register's row) + reconciliation 3 |
| `apps/core/*` (models ×5 · views ×2 · services ×4 · urls ×3 · authentication · tasks · serializers/audit_log) | 21 | the core app's own tail (the P169 sibling rows) |
| `apps/coa/services.py` | 3 | two defs + an attr-defined |

**Out of scope (stated honestly):** `apps/*/tests/` (the dedicated
test-typing sprint — the next sprint, ~900 raw); the top-level
`tests/` tree (outside the ratchet scope, unchanged).

## 1. Leg A — peppol (14) + coa (9)

The peppol app's non-test tail (xml_mapping 11 the biggest) + the
coa serializers/services. Read each body; the XML surfaces are
lxml-element territory (the override-1b class lives in pyproject for
the lxml imports — check per-site).

## 2. Leg B — common's eight files (17) + config (4)

The register's own small rows: pagination · views · decimal_utils ·
db/backend · routers · audit_context · renderers · models, then the
production settings module (the 1c-adjacent file — read whether
it's the star-import class again).

## 3. Leg C — the typed apps' service tails (10) + banking (7)

aged_service · journal_service · tax_code_service + the banking
quick-leg (bank_account_service 4 + reconciliation_service 3).

## 4. Leg D — core's own tail (21)

models ×5 (organisation · organisation_setting · exchange_rate ·
bank_transaction · pdpa_breach_log) · views ×2 (pdpa · auth) ·
services ×4 (organisation_service ×2 · exchange_rate_service ·
breach_screening_service) · urls ×3 (the urlpatterns var-annotated
family) · authentication.py · tasks.py (the unused-ignore cleanup)
· serializers/audit_log.py.

## 5. The ratchet re-pin + the milestone

After the legs: the product code re-measures **0** non-test raw;
the ratchet re-pins at the tests-only count (~4486-equivalent minus
the apps-tests families? NO — the ratchet scope is
`["apps","common","config"]`; after this sprint the pinned count =
the `apps/*/tests/` families ONLY). Expected pin: raw 98 → the
apps-tests total (measured at execution — ~1,571 by the P168
register: banking 324 · peppol 305 · reporting 225 · the rest). The
milestone claim: **the product code is mypy-0**.

## 6. The verification matrix (the sprint's standing gate)

pytest **2931 unchanged** · vitest **1075/1075 unchanged** · tsc 0 ·
eslint 0 · ruff 0 both gates · mypy raw **re-pinned at the measured
tests-only count** + the product-code 0 claim (a two-line gate) ·
e2e:full **86/86** · rls_smoke 13/13 · translate PASS · env sweep
zero drift · mobile-nav 17/17 (verdict **#137**) · the corpus gate
8/8 (the manifest + badge **4092 unchanged** — the typing sprint
adds zero tests by design) · the Docker batch gates PASS · the
fresh-load honest (NO schema rung — v1.2.44 HOLDS, the census
39/129/34).

## 7. Forward (registered, not executed)

1. **The test-typing sprint** (the in-ratchet `apps/*/tests/`
   families: banking 324 · peppol 305 · reporting 225 · the rest —
   the ONLY remaining rows after this sprint's milestone).
2. **The standing product decisions** (the OVR catalogue + the
   myTax ADR rows — unchanged).
