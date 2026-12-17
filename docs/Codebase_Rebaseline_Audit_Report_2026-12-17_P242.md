# LedgerSG — Codebase Re-baseline Audit Report (P242, the remediation agent's fresh-eyes pass over the never-externally-audited P236–P241 era)

| Field | Value |
|---|---|
| Report date | 2026-12-17 (UTC+8) |
| Mode | **Mode C — audit/review.** No LedgerSG source, schema or test was modified during the audit phase; the two validated fix rows landed afterwards under `docs/REMEDIATION_PLAN_2026-12-17_P242.md` (TDD-first), and are noted here as dispositions. |
| Author / posture | The remediation agent (the P236–P241 waves' author). **This is NOT an external independent audit** — it is the fresh-eyes re-baseline the session-497 record recommended for the register-closure epoch. A fresh external independent round (the `Independent_Code_Review_Audit_Report_*` convention, other models) remains the owner's option and is recommended before any production-credential posture. |
| Repository / HEAD audited | `git@github.com:nordeim/ledgersg.git` @ `9686e630` (my P241 wave at `d1f0da1c`; `9686e630` is the owner-side session_497.md log commit) |
| Schema audited | `apps/backend/database_schema.sql` **v1.2.80**, 11,000+ lines (the external reports' baseline: v1.2.76 — **four rungs and five waves have landed since, none externally audited: the audit's own scope**) |
| Live environment | The z_sandbox dev stack (PG 17 rootless :5432 · Redis :6379 · backend :8000 · app-role RLS server :8001 · web :3000), both live DBs carrying the v1.2.80 rung |
| Waves since the external baseline | P236 (the v1.2.77 DB-invariant backstops), P237 (the strict filing profile + W11), P238 (M04-deeper, the F8 auto-include compute), P239 (M05-deeper, the settlement-allocation ledger, v1.2.78), P240 (M06-deeper, the UEN claim lifecycle, v1.2.79), P241 (M07-deeper, the break-glass record, v1.2.80) |
| Audit skills applied | The repo's own `skills/skills-catalog.md` conventions: the code-review-and-audit discipline, the verification protocol (no un-executed claim), the tdd discipline for the fix rows |
| **Determination** | **The remediated tree holds.** The never-audited surface is materially sound (RLS forced, definer hygiene, compute-only read doctrine, idempotency-first seams, append-only triggers, typed refusals). TWO new Medium rows were found and proven by execution — both landed in-wave (P242). No regression found across the four rungs. The dev/demo-posture family stays IGNORED per the owner's standing instruction. |

> Engineering review, not legal advice, IRAS certification, or a penetration test. Confidence labels: **Verified** (executed/observed this round), **Reasoned** (inferred from code, not executed), **Assumed**, **Unverifiable**. The two tunnel mirrors (`ledgersg.jesspete.shop` / `ledgersg-api.jesspete.shop`) are the INTENTIONAL z_sandbox dev/demo environment — every dev-status / demo-credential finding against them is out of scope per the owner's standing instruction.

---

## 0. Executive summary

### 0.1 Findings by severity (this round, deduplicated by root cause)

| Severity | Count | IDs |
|---|---:|---|
| Critical | 0 | — |
| High | 0 | — |
| Medium | 2 | RB1 (NEW — the break-glass one-live-record DB backstop), RB2 (the Y18 breach-flag cutoff residual, re-validated live) |
| Low | 0 | — |
| Informational | 2 | RB-I1 (the P144 f-string sweeper invocation — documented tradeoff), RB-I2 (the `ensure_uen_available` blank-vs-NULL UNIQUE nuance — documented deferred debt) |
| **Total** | **4** | Both Medium rows **landed in-wave (P242, TDD-first)** |

### 0.2 Headlines

1. **The never-audited surface is materially sound.** The P236–P241 era (~3,240 inserted app-code lines + four schema rungs) was swept with the four external reports' own defect classes as the checklist: every check green — RLS enabled AND forced on all three new tables (Verified live), 10 SECURITY DEFINER functions with 0 PUBLIC EXECUTE (Verified live), the compute-only read doctrine holding at both GET position reads (the P144 rider), the idempotency-first read order at both payment seams, the append-only allocation trigger, the strictly-positive money CHECKs, the typed-refusal vocabulary, the critical audit rows, the P150 grandfather default preserving every e2e journey.
2. **One NEW Medium finding, proven by execution (RB1):** `core.filing_break_glass`'s own comment asserts "One live record per org" but the DDL never enforces it — a rolled-back direct-SQL double-INSERT proved two ACTIVE rows land for one org (the V2/V3 class: a service-level invariant without its DB backstop, against the repo's own P234/P235 doctrine). **Fixed in-wave:** the v1.2.81 partial-unique index rider (the census HOLDS 45/150 — an index adds neither a table nor a policy) + the typed `break_glass_already_active` catch at the create seam.
3. **One standing register row re-validated live and closed (RB2 = Y18):** the breach-flag residual — the flag trio stamps `breach_alerted_at` + `password_reset_required_at` but not the `access_revoked_before` cutoff; a pre-flag access token answered **200** at `GET /api/v1/auth/me/` on the unfixed tree (Verified by execution). **Fixed in-wave:** the seventh lifecycle event stamps the cutoff in the flag's atomic write; the discovery login survives BY CONSTRUCTION (`screen_login` runs before `generate_tokens` — the fresh mint post-dates the stamp's second), every other device's pre-flag token dies.
4. **No regression across the four rungs.** The removed-lines scan of the v1.2.77–v1.2.80 schema diff shows only reformat-class removals (the audit-vocabulary block rewrites; the balance-trigger comment replacement) — every removed token (`IGDS_APPROVAL_DECLARED`/`_WITHDRAWN` ×14, `MFA_DEVICE_OPERATOR_UNLOCK` ×12, the `('gst','reminder_delivery')` whitelist pair) re-verified present in the current file.
5. **The prior-resolution matrix is now almost entirely CLOSED/IGNORED/REGISTERED** (§5): the four reports' ten OPEN rows from their reconciliation era have all landed (settlement P239, UEN P240, filing governance P237/P241, token TTL P229/P230, health provenance P236-B8) or are BY-DESIGN (`chk_box18/20`) or IGNORED (the dev/demo-posture family). What remains REGISTERED is owner-scope (branch protection) or documented structural debt (Y17, the UX/scope notes).
6. **The standing gates all hold on the current tree** (re-run this session, before any change): pytest **4280/4280** · vitest **1316/1316** · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + tests ratchet 3432/3432 · rls_smoke **17/17** · env sweep 46/47/0 + 1/2/0 · Docker health self-test PASS · **e2e:full 86/86 — the 41st consecutive mobile-nav live proof, NO TailwindCSS v4 bug** (the `P23/FE-M1` standalone `translate` transition property intact at `shell.tsx:282-293`; CSS-first `@theme`; no legacy config file).
7. **Dependency health:** `npm audit` — 0 vulnerabilities (production and dev trees); `pip check` — no broken requirements.

