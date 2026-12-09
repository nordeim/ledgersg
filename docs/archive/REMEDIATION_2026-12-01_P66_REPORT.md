# LedgerSG — Remediation Report P66: The Dead Rate-Limit Security Matrix (4 Never-Executing Tests, 3 Never-Runnable As Written)

**Date executed:** 2026-12-01 (session 152) · **Report:** this file, written the same session
**Plan:** `docs/REMEDIATION_PLAN_2026-12-01_P66.md` · **Base:** `94b87e1f` (the user's session-151 log commit over the P65 pushes)
**Sandbox path:** a SHALLOW recycle — the lightest class yet: the repo, PG (binaries + data dir + socket), Redis, the backend venv, node_modules AND the :3000 web server all SURVIVED; only the two daemonised backends died. The recovery was their re-daemonisation (:8000, :8001 as `ledgersg_app`) + the substrate reset — and every P65 baseline number reproduced exactly BEFORE any change.

---

## 1. The executed fixes (all TDD, RED-first)

### P66-M1 (High — the headline): the dead rate-limit security matrix — closed (every defect proven by execution, every fix executed green)

**The finding (the audit's own live probes):** the suite's `1219 passed, 5 skipped` hid **4 dead tests** — all hard-skipped since their writing, none executing anywhere:

- **(a) `test_register_rate_limit_5_per_hour`** — hard-skipped "Requires Redis running" while Redis is the testing cache backend itself (`config/settings/testing.py:84` → `redis://localhost:6379/1`, UP in the sandbox AND as the CI `redis:7` service, `ci.yml:74–79`). Executed live this session: **201/400 ×5 then 429 on the 6th** — the test PASSES once actually run.
- **(b) `test_login_rate_limit_10_per_minute`** — same shape: **401 ×10 then 429 on the 11th** — PASSES once run.
- **(c) `test_banking_endpoints_throttled`** — never-runnable as written, **four latent defects each executed/proven live**:
  1. a nonexistent URL — `/api/v1/orgs/{id}/banking/accounts/` (404 live); the real route is `/api/v1/{org_id}/banking/bank-accounts/`;
  2. a pre-constraint-era `BankAccount` payload — omitted the NOT-NULL `gl_account` (IntegrityError) and violated `bank_account_paynow_type_check` (the P9 nullable-PayNow contract: `paynow_type=None` required; IntegrityError);
  3. the never-could-pass root cause — **DRF binds BOTH `throttle_classes` (`rest_framework/views.py:111`) and `THROTTLE_RATES` (`rest_framework/throttling.py`, read by `SimpleRateThrottle.get_rate`) as IMPORT-TIME class attributes** — the test's `@override_settings(REST_FRAMEWORK=...)` reloads DRF's `api_settings` but cannot rebind the already-imported class attributes (proven: with the override alone, all 6 requests return 200 — no throttle ever fires; patching only one side raises `ImproperlyConfigured: No default throttle rate set for 'user' scope`, a 500);
  4. no counter isolation — the rate-limit counters persist in the shared Redis db1 with **TTL = the window duration** (measured live: the register 5/hour key `:1:ratelimit<md5>` carried TTL 3586s) — a second suite run within the window would 429 request 1. The key shapes measured live: `:1:ratelimit<md5>` (django-ratelimit, NO separator, db-number-prefixed) and `:1:throttle_user_<id>` (DRF) — the flush globs must be UNanchored (`*ratelimit*` / `*throttle*`; a `ratelimit:*` anchor misses the `:1:` prefix — made and caught live this session).

**The fix (all shapes executing green):**
- **(a)/(b):** the hard skip → the conditional `requires_redis` skipif (the cache-backend ping — skips only on genuine unreachability; the CI `redis:7` service runs them) + the `_flush_rate_limit_keys()` isolation (the unanchored globs) + a unique register email per run; the assertion bodies unchanged.
- **(c):** rewritten on the proven design — the double monkeypatch (`BankAccountListView.throttle_classes = [UserRateThrottle]` + `UserRateThrottle.THROTTLE_RATES = {"user": "5/minute"}`, pytest.MonkeyPatch auto-restores), the real URL, the conftest fixtures (`auth_client` / `test_organisation` / `test_accounts`), the constraint-true payload (`gl_account=test_accounts["1200"]`, `paynow_type=None`), and the counter flush. The atrophied local fixtures (`test_org` — which violated the current `chk_gst_consistency` schema constraint, another never-run artifact — plus `test_user`/`authenticated_client`/`api_client` duplicates) were retired in favor of the conftest's maintained ones.
- **(d) `test_trial_balance_contract`** — the STALE skip removed (its documented `coa.account_balance` view dependency was retired in P0/A-3; `AccountService.get_trial_balance` aggregates `journal.line ⋈ journal.entry` directly — verified in code and the body passes unchanged).
- **The standing gate (CI-wired the day it is born):** `tests/security/test_no_dead_skips_p66.py` — an AST walk of the tests tree asserting NO unconditional `@pytest.mark.skip` may land again (the sanctioned shapes — `skipif` and the runtime `pytest.skip(...)` — are proven tolerated by the gate's own parametrized self-tests; the dead shape is proven flagged). **RED: the walk found the 4 dead skips on the base tree → GREEN: 6/6 with zero findings.**

**The executed proofs:** the full suite **1219P/5S → 1229P/1S** (the only remaining skip is the registered H-08 send_invoicenow deferral), **two consecutive full-suite runs** — the cross-run isolation proof (the register counter's 3600s TTL would otherwise have 429'd run 2's first request). The register/login/throttle 429s are now pinned by executing tests wherever the cache backend is live — including CI's redis:7 service (reasoned with direct evidence: the tests are pytest files in the backend-tests job's suite, the exact mechanism the P63 wiring probes pin).

### P66-M2: the registered flake — closed (the auth-provider-session timing sensitivity)

The P65 report's registered observation (one transient 2-failure coverage run; green in isolation since). The file's own convention on its mount-time checks is an explicit `{ timeout: 3000 }`; the six later `waitFor` calls sat at the 1s default — the margin that produced the transient failures under v8 instrumentation load. The fix: the explicit `{ timeout: 3000 }` on all six (lines 186–201, 242–256, 308–316). The file green in isolation (3× this session before + 1× after the change) and in the full coverage run (twice, the standing verification convention).

### P66-M3: the corpus truth pass + the honest badge arithmetic

DEPLOYMENT.md: §7's expected count **1219P/5S → 1229P/1S** with the full count genealogy; §9's rate-limit spot-check now notes the 429 contracts are pinned by executing tests (CI's redis:7 included); §16's revision history records the P66 walk. The API guide's P66 addendum (no API-surface change; the counter-persistence operational note for double-runs). The `.env.example` zero-drift sweep re-executed live (backend 18 keys exactly covering the settings reads; web 2 live variables) + the P66 entry. The corpus: README (the Frontend row's stale P23/P25-era counts corrected to the live truth — **786 unit + 53 e2e (15 always-green + 38 backend-gated)** — and the badge computed truthfully end-to-end for the first time: **2068 = 1229 backend + 786 vitest + 53 e2e**; the Backend row 1219 → 1229; the Overall row P0–P65 → P0–P66; the P66 milestone section), CLAUDE.md 2.63.0 → 2.64.0 + the status prepend, AGENTS.md's status header (the P66 story prepended; the P65/P64 stories preserved byte-identically), `ledgersg_SKILL.md` 2.47.0 → 2.48.0 + project_state, PAD 3.52.0 → 3.53.0 + the P66 note.

## 2. The P66 gate (measured on the remediated tree, every number executed)

pytest **1229P/0F/1S** (two consecutive runs — the cross-run isolation proof) · the p62 probe **5/5** · the p63 probe **4/4** · the no-dead-skips gate **6/6** (NEW) · `make lint-mechanical` 0 · `make lint-scripts` 0 · `make lint-mypy` **859/859** · ruff production 0 · ruff tests E501 0 · vitest **786/786 (94 files)** + `test:coverage` exit 0 at the P65 per-glob ratchet (two consecutive runs) · tsc 0 · eslint 0 · `npm run build:server` green + **prod-CSP 5/5** · e2e:full **53/53** · the no-backend CI shape **15P/38S** with both backends stopped · rls_smoke **13/13 as `ledgersg_app`** · **mobile-nav 17/17 + the translate probe PASS** (the standing concern: working as expected, NO TailwindCSS v4 bug — the THIRD consecutive sprint of live proof) · `make substrate-reset` **RESET OK (canonical 12/0/1417.00)** · 8 screenshots (480–487) DOM-truth asserted + pixel-verified · the `.env.example` zero-drift sweep (backend 18 keys; web 2 live variables; the P66 entry logged).

## 3. The screenshots

8 captures on the reset canonical substrate (`docs/screenshots/480-487_*_session152.png`): the standing set — the credit-note canonical substrate, the invoices canonical set, the GST F5 computed, the aged-AR netted at 1,417.00, the trial balance, the dashboard canonical mirror, the banking truthful-empty, and the open mobile nav (375px) — each with its truth markers verified in-DOM before capture and the pixel content verified (1280×800 / 375×667, non-blank, unique md5 per file).

## 4. What P66 deliberately did not do (the carry-forward)

- **INFO-48-1** (the persisted-recognition-state schema addition) + **INFO-48-2** (the currency-allocation model) — the migration-weight product decisions, registered and carried again.
- The inherent app-witness residual (the P65 honest limit — fabricated events about reachable subjects, bounded to the subject's own org) — unchanged; the DB layer cannot close what the app layer alone witnessed.
- The registered H-08 send_invoicenow deferral keeps its legitimate runtime skip (the sanctioned shape — the only remaining skip in the suite).
- The standing P21–P65 carry-forward register otherwise unchanged.

## 5. Confidence labels

- The four dead tests and every latent defect of the throttle test: **proven by execution** (each executed live this session — the probes, the IntegrityErrors, the ImproperlyConfigured, the 404 route check, the key-shape/TTL measurements, the passing bodies).
- The remediation: **proven by execution** (the gate RED 4-finding → GREEN 6/6; the suite 1229P/1S twice; the four tests green in the suite).
- The CI-green claim for the rate tests: **reasoned with direct evidence** — pytest files in the backend-tests job's suite (the mechanism the P63 wiring probes pin); the redis:7 service is documented in ci.yml and the tests run wherever the cache backend answers.
- The mobile-nav verdict: **proven live** (17/17 + translate PASS, the standing set re-executed on the remediated tree).
- The corpus counts: **proven by execution** (the suite/vitest/e2e numbers re-measured this session; the badge arithmetic recomputed: 1229 + 786 + 53 = 2068).
