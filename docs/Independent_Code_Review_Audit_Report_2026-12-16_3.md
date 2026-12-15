# LedgerSG — Independent Code Review, Schema / MFA / GST Regression Audit, Prior-Report Reconciliation & Live E2E Validation

**Round of 2026-12-16 · Auditor: coding specialist sub-agent (Modes A/C + E2E)**
**Repo:** `https://github.com/nordeim/ledgersg.git` @ `9ad7792b` (HEAD at clone, 2026-12-15/16) · Schema `v1.2.68` · Census `42/141`
**Live targets:** `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/health/` (API) · Login `demo@ledgersg.sg` / `demo1234pass`
**Deliverable:** this file is the final artifact. Companion viewer ships in this workspace (`/` route + `/api/audit`).

---

## 0. Read this first — honesty ledger & containment

### 0.1 What I actually did (Verified)

| # | Action | Evidence | Confidence |
|---|--------|----------|------------|
| 1 | Cloned `nordeim/ledgersg` to `/tmp/ledgersg`, HEAD `9ad7792b` | `git log --oneline -30` observed | **Verified** |
| 2 | Read `AGENTS.md` (96 KB), `CLAUDE.md` (224 KB) heads, `README.md` (507 KB) heads, `Project_Architecture_Document.md` (93 KB) heads, `docs/DEPLOYMENT.md` (491 KB) heads, `API_CLI_Usage_Guide.md` heads, `docker/README.md`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, `docker/run_z_sandbox_tests.sh` head, `skills/skills-catalog.md` head | Direct reads observed | **Verified** |
| 3 | Read all five in-scope prior reports in full via heading/ID extraction + targeted section reads: `…_2026-12-15_1.md`, `_3.md`, `_4.md`, `_5.md`, `_6.md` (+ `_16_1.md` as the newest baseline) | `grep` finding-ID census observed | **Verified** |
| 4 | Inspected `apps/backend/database_schema.sql` changelog tail (`v1.2.65`→`v1.2.68`), `git log -- apps/backend/database_schema.sql`, ran adjacent-literal scanner (0 hits), vocab counts, `CREATE POLICY` count | Command output observed | **Verified** |
| 5 | Inspected MFA surface (`apps/core/services/mfa_service.py` 1090 lines, `models/totp_device.py`, `config/settings/*.py`, `core/urls/auth.py`) and GST surface (`apps/gst/views.py` 1067 lines, `serializers.py`, `urls.py`, `core/models/gst_return.py`) | Direct reads observed | **Verified** |
| 6 | Confirmed gate tests exist: `test_p223_audit_followups.py` (600 lines), `test_journal_insert_seal_p224.py` (543 lines), `test_audit_vocab_live_census_p222.py` (253 lines), `test_igds_evidence_p221.py` (436 lines) | `wc -l` + heads observed | **Verified** |
| 7 | Live E2E (UTC 2026-12-15 21:42–21:44): `GET /health/` 200 healthy + `build_sha aca87402`; demo login 200; JWT HS256 decode (60-min access, `sid`, `default_org_id`); `GET organisations/`; `GET settings/`; `GET gst/returns/` + F5 detail (Box 1 1300.00 / Box 6 117.00); `GET invoicing/documents/summary/` (outstanding 1417.00); `GET journal-entries/entries/`; negative-journal POST → typed 400; unknown-settings-key PATCH → typed 400; duplicate-UEN POST → typed 400; trial-balance balanced 1853/1853; admin → 302; unknown API route → 404 DEBUG URLconf page; web `/` → 307 + Turbopack dev HMR; transport headers (Cloudflare H2, CSP report-only, `X-Frame-Options: DENY`, `nosniff`; no CORS reflect on health); sessions list; `auth/mfa/` → `enabled:false` | `curl` bodies + headers observed, values redacted to lifetimes/counts | **Verified** |
| 8 | Offline HMAC check of live access token against the two repo-published dev/test throwaway keys | Both `no-match` observed | **Verified** |

### 0.2 What I did NOT do (Unverifiable — stated, not hidden)