---

## 1. Verification and honesty ledger

| # | Activity | Method | Result |
|---|---|---|---|
| 1 | Workspace refresh + the full record re-read | `git pull` (brought `session_497.md`); the core docs + session_494/496/497 + the P240/P241 plans + CHANGELOG/worklog heads | Every documented status row confirmed against the tree (badge 5682, census 45/150, v1.2.80, manifest 4280/1316/5644→5682) |
| 2 | The last wave validated FIRST (the standing doctrine) | The full gate matrix re-run on the unmodified P241 tree | pytest 4280/4280 (523.7s, bare invocation) · vitest 1316 · tsc/eslint 0 · ruff ×3 0 · mypy ratchets 0/0 + 3432/3432 · rls_smoke 17/17 (the explicit log channel — the auto-discovery lesson re-caught) · env sweep · Docker self-test · e2e:full 86/86 (6.5m) |
| 3 | Daemon currency + census | The org-scoped break-glass route probe on :8000/:8001 (typed 401); the canonical census probe on both live DBs | Both daemons carry P241 code; **45/150 on both live DBs** |
| 4 | The never-audited surface sweep | Full read of `filing_break_glass_service.py` (427 lines), `uen_claim_service.py`'s seams, the `ensure_uen_available` gate, the P239 serializer, the P238/P237 model+MFA diffs; the checklist = the four reports' defect classes | Clean, with two exceptions (RB1/RB2 below); the `f-string` sweeper invocation documented (RB-I1) |
| 5 | Regression assessment | `git diff -U0` over the v1.2.76→v1.2.80 schema, removed lines only | 0 unexplained removals; every removed token re-verified present (reformat-class) |
| 6 | Definer + RLS live census | `pg_proc` PUBLIC-EXECUTE probe; `pg_class` relrowsecurity/relforcerowsecurity | 10 definers / 0 PUBLIC; uen_claim + filing_break_glass + settlement_allocation all enabled AND forced |
| 7 | RB1 live probe | A rolled-back direct-SQL double-ACTIVE INSERT against `test_ledgersg_dev` (the scratch-org temp-table shape) | **Two ACTIVE rows landed** — the finding Verified; rolled back, zero residue |
| 8 | RB2 live probe | A scratch probe user (`@ledgersg.example.sg`, the GC domain), the flag pair stamped exactly as `screen_login` would, the pre-flag access token replayed at `GET /api/v1/auth/me/` | **200** — the finding Verified; the probe user removed, zero residue |
| 9 | Mobile-nav / Tailwind v4 | The source posture re-read + the e2e proof | The `translate` fix intact; CSS-first; 41st consecutive live proof green |
| 10 | Dependency health | `npm audit`; `pip check` | 0 vulnerabilities; no broken requirements |
| 11 | Fix validation (post-audit, in-wave) | The TDD rows of `docs/REMEDIATION_PLAN_2026-12-17_P242.md` | See the plan's Leg D record (the wave's own session doc carries the final matrix) |

---

## 2. Findings — ordered by severity

### RB1 (Medium — NEW this round, Verified by execution) — the break-glass one-live-record invariant has no DB backstop

- **Location:** `apps/backend/database_schema.sql` §P241 (`core.filing_break_glass`); `apps/core/services/filing_break_glass_service.py:create_break_glass`.
- **Description:** The table's own COMMENT asserts "One live record per org", and the service enforces it with an `exists()` gate — but the DDL carries NO partial unique index. Two concurrent creates both pass `exists()` and both commit; a direct-SQL writer or an app-level bug lands two ACTIVE rows silently.
- **Evidence:** The live probe — two `INSERT`s into `core.filing_break_glass` for one scratch org both landed (`active_rows_for_one_org = 2`), rolled back. The same invariant class was externally reported for the journal (LSG11-M02 / LSG15-M02 → P236-B2) and the period window (LSG11-M03 / LSG15-M03 → P236-B2): the repo's own doctrine is "service gates + DB backstop".
- **Impact:** A silent invariant failure: the position read reports one record while `exists()` refuses a fresh emergency; the filing gate picks by ordering alone; the emergency-evidence trail can disagree with itself.
- **Recommended fix (landed in-wave):** The v1.2.81 index rider — `CREATE UNIQUE INDEX … ON core.filing_break_glass (org_id) WHERE status = 'ACTIVE'` (the census HOLDS: an index adds neither a table nor a policy) + the typed `break_glass_already_active` catch converting the race's unique violation (never a 500).
- **Confidence:** Verified (the probe), Reasoned (the race window's mechanics).

### RB2 (Medium — the standing register's Y18 row, re-validated live, closed in-wave) — the breach-flag residual: a flagged user's pre-flag access token rides its TTL

- **Location:** `apps/core/services/breach_screening_service.py:_alert_user` (the stamp write); `auth_service.refresh_access_token`'s P194 block (the presented-refresh blacklist); `apps/core/authentication.py:get_user` (the P229/P230 cutoff gate the flag seam never fed).
- **Description:** The flag trio stamps `breach_alerted_at` + `password_reset_required_at`; the refresh path blacklists the PRESENTED refresh token and refuses rotation — but the `access_revoked_before` cutoff (the P229 tool, stamped by the six lifecycle events) is never stamped at flag time, so every OTHER device's already-minted access token authenticates until TTL expiry (15 min prod / 60 min dev).
- **Evidence:** The live probe — a scratch user's pre-flag access token answered **200** at `GET /api/v1/auth/me/` after the flag pair stamped. The credential is presumed compromised by the service's own doctrine (NIST 800-63B §5.1.1.2 — the `_alert_user` docstring).
- **Impact:** A compromised-credential user's other sessions retain authenticated access for up to one access-TTL window after the flag.
- **Recommended fix (landed in-wave):** The seventh lifecycle event — `_alert_user` stamps `access_revoked_before` in the same atomic `save(update_fields=[…])` (the P179 fail-closed ordering untouched). The discovery login survives BY CONSTRUCTION (`login_user` runs `screen_login` BEFORE `generate_tokens`); the daily sweep's flag (no login in flight) kills every outstanding pre-flag token.
- **Confidence:** Verified (the probe), Reasoned (the discovery-mint ordering — verified at source `auth_service.login_user`).

### RB-I1 (Informational — documented tradeoff, no action) — the P144-mandated f-string sweeper invocation

- **Location:** `filing_break_glass_service._expire_stale` (:102-104).
- **Description:** The sweeper call interpolates `'{org_id!s}'` into the SQL literal instead of a parameter — because the parameterised form rides the extended protocol whose prepared-statement path the P144 read-only savepoint refuses (the P241 live-probe lesson; the P240 zero-params shape).
- **Assessment:** The interpolated value is a server-side `uuid.UUID` (never caller text), the comment documents the constraint, and the repo's own S608 gate does not flag it. No injection surface exists in practice. A future DB-level remedy (an INSERT-free SELECT-only sweeper shape) would remove the deviation; registered as informational, not a defect.

### RB-I2 (Informational — documented deferred debt, no action) — the blank-vs-NULL UNIQUE nuance at the UEN gate

- **Location:** `apps/core/serializers/organisation.py:ensure_uen_available` (the docstring's own disclosure).
- **Description:** `core.organisation.uen` is `VARCHAR(20) UNIQUE` (NULL-able); the ORM writes NULL for blank (no collision), but a direct-SQL writer of `''` collides on the second row. The P10-era decision deferred the wire-contract change to the debt register.
- **Assessment:** No live path collides (the model is `null=True`; blank writes NULL). Documented, unchanged.

---

## 3. Regression assessment (the four rungs since the external baseline)

The external reports' method, re-run: `git diff -U0` over `database_schema.sql` v1.2.76 → v1.2.80, removed lines only. **Zero unexplained removals.** The removals are reformat-class:

| Removed | Disposition |
|---|---|
| `'IGDS_APPROVAL_DECLARED'/'_WITHDRAWN'` lines (×7 blocks) | The vocabulary CHECK block rewrites (the new words interleaved) — both tokens present ×14 in the current file |
| `'MFA_DEVICE_OPERATOR_UNLOCK'` lines (×2 blocks) | Same — present ×12 now |
| `('gst', 'reminder_delivery')` (×1) | The §19 whitelist block rewrite — the pair intact at :6096 |
| The `validate_balance` comment line | The v1.2.77 trigger rewrite (per-(entry,currency) groups) — the P236-B2 TDD rows guard the behavior |
| Schema banner tails | The version ladder (v1.2.77 → v1.2.80), both banners advanced in-step (the V7 lesson holds) |

## 4. The standing families on the current tree (the live proofs)

- **RLS posture:** the three new tables (uen_claim, filing_break_glass, settlement_allocation) — enabled AND forced (`relforcerowsecurity = t`); the app-role serving shape (rls_smoke 17/17 on :8001).
- **Definer hygiene:** 10 SECURITY DEFINER functions, **0 with PUBLIC EXECUTE** — including the two new rung functions (`release_expired_uen_claims`, `expire_stale_filing_break_glass`).
- **The compute-only read doctrine (P144):** both position reads (`get_uen_claim_position`, `get_break_glass_position`) write NOTHING and compute the stale state; the materialising sweeps run at the write seams only.
- **Mobile-nav / Tailwind v4:** CLEAN — the standalone `translate` transition property (shell.tsx:282-293), CSS-first `@theme`, no legacy config; the 41st consecutive e2e live proof.
- **Dependency health:** `npm audit` 0 · `pip check` clean.

## 5. Prior-resolution matrix (the four reports' rows, re-dispositioned on v1.2.80)

| Prior row | This round's disposition | Evidence |
|---|---|---|
| LSG11-C01 / -H01 / -H02 (published dev key, dev profile on the tunnel, shared demo Owner) + the dev envelope keys + the DEBUG 404 / non-Secure cookies / console email / mirror throttle budget | **IGNORED** (the 13-finding dev/demo-posture family) | The owner's standing instruction: the two tunnel mirrors are the INTENTIONAL z_sandbox dev/demo environment. The production profile independently fail-closes on default/weak `SECRET_KEY` (`production.py` raises ImproperlyConfigured — Verified at source). |
| The one-shot GST settlement (LSG11-M08 / LSG13-M02 / LSG14-M05 / LSG15-M06) | **CLOSED — P239** | The settlement-allocation ledger, v1.2.78: the OUTSTANDING→PARTIAL→SETTLED→OVERPAID machine, the sub-S$5 disregard, the corrections, the idempotency-first seam — the reports' own to-the-cent list landed whole |
| The UEN squatting/oracle (LSG11-M04 / LSG13-M04 / LSG14-M04 / LSG15-M08) | **CLOSED — P240** | The claim-then-verify lifecycle, v1.2.79: the claim table, the lazy sweeper, the neutral duplicate, the operator verify/transfer/release shell — the reservation IS the org row's uen (UNIQUE by construction) |
| The filing-governance defaults (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09) | **CLOSED — P237 + P241** | `REQUIRE_FILING_MFA` (production ON, the P150 grandfather for dev/testing) + the four-eyes count gate verified-held + the P208 knob + the P241 break-glass record + the payment-seam MFA answer |
| The F8 retained-asset compute (LSG13-M01 / LSG15-M05) | **CLOSED — P238** | The qualifying OMV conjunct > S$10k derives into Boxes 1/6 at the `generate_f5` seam (the model diff verified at source) |
| The token-TTL / revocation residual (R3-L01) | **CLOSED — P229/P230** | `access_revoked_before` + the every-endpoint `get_user` gate + the refresh-rotation mirror; prod TTL 15 min; **its own last residual (Y18, the breach-flag seventh event) closed by THIS wave (RB2)** |
| The health build-provenance disclosure (LSG11-I01 / LSG14-I02) | **CLOSED — P236 B8** | The ungated body answers the 8-char form; the full SHA rides the detail-gated body |
| `chk_box18/20` all-zero escape (R3-L03) | **BY DESIGN** (the P236 V15 disposition re-confirmed) | The non-IGDS blank shape is the documented IRAS form; the service gates which shape applies |
| The login throttling row (R2-M04 / LSG11-M06) | **LANDED (production posture) + IGNORED (mirror budget)** | The throttle classes ride the base profile; `production.py`'s P130 proxy fail-closed check refuses an unconfigured `TRUSTED_PROXIES` boot — Verified at source; the mirror's dev-profile budget is the ignored family |
| Y17 — the e2e passkey cascade teardown | **stays REGISTERED** | Structural, documented (the resilient-teardown fix changes the run-user contract); 41 consecutive green full runs; no cascade observed since session-463's root-cause |
| The UX/scope notes — the overdue-alert cadence + the dashboard `today` threading | **stays REGISTERED, NARROWED** | The D+1 milestone exists (`REMINDER_MILESTONE_DAYS` {14, 3, −1} — one overdue alert fires); the D+2+ cadence and the full `today` threading are the owner's product-scope decisions |
| The branch-protection owner action | **stays REGISTERED** (owner-side) | Out of the tree's reach by construction |
| `SECURITY DEFINER` with PUBLIC EXECUTE (the R1-L01 era) | **CLOSED** (re-proven) | The live census: 0 of 10 |

## 6. Review-dimension coverage

Correctness (the P236–P241 seams re-read) · Security (RLS/definers/token lifecycle/authn/z — live-proven) · Data integrity (the RB1 backstop hunt; the regression scan) · Error handling (typed refusals swept; the RB1/RB2 catch contracts) · Performance (no new N+1 surfaces — the services' query shapes read; the gauge family unchanged) · Testing (the two new modules ride the 4280+ suite) · Maintainability (the docstring/comment discipline held across the new code) · Consistency (the conventions — command shells, rung ladder, corpus pins — held) · Dependency health (npm/pip — clean). **No dimension returns an unlanded finding beyond RB1/RB2.**

## 7. Final determination

The register-closure epoch's re-baseline is **clean within the audited scope**: the four waves since the external baseline are materially sound, the two execution-proven Medium rows are landed in-wave with TDD, no regression exists, and the standing posture rows are dispositions, not defects. The register after this wave: **RB1/RB2 CLOSED**; Y17 + the UX/scope notes + the branch-protection owner action stay REGISTERED; the dev/demo-posture family stays IGNORED per the owner's standing instruction. **A fresh EXTERNAL independent audit round is recommended before any production-credential posture** — this re-baseline is the remediation agent's own work audited by its own fresh eyes, and the four external reports' convention remains the owner's stronger instrument.