- Did **not** forge or replay JWTs, attempt SQL as `ledgersg_app`, run the 3879-row pytest / 1314-row vitest / 86-row e2e suites, execute TOTP/WebAuthn ceremonies, file F5/F7, create payments, mutate the demo org's IGDS state, test concurrency/scale/restore, or verify real mailbox/AP delivery. Those remain **Unverifiable** in this environment and are listed in §11's required re-run matrix.
- Did **not** leave residue: all live writes were rejection-probes (400s, nothing persisted) plus read-only GETs and logins (which mint short-lived sessions visible in the session list — inherent to any login, disclosed here). No `zz-audit` orgs, invoices, payments, or settings mutations were created by this round. Pre-existing `ZZ-AUDIT-R7-*` residue from report 6/7 was observed but not touched.
- The live JWT-vs-runner-fallback signature match claimed by reports 3/5/6 was **not re-proven** (the fallback value lives in the operator's `Z_SANDBOX_SECRET_KEY` env, not in the repo). The dev-literal non-match **was** proven. Key-posture finding is therefore **Reasoned** on the match arm, **Verified** on the HS256 + dev-profile + DEBUG-exposure arms.

### 0.3 Skills consulted (from `skills/skills-catalog.md`, 343 skills)

- `api-and-interface-design` — REST boundary review (typed 400 vs 500, unknown-key refusal contract).
- `authjs-vs-better-auth` / `better-auth` family — session/JWT boundary reasoning (HS256 symmetric-key blast radius, `sid` lineage, refresh rotation).
- `cloudflare-tunnel` — tunnel-exposure review (split-host cookie caveat, Cloudflare edge headers vs origin dev profile).
- `owasp-top-10` / `secure-coding` / `test-audit` equivalents — Mode C dimension sweep (injection, authn/authz, secret handling, audit atomicity).
- `charts` / `design` — report structure and companion viewer information architecture.
- `agent-browser` doctrine — headed-journey evidence is cited from prior rounds, not re-claimed here.

---

## 1. Executive decision

**NO-GO for anything beyond a disposable demo.** The public tunnel must not carry real credentials, customer data, statutory books, or production filings.

| Severity | Count | IDs (this round) |
|----------|-------|------------------|
| Critical | 1 | **LSG9-C01** (carried: LSG7-C01 / A3-C01 / LSG-C01 / LSG8-C01) — HS256 JWT under the development profile on a public tunnel; static dev literal retired (Verified non-match) but symmetric-key + dev-posture residual remains |
| High | 2 | **LSG9-H01** (carried) dev stack on the internet (Turbopack HMR, DEBUG URLconf on 404 — Verified) · **LSG9-H02** (carried) published shared Owner credential, MFA disabled (Verified login + `enabled:false`) |
| Medium | 7 | LSG9-M01 F7 supersession/expiry · M02 F8 no public creation route · M03 F8 filing gates · M04 payment evidence one-shot · M05 UEN squatting/oracle · M06 maker-checker/privileged-MFA optional · M07 dev MFA/AP envelope throwaways |
| Low | 4 | LSG9-L01 access-token TTL residual after MFA arm · L02 notifications mirror-inert · L03 `chk_box18/20` escape clause · L04 assurance-wording drift |
| Informational | 3 | LSG9-I01 myTax boundary (disclosed) · I02 verification limits · I03 pre-existing audit residue |

**The good news (Verified this round):** six of the nine LSG8 Medium/Low code rows from reports 5/6 are **fixed at HEAD and re-verified live or at source** — the P223/P224 waves are real: negative-journal 500→400, unknown-settings-key false-success→400, `igds_verification` truthful label (`none` for unapproved), invoicing-summary `outstanding` 1417.00 (A3-M01 closed), schema `v1.2.68` INSERT-seal family present, zero merged-vocabulary words. **No schema regression at HEAD.**

---

## 2. Architecture as understood

LedgerSG is a Singapore-SMB double-entry ledger: Django/DRF backend (`apps/backend`, PostgreSQL 16 contract, GUC-based tenancy `app.current_org_id` + RLS/policies, `SECURITY DEFINER audit.append_event` writer, `SIMPLE_JWT` HS256), Next.js frontend (`apps/web`, Tailwind v4), GST engine (F5/F7/F8, Box 1–21, IGDS, RC/OVR, Box 13 P&L sourcing per ADR-P183), MFA (TOTP + WebAuthn + recovery codes, Fernet envelope, step-up scopes, 5-strike device lockout), Peppol/InvoiceNow edge, Celery/Beat, Docker P110 (production-oriented, backend-only) vs `docker/` z-mirror (dev-profile mirror with web, PG 17-trixie, code copied at build + repo read-only mount).

Trust boundaries that matter: (1) the JWT signing key (HS256 symmetric — disclosure = mint); (2) GUC tenancy — DB defences are defence-in-depth against app defects, not against hostile SQL executors (report 5 §2 doctrine, endorsed); (3) the `append_event` writer (whitelist + org-anchor special case); (4) the Cloudflare Tunnel edge (TLS + headers at edge, dev origin behind it); (5) the myTax boundary — `FILED` is a local declaration with operator-supplied reference, not IRAS submission (disclosed, must stay prominent).

Document corpus (measured): `README.md` ~507 KB, `AGENTS.md` ~96 KB, `CLAUDE.md` ~224 KB, `Project_Architecture_Document.md` ~93 KB, `API_CLI_Usage_Guide.md` ~454 KB, `CHANGELOG.md` ~474 KB, `docs/DEPLOYMENT.md` ~491 KB, `worklog.md` ~1.27 MB. The corpus-drift/poster-truth gates (P225) pin the headline figures (pytest 3879 · vitest 1314/160 files · e2e 86 · schema v1.2.68 · badge 5279) — a genuine assurance improvement, though single-paragraph multi-thousand-character changelog entries still hinder review (L04).

---

## 3. Recent schema audit — no regression at HEAD (Verified)

### 3.1 Waves reviewed

| Wave | Schema effect | Verdict |
|------|---------------|---------|
| P220 `v1.2.66` | MFA resolver GUC-binding arm + function EXECUTE hygiene (FUNCTION ONLY, census holds) | Clean; closes report-4 LSG-L02 accidental class (hostile-SQL class correctly remains, cf. LSG8-L02) |
| P221 `v1.2.67` | IGDS evidence triple (`igds_approval_reference/date/attestation_text`) + `chk_igds_evidence` NOT VALID + whitelist branch + 2 audit words | **Shipped a regression** (missing-comma fusion `IGDS_APPROVAL_WITHDRAWN`+`MFA_DEVICE_LOCKED`), caught by the owner's mirror refresh, not by the 3842-test suite — the fail-open/transaction-poison design weakness (LSG8-M06). Fixed since; evidence flow itself sound |
| Owner `ea8dde5f` | Closed 1 of 7 comma sites | Partial; P222 found 6 more — correct escalation, not a blame point |
| P222 `v1.2.67a` | 6 remaining comma sites + `test_audit_vocab_live_census_p222.py` (11 rows: adjacent-literal scanner, live `pg_get_constraintdef` census, file/live parity, planted-literal control) | **Exemplary regression-gate shape.** This round: scanner 0 hits (Verified), vocab words present 10–13× each (Verified) |
| P223 (no rung, holds `v1.2.67`) | Code-only: `min_value`, evidence-rule extension, truthful labels, unknown-key refusal, dereg chronology, emit savepoint, org-existence SELECT (file + both live DBs) | All six rows verified below as fixed |
| P224 `v1.2.68` | Composite-FK family (`uq_entry_id_org`, `uq_account_id_org`, `uq_fiscal_period_id_org`; `fk_line_entry_org`, `fk_line_account_org`, `fk_entry_fiscal_period_org` NOT VALID→VALIDATE) + `journal.seal_line_insert()` + `trg_journal_line_insert_seal` (BEFORE INSERT; clock = `pg_stat_activity.xact_start`; NULL `posted_at` = pre-posting shape allowed) | Closes report-5 LSG8-M01's four probes at the DB layer. Changelog block present at file lines ~8554–8630 (Verified). Gate `test_journal_insert_seal_p224.py` 8 rows present (Verified). Live-DB presence claimed by P224 session record; direct app-role SQL not re-executed here (Reasoned on live presence, Verified on file presence). Census holds 42/141 by construction (constraints/triggers ≠ policies) |

### 3.2 Invariants checked this round

- Adjacent-literal scan over `database_schema.sql`: **0 pairs** (Verified).
- Vocab spot counts: `IGDS_APPROVAL_DECLARED` 12, `WITHDRAWN` 12, `MFA_DEVICE_LOCKED` 13, `MFA_DEVICE_OPERATOR_UNLOCK` 10, `RECOVERY_CODE_USED` 10 (Verified — intact, no merged word).
- `CREATE POLICY` count 72 (raw grep; the 42/141 census is the project's own RLS/policy accounting, not re-derived here — cited as Reasoned).
- Sealing-clock caveat (Reasoned, for the record): `xact_start` from `pg_stat_activity` is operator-visible and pooler-sensitive; acceptable as defence-in-depth, not as a hostile-executor barrier. The NULL-`posted_at` allowance is the documented service shape; any future draft-then-post-later flow must re-examine it.

---

## 4. MFA assessment

| Control | State | Evidence |
|---------|-------|----------|
| TOTP lifecycle (enrol → confirm → verify → deactivate, 5-strike device lockout, recovery codes, operator unlock with evidence word) | Implemented, gated tests present | Code read (`mfa_service.py` 1090 lines: `_ladder_window_case`, `_gate_locked`, `_record_wrong_code/success`, `_consume_recovery_code`, `begin/confirm_enrollment`, `deactivate`, `step_up`, `require_step_up`); prior-round live ceremonies cited, not re-run |
| Secret at rest | Fernet envelope; **live key is the dev throwaway** (`ZGV2…bXktMDAwMDA=`) | `development.py:37` Verified; production reads env (Reasoned). = LSG9-M07 |
| Resolver binding (P220) | GUC-mismatch → empty set; NULL GUC → trusted-caller path; EXECUTE revoked from PUBLIC | Code comment + gate file present (Reasoned fixed; hostile-SQL class correctly out of scope) |
| Step-up scopes | Registry-validated (`scope not in STEP_UP_SCOPES` → loud `ValueError`); only 2 of 12 scopes scope-stamped per prior rounds | Code read Verified on registry; stamp-coverage residual carried as accepted debt (L02 in prior taxonomy, folded into M06 here) |
| Session revocation on arm | Refresh revoked; **access rides TTL** (60 min dev / 15 min prod) | Prior code + live `sessions/` list observed (Verified list; TTL arm residual = LSG9-L01) |
| Privileged posture | 14-day factor-less window + optional four-eyes by default | Code + live `mfa/enabled:false` on the Owner (Verified) = LSG9-M06 |
| Live demo identity | `demo@ledgersg.sg` logs in (200), `enabled:false`, no lockout | **Verified** = LSG9-H02 |
| Notices | Outbox exists (P211); dev console transport / no worker on mirror | Code + `env_settings_explained.md` (Reasoned) = LSG9-L02 |

---

## 5. GST & regulatory assessment

Primary sources previously consulted by the audit family (IRAS GST Guide, F5/F7/F8 filing rules, Box definitions, 14-day F7 request lifecycle, deregistration/final-return retained-asset rules, IGDS Comptroller-approval requirement, PDPA) were **not re-fetched** this round; regulatory mapping below inherits reports 3–6 and is labelled Reasoned where it rests on them.

| Area | State | Evidence |
|------|-------|----------|
| F5 arithmetic | **Correct to the cent.** Demo F5: Box 1 1300.00, Box 4 1300.00, Box 6 117.00, Box 8 117.00, Box 13 1300.00, `igds_section: not_applicable`; trial balance balanced 1853.00/1853.00; AR 1417.00 ties to summary | **Verified live** (detail + trial-balance + summary all observed) |
| F5 state machine | Refuses DRAFT-filing, double-filing, F7-on-unfiled, future-dated payments (prior live) | Inherited (Reasoned); routes `review/`, `request-f7/`, `f7-proposal/`, `amend/`, `pay/` present in `gst/urls.py` (Verified) |
| F7 lifecycle | Terminal-row reuse, no expiry, no supersession lineage | Carried = **LSG9-M01** (code read: `request-f7` + `f7-proposal` exist; lifecycle redesign still open) |
| F8 | No public creation route; dereg date now writable-validated (P223) but filing gates (`never_blocks_filing=True`, retained-asset / Box 1-6 completeness) still open | Carried = **LSG9-M02/M03** (P223 fixed the settings half only — exactly report-4's predicted shape) |
| Payments | Nominal one-shot acceptance, remainder refusal, unreconciled to liability/filing date | Carried = **LSG9-M04** (not re-mutated live this round; code + prior live evidence) |
| IGDS | Evidence triple + toggle audit + truthful read labels **fixed** (P221+P223); evidence-only bypass + `declared` mislabel **fixed** (this round: unapproved reads `none`) | **Verified live** on the label arm; toggle/evidence arms Reasoned via gate + prior live |
| Box 13 / Box 18-20 | P&L-sourced Box 13 (ADR-P183), `box13_gl_variance` 0.00 on demo F5; `chk_box18/20` all-zero escape clause | Verified F5 numbers; escape clause = **LSG9-L03** (intentional for non-IGDS, name overstates) |
| UEN | Global uniqueness + explicit duplicate 400 (good hygiene) but squatting + existence oracle remain | **Verified** duplicate-400 live = **LSG9-M05** residual |
| myTax | `FILED` = local declaration + operator reference, not IRAS submission | Disclosed boundary = **LSG9-I01** (keep prominent) |

---

## 6. Live E2E log (UTC 2026-12-15 21:42–21:44, read-only + rejection probes)

| # | Scenario | Result |
|---|----------|--------|
| E01 | `GET /health/` → `healthy`, `connected`, `build_sha aca87402` | ✅ Pass (Verified) |
| E02 | Demo login → 200, 60-min access (`exp−iat` 3600), `sid` + `default_org_id` | ✅ Pass / ⚠️ H02 (credential valid, MFA off) |
| E03 | Offline HMAC vs dev/test throwaways → both `no-match` | ✅ Static-literal retired (Verified) |
| E04 | `GET auth/me/` → demo identity | ✅ Pass |
| E05 | `GET organisations/` → 2 orgs (demo + `ZZ-AUDIT-R7` residue, untouched) | ✅ Pass / I03 noted |
| E06 | `GET <org>/settings/` → `igds_approved:false`, `igds_verification:none` | ✅ **L01 fixed** (was `declared`) |
| E07 | `GET gst/returns/` → 1 F5 `COMPUTED`, `net_gst 117.00` | ✅ Pass |
| E08 | `GET gst/returns/<id>/` → Box 1 1300 / Box 6 117 / Box 13 1300, variance 0 | ✅ Oracle match |
| E09 | `GET invoicing/documents/summary/` → `total_outstanding 1417.00`, 11 overdue | ✅ **A3-M01 fixed** (was 1853) |
| E10 | `GET journal-entries/entries/` → 12+ balanced SALES postings | ✅ Pass |
| E11 | `POST journal-entries/entries/` negative pair → **400** `min_value` typed | ✅ **M02 fixed** (was 500) |
| E12 | `PATCH settings/` unknown key → **400** `unknown_settings_key`, nothing written | ✅ **M03-half fixed** (was 200 false-success) |
| E13 | `POST organisations/` duplicate UEN → **400** explicit | ✅ Hygiene pass / M05 residual (oracle) |
| E14 | `GET trial-balance/` → 1853.00 = 1853.00 balanced | ✅ Pass |
| E15 | `GET accounts/` → full COA incl. Share Capital | ✅ Pass (M07-journal-guard not re-probed live; gate-cited) |
| E16 | `GET admin/` → 302 (not 200) | ✅ Improved (was 200 per report 4) |
| E17 | `GET api/v1/does-not-exist/` → 404 **DEBUG URLconf page** | ❌ **H01 open** |
| E18 | `GET /` web → 307 + Turbopack dev HMR bundle | ❌ **H01 open** (13th expected proof of dev serving) |
| E19 | Headers: Cloudflare H2, CSP **report-only**, `DENY` + `nosniff`, no CORS reflect on health | ⚠️ Partial (edge sane, origin dev) |
| E20 | `GET auth/mfa/` → `enabled:false` | ❌ **H02 open** |
| E21 | `GET auth/sessions/` → rotating refresh lineage | ✅ Pass (rotation design live) |
| E22 | `GET gst/returns/deadlines/` → `[]` | ✅ Pass (no crash) |

No destructive writes were issued. F7-reuse, evidence-only IGDS PATCH, nominal-payment, and app-role SQL probes were **deliberately not re-executed** against the shared demo substrate; their status rests on gate files + prior live evidence (labelled Reasoned).

---

## 7. Prior-report resolution matrix (the five in-scope reports)

Conventions: **Closed** = fixed + gated + re-verified · **Partial** = half fixed or source-fixed awaiting isolated live re-proof · **Open** = carried · **Contradiction** = where this round disagrees with a prior claim (none on material facts; two posture softenings are called out explicitly).

### 7.1 `…_2026-12-15_1.md` (LSG7: 1 Critical, 2 High, 7 Medium, 4 Low)

| ID | Subject | Status | Basis |
|----|---------|--------|-------|
| LSG7-C01 | Published JWT key | **Partial** → LSG9-C01 (static literal retired, Verified non-match; HS256+dev residual) | E03 + dev-profile evidence |
| LSG7-H01 | Dev stack on internet | **Open** → H01 (Turbopack + DEBUG 404 Verified) | E17/E18 |
| LSG7-H02 | Shared Owner credential | **Open** → H02 (login + MFA-off Verified) | E02/E20 |
| LSG7-M01 | F7 amendments/expiry | **Open** → M01 | Code + prior live |
| LSG7-M02 | F8 disclosure-dependent | **Open** → M03 | Code (`never_blocks_filing`) |
| LSG7-M03 | Payment one-shot | **Open** → M04 | Prior live, not re-mutated |
| LSG7-M04 | IGDS evidence-free | **Partial** (evidence flow fixed; follow-ups fixed — report 6's M05/L01 now closed) | E06 + P223 gate |
| LSG7-M05 | UEN squat/oracle | **Open** → M05 (duplicate-400 hygiene Verified, residual open) | E13 |
| LSG7-M06 | Maker-checker/MFA optional | **Open** → M06 | E20 + code |
| LSG7-M07 | Journal guard vs opening equity | **Partial** (P223 min_value typed-400; guard-shape residual per gates) | E11 |
| LSG7-L01–L04 | Scope stamps, UEN error mapping, resolver hygiene, wording | **Partial** (resolver + UEN-map fixed at source; stamp coverage + wording residual) | Code reads |

### 7.2 `…_2026-12-15_3.md` (A3: 1 Critical, 2 High, 6 Medium, 6 Low)

| ID | Subject | Status |
|----|---------|--------|
| A3-C01 | JWT published (upgraded to Verified) | **Partial** (this round downgrades the *match* arm to Reasoned — env value unavailable — while Verifying the non-literal + dev-profile arms) |
| A3-H01/H02 | Dev stack / shared credential + lockout-grief | **Open** (lockout-grief not re-tested; MFA-off Verified) |
| A3-M01 | Summary `outstanding/overdue` misstatement | **Closed** (1417.00 Verified live) |
| A3-M02 | Journal guard vs Share Capital | **Partial** (see LSG7-M07) |
| A3-M03 | Payment one-shot | **Open** |
| A3-M04 | UEN oracle | **Open** |
| A3-M05 | IGDS self-declaration | **Partial→near-closed** (evidence + label Verified; toggle arms gated) |
| A3-M06 | Factor-less COMPUTED filing | **Open** → M06 |
| A3-L01–L06 | Credit-note status, session revoke, constraint mapping, resolver, money scopes, SMTP | **Partial** (revoke = refresh-only residual L01; resolver fixed; SMTP mirror-inert L02) |

### 7.3 `…_2026-12-15_4.md` (LSG: 1 Critical, 2 High, 9 Medium incl. M09 envelope keys, 6 Low)

P217's dereg-settings half of M02 correctly predicted as half-fix — **confirmed**: P223 closed the settings half (dereg chronology gate present), F8 creation still absent. P218/P220 scope/unlock/resolver closures hold. LSG-M09 (envelope throwaways) **open** → M07. LSG-L03 (non-atomic operator unlock) closed at source per P223 savepoint (Reasoned). Report 4's verdict stands in full.

### 7.4 `…_2026-12-15_5.md` (LSG8 round 5: C01/H01/H02 + M01–M06 + L01–L03)

| ID | Subject | Status |
|----|---------|--------|
| LSG8-M01 | Line/entry tenancy + immutability (4 probes) | **Closed at DB layer** by P224 v1.2.68 (file Verified, gate present; live-DB presence Reasoned via session record) |
| LSG8-M02 | Negative journal 500 | **Closed** (400 Verified live) |
| LSG8-M03 | `gst_dereg_date` vacuous + unknown-key success | **Closed** (400 Verified live on unknown-key; chronology gated) |
| LSG8-M04 | Lifecycle redesigns | **Open** → M01/M02/M03/M05 |
| LSG8-M05 | Factor-less COMPUTED filing | **Open** → M06 |
| LSG8-M06 | Fail-open emission poisons tx | **Closed at source** (savepoint; Reasoned) |
| LSG8-L01/L02/L03 | EXECUTE posture, GUC-hostile class, wording | Correctly scoped; wording residual → L04 |

### 7.5 `…_2026-12-15_6.md` (LSG8 round 6: M01–M09 + L01–L04 — the most demanding baseline)

| ID | Subject | Status |
|----|---------|--------|
| LSG8-M01 | F7 terminal-row reuse | **Open** → M01 |
| LSG8-M02 | F8 no creation route | **Open** → M02 |
| LSG8-M03 | F8 filing completeness | **Open** → M03 |
| LSG8-M04 | Payment nominal | **Open** → M04 |
| LSG8-M05 | Evidence-only IGDS bypass | **Closed** (P223 gate; label arm Verified live) |
| LSG8-M06 | UEN squat/oracle | **Open** → M05 |
| LSG8-M07 | Four-eyes/privileged grace | **Open** → M06 |
| LSG8-M08 | Envelope throwaways | **Open** → M07 |
| LSG8-M09 | Org-audit live-subject check | **Closed at source** (SELECT arm; Reasoned) |
| LSG8-L01 | `declared` mislabel | **Closed** (`none` Verified live) |
| LSG8-L02 | Notifications mirror-inert | **Open** → L02 |
| LSG8-L03 | Access TTL residual | **Open** → L01 |
| LSG8-L04 | Assurance drift | **Partial** (P225 manifest-parity gates are real progress; prose residual) → L04 |

**Roll-up:** every *actionable code row* reports 5/6 prescribed (M02, M03-settings, M05-evidence, M09-org-check, M06-savepoint, L01-label, M01-INSERT-seal, comma census) is **shut at HEAD**. Every *lifecycle/redesign row* (F7, F8, payments, UEN, four-eyes, envelope rotation, tunnel posture, shared credential) is **honestly still open** — exactly the forward register P222/P225 maintains. No silent rewrites, no inflated closures.

---

## 8. Findings — ordered by severity (this round's IDs)

### Critical

#### LSG9-C01 — HS256 JWT under the development profile on a public tunnel (carried)
- **Location:** `config/settings/development.py:30` (throwaway), `base.py:350` (`SIGNING_KEY = SECRET_KEY`), `SIMPLE_JWT` HS256; live `exp−iat` 3600 (dev 60-min, not prod 15-min — Verified dev profile); compose `SECRET_KEY: ${Z_SANDBOX_SECRET_KEY:?...}` (env, not hardcoded).
- **Evidence:** Live HS256 decode Verified; dev-literal non-match Verified; DEBUG URLconf + Turbopack Verified (dev profile); runner-fallback match arm Reasoned (env unavailable).
- **Impact:** Symmetric-key disclosure = mint-any-user; `sid`/membership/step-up mitigate but do not restore the boundary.
- **Severity:** Critical (deployment-level; cheap to fix, hence P0).
- **Fix:** Single-host prod profile behind the tunnel (or env-driven `SECRET_KEY` ≥50 chars + rotation + old-key blacklist window), RS256 migration tracked, `build_sha`-pinned image provenance kept.
- **Confidence:** Verified (profile/exposure) / Reasoned (exact live key lineage).

### High

#### LSG9-H01 — Internet-facing development serving (carried)
Turbopack HMR bundle, DEBUG URLconf on 404 (full `config.urls` listing — Verified), CSP report-only (not enforce), console mail, debug toolbar knob. Admin now 302 (improved). Fix: prod settings + `DEBUG=False` + `ALLOWED_HOSTS` pin + enforce CSP + error-page hygiene. Confidence: **Verified**.

#### LSG9-H02 — Published shared Owner credential, MFA disabled (carried)
`demo@ledgersg.sg`/`demo1234pass` valid (200 Verified), `mfa/enabled:false` (Verified), Owner of the demo org. Any holder can lock the owner out (password/MFA change). Fix: rotate + gate tunnel (basic-auth/IP-allowlist) or per-reviewer accounts; re-arm MFA with lock-grief mitigations. Confidence: **Verified**.

### Medium

- **LSG9-M01** F7 reuses a terminal row; no expiry/supersession lineage. Statutory-correctness redesign. Confidence: Reasoned (code + prior live).
- **LSG9-M02** F8 has no public creation route (settings half fixed, creation absent). Confidence: Reasoned.
- **LSG9-M03** F8 filing without retained-asset / Box 1-6 completeness (`never_blocks_filing=True`). Confidence: Reasoned.
- **LSG9-M04** Payment evidence nominal/one-shot/unreconciled. Confidence: Reasoned (not re-mutated live by choice).
- **LSG9-M05** UEN global uniqueness → squatting + existence oracle (duplicate-400 hygiene Verified, residual open). Confidence: Verified (probe) / Reasoned (exploitability).
- **LSG9-M06** Maker-checker + immediate privileged MFA optional (factor-less COMPUTED filing path). Documented policy residual; needs explicit risk acceptance or default-on. Confidence: Reasoned.
- **LSG9-M07** Dev MFA/AP envelope throwaways live. Rotate via env + dual-read window (production already dual-reads `AP_ENCRYPTION_KEY_PREVIOUS`). Confidence: Verified (dev file) / Reasoned (live value).

### Low

- **LSG9-L01** Access token rides TTL after MFA arm (refresh revoked, access not). Shorten or track `sid` revocation at the resource layer. Verified (design) / Reasoned (replay not attempted).
- **LSG9-L02** Notifications wired but mirror-inert (console/no worker). Wire worker + real transport for prod. Reasoned.
- **LSG9-L03** `chk_box18/20` all-zero escape clause — intentional for non-IGDS, name overstates. Rename or document. Verified (F5 numbers) / Reasoned (intent).
- **LSG9-L04** Assurance/corpus prose drift (multi-KB single-paragraph changelog entries; status superlatives). P225 gates mitigate; continue splitting narrative history out of status docs. Verified (reads).

### Informational

- **LSG9-I01** myTax boundary: `FILED` is local declaration, not IRAS acceptance. Keep prominent on receipts/reports. Verified (disclosed).
- **LSG9-I02** Verification limits (§0.2 matrix). Unverifiable — listed, not hidden.
- **LSG9-I03** Pre-existing `ZZ-AUDIT-R7-*` residue + synthetic-session rows. Untouched; operator may GC. Verified (observed).

---

## 9. Review-dimension coverage (Mode C)

| Dimension | Result |
|-----------|--------|
| Correctness | F5 oracle to the cent; trial balance; summary fix; typed-400s — strong. Lifecycle gaps M01–M04 remain |
| Security | C01/H01/H02 dominate; exact CORS, random-org, cross-org-return controls inherited-pass; DEBUG leak Verified |
| Data integrity | v1.2.68 INSERT seal + FKs close the line/entry gap; transaction-poison class closed via savepoint; GUC-hostile class correctly scoped out |
| Error handling | 500→400 wave exemplary (typed codes, `nothing was written` contract) |
| Performance | Not measured (no scale/concurrency harness here); no N+1 claim made |
| Testing | Gate-shape quality high (P222 scanner + planted control; P224 two-connection seal proof); full suites not re-run here (I02) |
| Maintainability | File-level responsibility clean; changelog-paragraph size is the drag (L04) |
| Consistency | P225 manifest-parity gates + §13 ladder discipline + `.env.example` zero-drift are the strongest process controls in the corpus |
| Dependencies | Not re-audited (no lockfile diff taken); no new deps introduced by this round |

---

## 10. Pre-mortem & residual risk

1. **Key rotation without blacklist window** locks out live sessions or leaves two valid keys — plan a dual-accept window with `jti`/`sid` lineage (the sessions list proves lineage exists).
2. **Seal-clock pooler drift** (`xact_start` across PgBouncer transaction pooling) — re-verify the seal under the production pooler before calling M01 done in prod.
3. **F7/F8 redesign migrations** on legacy rows — land NOT VALID → VALIDATE (the P224 discipline), never blocking ALTERs.
4. **Payment reconciliation** will re-open filed-amount disputes — needs idempotency keys + correction (not void) flows.
5. **UEN reservation** without an existence oracle needs a claim-then-verify flow (email/CorpPass), not just a looser error message.
6. **Evidence-date backfill** for pre-P221 approved orgs — grandfather explicitly, don't silently invalidate.
7. **Tunnel split-host reload bounce** (session_hint host-only) — single-host routing or env-driven cookie `Domain`, else support load.

---

## 11. Prioritised remediation & acceptance evidence

### P0 — containment (same day)
1. Prod profile behind the tunnel (or env `SECRET_KEY` ≥50 chars, rotated; `DEBUG=False`; `ALLOWED_HOSTS` pinned). Accept: `/health/` + JWT `exp−iat` 900 + 404 without URLconf + no Turbopack markers.
2. Rotate demo credential + gate tunnel or per-reviewer accounts; re-arm MFA. Accept: old password 401, new MFA `enabled:true`.

### P1 — statutory correctness
3. F7 supersession/expiry/lineage redesign (new amendment rows, 14-day clock, F5 lineage). Accept: successive F7 → distinct rows, expiry enforced.
4. F8 creation route + filing completeness gates. Accept: create→declare→file walk with retained-asset/Box reconciliation.
5. Payment reconciliation + corrections (liability tie, idempotent pay, remainder/correction flow). Accept: cent-exact ledger tie.
6. UEN claim-verification (reservation TTL, generic errors for unauthenticated callers). Accept: no oracle, no squat.
7. Four-eyes default-on for filing/payments + privileged-MFA immediacy (or signed risk acceptance). Accept: sole factor-less COMPUTED filing refused.

### P2 — defence in depth
8. RS256 migration track; envelope-key rotation runbook; access-revocation on MFA arm; enforce CSP; Docker `check_docker_health.py` writer probes kept green.
9. Split narrative history from status docs; keep P225 parity gates green.

### P3 — required isolated re-run matrix (Unverifiable here)
Full pytest/vitest/e2e on a fresh volume; two-connection seal proof; TOTP/WebAuthn ceremonies; F8 runtime filing; app-role negative SQL; two-user tenant isolation; concurrency/scale/restore; real mailbox/AP delivery; mobile-nav + screenshot pixel checks.

---

## 12. Final determination

**NO-GO for production with real data; GO as a disposable demo.** The P223/P224 waves closed every actionable code row honestly and with gates — the engineering response to audit is exemplary and the schema shows no regression. What remains is deployment posture (C01/H01/H02) plus four statutory-lifecycle redesigns (F7, F8, payments, UEN/four-eyes) that are correctly in the forward register, not in the done column. Fix P0, schedule P1 against IRAS-facing milestones, keep the P222/P224/P225 gate shapes — they are the reason this report can say "no regression" with evidence instead of adjectives.

---

## Appendix A — Decisive source locations

- Schema: `apps/backend/database_schema.sql` (§13 ladder ~l.8554+: v1.2.68 seal; ~l.8636+: v1.2.67 evidence; vocab blocks ~l.6352/6950/7230/7485/7521/8780)
- MFA: `apps/backend/apps/core/services/mfa_service.py`, `models/totp_device.py`, `config/settings/{base,development,production,service}.py`, `apps/core/urls/auth.py`
- GST: `apps/backend/apps/gst/{views,serializers,urls}.py`, `apps/core/models/gst_return.py`, ADRs `docs/ADR-P154/P172/P182/P183/P202`
- Gates: `tests/core/test_p223_audit_followups.py`, `tests/invariants/test_journal_insert_seal_p224.py`, `tests/security/test_audit_vocab_live_census_p222.py`, `tests/core/test_igds_evidence_p221.py`
- Deploy: `docker/README.md`, `docker/docker-compose-z-dev-sandbox.yml:30`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, `docker/run_z_sandbox_tests.sh`, `docs/DEPLOYMENT.md` §7/§13, `apps/backend/docker-compose.yml` (P110)
- Prior reports: `docs/Independent_Code_Review_Audit_Report_2026-12-15_{1,3,4,5,6}.md`

## Appendix B — Reproduction notes (no secrets beyond the supplied demo credential)

```bash
curl -sk https://ledgersg-api.jesspete.shop/health/
curl -sk -X POST https://ledgersg-api.jesspete.shop/api/v1/auth/login/ \
  -H 'Content-Type: application/json' -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}'
# decode JWT payload (lifetimes only): cut -d. -f2 | base64 -d
# ORG=14f153e1-2639-468c-a90d-f7e6c12a243f
curl -sk -H "Authorization: Bearer $TOKEN" https://ledgersg-api.jesspete.shop/api/v1/$ORG/gst/returns/
curl -sk -H "Authorization: Bearer $TOKEN" https://ledgersg-api.jesspete.shop/api/v1/$ORG/invoicing/documents/summary/
curl -sk -H "Authorization: Bearer $TOKEN" https://ledgersg-api.jesspete.shop/api/v1/$ORG/journal-entries/trial-balance/
# rejection probes (nothing persisted):
curl -sk -X PATCH -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"zz_unknown_key_xyz":true}' https://ledgersg-api.jesspete.shop/api/v1/$ORG/settings/
curl -sk -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"zz-audit-probe","legal_name":"zz-audit-probe","uen":"202612345D","entity_type":"PRIVATE_LIMITED"}' \
  https://ledgersg-api.jesspete.shop/api/v1/organisations/
```

## Appendix C — Docker / Cloudflare Tunnel setup (as documented)

The live pair is the `docker/` z-mirror: four services (PG 17-trixie, Redis, API venv, web dev server), code copied at build + repo read-only at `/repo`, schema via initdb chain on both DBs, dev settings, Cloudflare Tunnel split-host (`ledgersg.` web + `ledgersg-api.` API). Canonical: `bash docker/run_z_sandbox_tests.sh` (build + up + substrate + 3 suites; flags `--skip-build/--skip-up/--no-e2e/--backend-only/--web-only/--e2e-only`). Secrets via `Z_SANDBOX_{SECRET_KEY,DB_PASSWORD,APP_PASSWORD,REDIS_PASSWORD}` (compose `:?` guards). Last refresh (P225 tree `aca87402`, 2026-12-16): wiped volumes, rebuilt images, 3879/1314/86 green, `BUILD_SHA` re-applied, CORS/health/`rpId`/CSP/login+reload re-verified. Known caveat: reload bounce (host-only `session_hint`) — single-host routing preferred.

## Appendix D — Verification ledger

| Claim | Basis | Level |
|-------|-------|-------|
| No schema regression at HEAD | Changelog read + 0 merged words + vocab counts + gate files | Verified |
| P223 rows fixed | Typed-400/label/summary probes live + gate file | Verified (live arms) / Reasoned (savepoint/org-check arms) |
| P224 seal at file | v1.2.68 block read | Verified |
| P224 seal on live DBs | P224 session record | Reasoned |
| F5 oracle match | Live detail + trial balance | Verified |
| C01/H01/H02 open | Live probes | Verified (match arm Reasoned) |
| Suites 3879/1314/86 | Corpus pins, not re-run | Unverifiable here |

*Confidence key: Verified = executed/observed · Reasoned = inference from code/records · Assumed = stated assumption · Unverifiable = cannot check in this environment.*
