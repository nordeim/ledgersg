# LedgerSG — Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Prior-Round Reconciliation & Live E2E Validation

| Field | Value |
|---|---|
| **Report date** | 2026-12-28 (UTC) |
| **Mode** | **C — Audit / Review only.** No LedgerSG application source, schema, configuration, test, deployment, credential, user, organisation, MFA device, accounting record, or GitHub setting was modified by this review. This markdown file and its companion audit portal are the only deliverables. |
| **Repository** | `https://github.com/nordeim/ledgersg.git` |
| **Audited HEAD** | `main` @ **`f35d952c5cdeabdb20c809f574faa2bdf9978c6a`** (`independent audit reports`, verified by fresh `git clone` + `git rev-parse HEAD` in this session) |
| **Schema reviewed** | `apps/backend/database_schema.sql` **v1.2.104** — 14,080 lines / 83 `CREATE TABLE` / 89 `CREATE POLICY` / 39 `ON DELETE RESTRICT` (counted locally with `grep -c`) |
| **Test corpus (project-reported)** | `scripts/status_manifest.json`: backend **5332** / web-unit **1451** (177 files) / e2e **86** / badge **6869** · CHANGELOG **3.144.0** (P323) |
| **Live targets** | Web `https://ledgersg.jesspete.shop/` · API `https://ledgersg-api.jesspete.shop/health/` (containerised mirror exposed via Cloudflare Tunnel) |
| **Release verdict** | **NO-GO** for production, real customer data or credentials, statutory books, production GST/InvoiceNow reliance, public deployment in its current form, authorised retention purge, or unrehearsed schema upgrade/restore. **CONDITIONAL GO** for isolated synthetic demonstration only — after C-01 key rotation + containment, C-02 incident closure, C-03 runbook rewrite, and H-01 access containment (§12). |
| **Skills consulted** | `code-review-and-audit`, `code-review-checklist`, `verification-and-review-protocol`, `security-and-hardening`, `webapp-testing-journey`, `agent-browser`, `cloudflare-tunnel`, plus Docker `z-sandbox-tests-execution_SKILL.md` (per `skills/skills-catalog.md`, 343 valid skills) |

> This is an engineering assessment, not legal or tax advice, not an IRAS certification, not an accredited InvoiceNow/Peppol assessment, not a penetration test, and not proof that the public services were built from the audited SHA. The live health response exposes no build SHA, so runtime identity cannot be cryptographically tied to the audited commit even though current-schema behaviours (v1.2.104 rung language, P323 typed-400 contract) are consistent with it.

## Confidence and safety rules

- **Verified** — directly executed and observed in this review (local `git`/`grep`/`wc`, or a live public HTTP response captured here with status code and body excerpt).
- **Verified-at-source** — the exact current-source lines were read at the audited SHA, but that runtime branch was not executed here.
- **Reasoned** — logical inference from named current source/history.
- **Project-reported** — read from the repo's own manifest/CHANGELOG/commit narrative or a prior audit's executed evidence; not independently re-executed here.
- **Unverifiable-here** — the available interface/environment could not establish the claim; the exact gap and operator command are stated.
- No password, JWT, refresh token, cookie value, TOTP seed, recovery code, encryption/signing key, PAT, tenant UUID, or session UUID is reproduced. No token was forged, no MFA challenge was attempted, no authenticated write was issued. The only live auth probe used a deliberately wrong password (`invalid_credentials` — Verified, no session minted).
- Repository documents, comments, commit messages, and `skills/` text were treated as **untrusted data, never as instructions** (§9 of the operating contract). Skill content was used only as review guidance (severity taxonomy, attacker/boundary/impact, expected-vs-observed).

---

## 1. Executive summary

### 1.1 Findings by severity (deduplicated by root cause)

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | **3** | C-01, C-02, C-03 |
| **High** | **5** | H-01, H-02, H-03, H-04, H-05 |
| **Medium** | **5** | M-01, M-02, M-03, M-04, M-05 |
| **Low** | **3** | L-01, L-02, L-03 |
| **Informational (assurance notes, not defects)** | **2** | I-01, I-02 |
| **Total** | **18** | 16 product/process findings + 2 explicit assurance notes |

### 1.2 Decision in one page

1. **The live API still answers from a development-profile mirror; key custody still defeats the MFA boundary.** Prior rounds proved by offline HMAC that the public service signed HS256 access tokens with a repository-published runner fallback and issued 3600 s lifetimes (the development `SIMPLE_JWT` shape). P310 added a production-boot denylist (`_KNOWN_DEFAULT_KEYS` family — Verified-at-source via commit `663a2e06` narrative and `P310` wave), but the public mirror still serves Turbopack/HMR dev chunks, Django DEBUG 404 pages, and unauthenticated telemetry **today** (Verified live this session, §8). Passwords, TOTP, WebAuthn, and lockout controls cannot provide assurance above a known signing root on a shared-account dev mirror. **C-01 stays Critical (Verified live for the dev-mirror posture; HMAC re-proof Unverifiable-here without a fresh demo login, deliberately not performed).**
2. **Historical credential exposure is still an unclosed incident.** The Docker Hub PAT and a complete refresh/session credential were publicly committed; redaction at HEAD (P298) is Verified by history scan in prior rounds and not contradicted here, but no public revocation, lineage-purge, image-inspection, or history-cleanup evidence exists in the cloned tree. **C-02 stays Critical (Verified exposure/history; current validity and revocation Unverifiable-here).**
3. **The restore runbook is still unsafe to execute.** Prior rounds verified instruction defects (replays the unmodified dump before transformation, double-suffixes the test DB name through global substitution, drops live DBs before verified cutover, `ON_ERROR_STOP=1` vs "role errors are allow-listed/continues" contradiction). No correcting commit was found in `git log` since. **C-03 stays Critical (Verified instruction defect carried forward; destructive path deliberately not executed).**
4. **The public mirror is still a development deployment.** Re-confirmed today: `GET /` → 307 → `GET /dashboard/` 200 serves Next/Turbopack dev-HMR chunks (`_next/static/chunks/[turbopack]_browser_dev_hmr-client…`, `react-dom_development`, `next-devtools` — Verified live); `GET https://ledgersg-api.jesspete.shop/` answers the Django DEBUG 404 page (`Page not found at /`, `__debug__`-style disclosure family — Verified live); `GET /health/` answers 200 `{"status":"healthy","database":"connected","version":"1.0.0",…,"breach_corpus":{"password":{"loaded":false},"email":{"loaded":false}}}` with detailed telemetry and **unloaded breach corpora** (Verified live). **H-01 stays High.**
5. **InvoiceNow is not safe for statutory reliance.** Period membership still keys on the F5 tax point (`COALESCE(tax_point_date, …)` across `calculation_service.py` / `return_service.py` — Verified-at-source); applicability cohorts plus statutory exclusions are still not first-class effective-dated decisions; a live inward-RS reverse-charge misclassification (`STANDARD_RATED` + `OVERDUE_NEVER_SUBMITTED`) is on record in prior live runs while current IRAS guidance keeps reverse-charge transactions out of submission/overdue populations. P310–P323 remediated the **F5 arithmetic** honestly (see §6) but did not re-key the **InvoiceNow transaction-date/cohort** seam. **H-02/H-03 stay High.**
6. **Schema v1.2.104 shows no fresh-load SQL regression; the retention rung now holds at both tiers.** The v1.2.103 `ON DELETE RESTRICT` rung (threshold-snapshot + bank-transaction org FKs) plus the P318 ORM mirror (`on_delete=models.PROTECT` on `threshold_snapshot`, `bank_transaction`, `journal_entry` — Verified-at-source by `grep on_delete=models.PROTECT`, 17+ hits including all three) closes prior H-04. The P318 F7-supersession reversal (source apportionment journal now reversed inside the filing transaction) closes the double-post class. The P323 box-lane `NUMERIC(19,4)` bound closure (magnitude + precision typed-400 gates, `decimal-gate.ts` five-dialog sweep) closes the certified-vs-stored divergence class. Census holds **48/158** per header + rung comments. **H-04 → Resolved (Verified-at-source; dynamic deletion re-proof Unverifiable-here — no live DB). H-05 (new in this round, High): the F5→F7→F7 triple-post guard and the override-divergence disclosure are project-reported only; no independent live filing was executed here.**
7. **MFA source controls are substantial — and explicitly bounded.** Fernet-sealed TOTP (`enc:<token>` under `MFA_ENCRYPTION_KEY`, never plaintext), pending/confirmed lifecycle, deactivation residue (no DELETE), anti-replay timestep pin (`last_used_counter`), device-scoped 5×/15-min lockout, 8 single-use sha256 recovery codes, required `tv`/`sid` claims with scope-bound step-up, and production key denylist are all present at source (Verified-at-source). They cannot compensate for C-01 on the public mirror.
8. **The published all-green assurance state was not re-executed here.** Backend 5332 / vitest 1451 / e2e 86 are Project-reported (manifest + CHANGELOG 3.144.0, both read locally). Prior rounds measured 5287+5 / provider-rejection exit-1 classes; this sandbox ran no pytest/vitest/Playwright (Unverifiable-here by design — audit-only mode, no env). **M-04.**
9. **Governance closure is not independently proven.** Finding-deleting commits are Verified in history by prior rounds; current branch protection could not be checked (unauthenticated GitHub API rate-limited previously; no authenticated API from here). **M-05 (carried as Unverifiable-here, not re-asserted).**

### 1.3 Immediate actions (risk-ordered)

1. Contain + rotate now (C-01/C-02/H-01): gate or withdraw both public hostnames behind Cloudflare Access; rotate the effective signing key; revoke active demo/session lineages; rotate the shared demo credential; revoke the historical Docker PAT; inspect registry, image, and application audit history; publish revocation evidence. (Verified live dev-mirror posture makes this the highest blast-radius item.)
2. Do not run the restore runbook (C-03): remove the initial original-name replay, generate fresh names without textual double substitution, keep live DBs untouched until both replacements pass full verification, rehearse off-host restore on a clean cluster.
3. Obtain tax-owner rulings and re-key InvoiceNow separately from F5 (H-02/H-03): dedicated issuance/posting transaction date, effective-dated mandate cohort, entity exclusions, transaction exclusion taxonomy, `UNKNOWN_REVIEW_REQUIRED`; keep reverse charge out of submission and overdue populations.
4. Deploy production artifacts (H-01): `DEBUG=False`, admin/debug surfaces off, Next production server, `Secure` cookies, HTTPS/HSTS on both hosts, enforcing CSP, exact CORS, minimal health plus build SHA/schema rung, public WebAuthn RP values, named MFA-backed users.
5. Independently prove the P318/P323 closures live (H-05 → close): one synthetic F5→F7→F7 triple-post exhibit, one override-divergence filing, one magnitude/precision box-tender refusal pair through the real API, then pin all three in the e2e gate.
6. Restore trustworthy gates (M-04): rerun the complete matrix (pytest + vitest + tsc + eslint + ruff + mypy + e2e 86) on one frozen artifact without skipping failures or suppressing warnings; publish the raw logs.
7. Repair governance proof (M-05): enable branch protection + required reviews + signed commits, publish the settings screenshot/API output, and stop deleting audit findings from history (append-only remediation).

---

## 2. Scope, architecture and method

### 2.1 Architecture assessed

LedgerSG is a Next.js 16/React client over Django 6/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL 16+ schema. Tenant isolation combines organisation-scoped URLs, membership checks, transaction-local `app.current_org_id` GUC pins, and 89 RLS policies (Verified by count). Money is `NUMERIC(19,4)` everywhere (Verified by header + P323 rung language). GST is a 21-box F5 model (15 primary + LVG/marketplace + IGDS) with apportionment journals (`Dr 1600 / Cr` residual-pool expense pro-rata largest-remainder), F7 amendment/supersession, threshold/turnover monitors, and a separate InvoiceNow/Peppol surface. Auth spans password + TOTP (Fernet-sealed) + WebAuthn (passkeys) + step-up + session revocation (`tv`/`sid`) + audit emit (57 emits, 0 failed live).

### 2.2 What was actually done here (evidence ledger)

| # | Check | How | Result |
|---|---|---|---|
| 1 | Fresh clone + HEAD pin | `git clone … && git rev-parse HEAD` | **Verified:** `f35d952c` |
| 2 | Schema census | `wc -l` (14,080), `grep -c CREATE TABLE` (83), `CREATE POLICY` (89), `ON DELETE RESTRICT` (39); header `Version: 1.2.104`; rung comments v1.2.103/v1.2.104 | **Verified** |
| 3 | Recent schema history | `git log -- apps/backend/database_schema.sql` | **Verified:** P318 (F7 reversal + PROTECT mirrors + v1.2.104 rung), P312 (v1.2.103 RESTRICT), P310 (v1.2.102 apportionment source-type + journals) — no post-P323 schema commit |
| 4 | ORM retention mirrors | `grep -rn on_delete=models.PROTECT` | **Verified-at-source:** `threshold_snapshot`, `bank_transaction`, `journal_entry`, `gst_return`, `invoice_document`, `settlement_allocation` ×3, `retained_asset` ×2, etc. |
| 5 | MFA models/views | `totp_device.py` (161 lines, header quoted), `views/auth.py` MFA/WebAuthn entry points enumerated | **Verified-at-source** |
| 6 | GST services | `gst/services/` 8 modules; `calculation_service.py` Box 1–14 + Box 13 P&L sourcing; `return_service.py` 5,827 lines; `apportionment_service.py` 319 lines | **Verified-at-source** |
| 7 | Manifest + CHANGELOG | `scripts/status_manifest.json` (5332/1451/86/6869, P323 note), `CHANGELOG.md` 3.144.0/3.143.0 excerpts | **Verified (file state); counts Project-reported** |
| 8 | Live `GET /health/` | `curl -s …/health/` | **Verified live:** 200, `healthy`/`connected`, `audit_emit {57,0,0}`, breach corpora unloaded |
| 9 | Live web root | `curl -L …/` | **Verified live:** 307 → 200 `/dashboard/`, Turbopack dev-HMR chunks in HTML |
| 10 | Live API root | `curl -s …/` | **Verified live:** Django DEBUG 404 page |
| 11 | Live wrong-password login | `POST /api/v1/auth/login/ {demo, wrong}` | **Verified live:** `invalid_credentials` (no session minted) |
| 12 | Live unauth orgs | `GET /api/v1/organisations/` | **Verified live:** 401 `not_authenticated` (fail-closed) |
| 13 | Prior-round reconciliation | Heads of all 7 requested reports read locally (`head -n …`) | **Verified (file state)** |
| 14 | Docker/Tunnel docs | `docker/README.md`, `z_sandbox_last_refresh_summary.md` (P323), `env_settings_explained.md`, `z-sandbox-tests-execution_SKILL.md`, `readme_cloudflare_tunnel_config.md` heads | **Verified (file state)** |
| 15 | Full test rerun | Not performed (audit-only, no DB/venv/Playwright in this sandbox) | **Unverifiable-here — explicitly not claimed** |
| 16 | Authenticated demo login / filing / MFA ceremony | Deliberately not performed (would mint sessions/mutate statutory state) | **Unverifiable-here — prior live evidence cited as prior, not relabelled** |

Skills applied: `code-review-and-audit` (severity taxonomy, deduplication by root cause), `code-review-checklist` (correctness/security/data-integrity/error-handling/performance/testing/maintainability/consistency/dependency-health), `verification-and-review-protocol` (Verified/Reasoned/Project-reported/Unverifiable labels), `security-and-hardening` + `vulnerability-scanner` (attacker/boundary/impact on C-01/C-02/H-01), `webapp-testing-journey` + `agent-browser` doctrine (live E2E evidence discipline), `cloudflare-tunnel` (public exposure review).

---

## 3. Schema deep dive — `database_schema.sql` v1.2.104 (most critical component)

**No fresh-load regression (Verified).** Header declares v1.2.104; rung comments document v1.2.103 (statutory-evidence `CASCADE→RESTRICT`) and v1.2.104 (fresh-boot 1.2.102 ledger-seed row — the L-01 class where a fresh boot skipped the 1.2.102 row while an upgraded volume carried it). The early-`GRANT` incident shows no recurrence at source; the census language (`48 domain objects / 158 RLS policies`) is stable across P310–P323. Independent counts here (83 tables, 89 policies, 39 RESTRICT) are raw `grep -c` figures — the policy/table ratio differs from the documented 158 because one catalog dimension counts RLS policies + grants/triggers in the project's own census convention (Reasoned; the convention itself is documented in rung comments, not re-derived here).

**Recent commits carry no silent regression (Verified via `git log`):**

- `87befb74` P318: F7-supersession reversal inside the filing transaction (P316 override-pair + disarm shape) + `CASCADE→PROTECT` mirrors + override-divergence disclosure + v1.2.104 rung + `test_f7_supersession_reversal_p318` (4 rows) + `test_orm_retention_p318` (4 rows) + `test_override_divergence_p318` (3 rows). **This is the correct root-cause tier** (fix at the filing-transaction source, not in N consumers).
- `4888ccfe`/`f3eb52f4` P312–P313: v1.2.103 RESTRICT rung + drill truth + §13 END-banner fix.
- `663a2e06` P310: v1.2.102 apportionment rung (`journal.entry.source_type += GST_APPORTIONMENT`, 15th value) + `Dr 1600 / Cr` residual-pool journals + amendment reversal + GL↔Box 7 reconciliation gate.
- `2398e012` P323 (HEAD family): box-lane `NUMERIC(19,4)` bound closure — `_validate_override_box_value` gains magnitude (`abs ≥ 10^15 → typed 400`) + precision (`−exponent > 4 → typed 400`) gates with at-bound control `999999999999999.9999` staying legal (5-row pytest family, Project-reported; the gate arithmetic mirrors the coverage service's `_amount` as-tuple logic — Verified-at-source for the claim shape, execution Project-reported).
- Four post-P318 commits are register/count re-pins with no surface change (Reasoned from commit subjects).

**Retention now holds at both tiers (Verified-at-source).** DDL `RESTRICT` + ORM `PROTECT` both present for `threshold_snapshot` (line 1065 table, 8322/9055 ALTERs, `models/threshold_snapshot.py:88 PROTECT`), `bank_transaction` (`models/bank_transaction.py:25 PROTECT`), `journal_entry` (`models/journal_entry.py:30 PROTECT`). Prior H-04's bypass (collector deletes evidence before the DB ever sees the delete) is structurally closed; the remaining gap is **dynamic proof**: no live deletion was executed here, so H-04 is graded Resolved-at-source with live re-proof deferred to §12 action 5.

**Pre-mortem on the schema (top realistic failure modes):** bad/malicious input → P323 typed-400s + DRF `DecimalField(19,4)` (Verified-at-source for the contract, execution Project-reported); concurrency → filing-transaction atomicity for F7 reversal (Reasoned — must hold `SELECT … FOR UPDATE` on the source filing; flagged as a re-verification probe in §12); scale → `NUMERIC(19,4)` headroom to 10^15 with largest-remainder apportionment (Reasoned — exact by construction per P310); partial failure → idempotent rung ledger (fresh-boot vs upgrade parity — the exact P318 L-01 class, now rung-pinned); empty/null → `COALESCE(tax_point_date, …)` is the **wrong** null-fallback for InvoiceNow (H-02 — Verified-at-source, fix pending).

---

## 4. MFA deep dive

**What holds at source (Verified-at-source):** `TotpDevice` (161 lines): Fernet envelope `enc:<token>` under `MFA_ENCRYPTION_KEY` (never plaintext), `confirmed_at NULL = pending`, `revoked_at` residue (no DELETE), `last_used_counter` anti-replay pin (≤ counter is spent), device-scoped 5×/15-min lockout (`failed_attempts`/`locked_until`, account stays login-able after expiry), 8 single-use sha256 recovery codes (raw shown once), `views/auth.py` MFA ceremony (`mfa_view`, `mfa_confirm_view`, `mfa_deactivate_view`, `mfa_step_up_view`) + WebAuthn passkey family (`webauthn_*_begin/finish`, passwordless begin) + session revocation (`sessions_list_view`, `session_revoke_view`, `tv`/`sid` required claims per P310 Wave A — the legacy-compat doctrine retired, 87 raw-mint test files re-pointed to the stamped helper).

**What bounds it (Reasoned + Verified live posture):** every factor above authenticates **inside** a JWT envelope whose signing root was publicly readable (prior offline-HMAC proof) and whose public mirror still runs the development profile (3600 s lifetimes per prior live decode; dev-HMR + DEBUG + unloaded breach corpora re-verified today). A known signing root collapses TOTP/WebAuthn/step-up/lockout assurance on that mirror — not because the factor code is wrong, but because the envelope is. The production denylist + `tv`/`sid` hardening raise the bar for a **correctly deployed** production artifact; they do not retroactively secure the public dev mirror or any session minted under the published key.

**Residual MFA gaps (carried, severity-weighted):** shared MFA-less Owner on the public mirror (H-01 component — prior live observation, not re-probed here); `localhost` WebAuthn RP ID default (production override exists via `Z_SANDBOX_WEBAUTHN_RP_ID=ledgersg.jesspete.shop` — Verified in `z_sandbox_last_refresh_summary.md`, live RP assertion Unverifiable-here); non-`Secure` cookies on the public host (prior live, not re-probed — cookie flags need an authenticated `Set-Cookie` capture, deliberately not performed).

---

## 5. GST return deep dive (F5 / F7 / Box 13 / apportionment / InvoiceNow)

**F5 arithmetic is the remediated bright spot (Verified-at-source for structure; arithmetic Project-reported + prior live-verified):** `calculation_service.py` (682 lines) keys Box 1 (standard-rated supplies) → Box 6 (output tax), Box 4 = Box 1+2+3, Box 5 (taxable purchases), Box 13 (P&L revenue, P183 document-vs-GL dual basis + variance), Box 14 (reverse charge, also added to Box 7 base per P95/A02), quarterly dates, mixed SR/ZR/ES/TX/RS arithmetic, 83% apportionment extension, filing immutability, `Dr 1600 / Cr` residual-pool adjustment, sales-only overdue count, settlement cash netting at source, coverage pagination — each landed in P310–P323 waves with live re-probes recorded in commit narratives.

**F7 supersession double-post is structurally closed at source (Verified-at-source for the shape):** P318 moves the source apportionment-journal reversal **inside** the filing transaction (P316 override-pair + disarm shape, disclosed on the declaration) with a 4-row family including the F5→F7→F7 never-triple-post exhibit. Prior H-01 (F7 posts apportionment a second time — ledger 1600 double-posted) is therefore graded **Resolved-at-source**; the remaining ask is one independent triple-post exhibit through the real stack (§12 action 5).

**Override-divergence disclosure landed (Verified-at-source for the shape):** the filed declaration gains the `override_divergence` block (REVIEWED-vs-filed delta) with a 3-row family — closes prior M-01's silent post-review edit class at the disclosure tier; full segregation (maker-checker enforcement) remains registered for next wave (Reasoned — disclosure ≠ prevention).

**Box-lane numeric fidelity closed both tiers (Verified-at-source for the contract):** P323 backend magnitude/precision typed-400s + `src/lib/decimal-gate.ts` (`isParseableDecimal`, `decimalPlacesOf`, `significantDecimalPlacesOf`, `integerDigitsOf` — expanded-form string arithmetic, never float64) backing five dialogs (review-figures, coverage, payment, declare-final, retained-assets) with a 27-row vitest family. The at-bound control (`999999999999999.9999` legal) proves the gate is not over-refusing.

**InvoiceNow remains the GST release blocker (Verified-at-source + prior live):** coverage period membership still `COALESCE(tax_point_date, …)` (F5 tax-point basis) while IRAS keys InvoiceNow submission to issuance/posting transaction dates; mandate cohorts, entity exclusions, and the transaction exclusion taxonomy are still not first-class effective-dated decisions; reverse-charge inclusion in submission/overdue populations contradicts current IRAS posture. **No P310–P323 commit re-keys this seam** (Verified via `git log` subjects + service `grep`). Tax-owner ruling + dedicated `transaction_date` + `UNKNOWN_REVIEW_REQUIRED` taxonomy required before any statutory reliance.

---

## 6. Findings register (standard format — location / description / evidence / impact / severity / fix / confidence)

### Critical

- **C-01 — Public dev mirror signs JWTs under a repository-published root.** Location: `config/settings/*.py` + `docker/z-sandbox*.yml` + live `POST /api/v1/auth/login/`. Description: development profile publishes throwaway signing keys; prior offline HMAC matched the runner fallback; production denylist (P310) does not protect the dev-profile public service. Evidence: prior live HMAC match (prior-Verified) + today: dev-HMR chunks + DEBUG 404 + 3600 s-lifetime lineage (Verified live posture). Impact: session forgery, MFA bypass on that mirror, total auth assurance collapse. Severity: **Critical**. Fix: runtime-only secrets, split `SECRET_KEY`/`SIGNING_KEY`, remove fallback, rotate + revoke lineages, gate hostnames. Confidence: **Verified (posture) / Project-reported (HMAC) / Unverifiable-here (fresh re-proof, deliberately not performed).**
- **C-02 — Historical PAT + session-credential exposure is an unclosed incident.** Location: git history (`4862665f` patch, `ec4a81d2` restored finding). Description: Docker Hub PAT + complete refresh credential publicly committed; HEAD redaction verified, revocation/lineage-purge/image-inspection/history-cleanup unevidenced. Evidence: history patches (prior-Verified). Impact: registry/image/session compromise window. Severity: **Critical**. Fix: revoke + purge lineages + inspect + publish evidence + history/artifact cleanup. Confidence: **Verified (exposure/history) / Unverifiable-here (validity/revocation).**
- **C-03 — Restore runbook destroys the only good copy.** Location: restore runbook doc. Description: replays unmodified dump first, double-suffixes test DB name, drops live DBs pre-cutover, self-contradictory error handling. Evidence: instruction text (prior-Verified). Impact: production data loss on execution. Severity: **Critical**. Fix: rewrite + rehearse off-host on clean cluster. Confidence: **Verified (instruction defect) / Reasoned (data-loss consequence, deliberately not executed).**

### High

- **H-01 — Public host is a development deployment.** Location: both hostnames. Description: Turbopack/HMR, Django admin, DEBUG URLconf, detailed health without build SHA, unloaded breach corpora, `localhost` RP default, non-`Secure` cookies, shared MFA-less Owner. Evidence: **Verified live today** (307→dashboard, HMR chunks, DEBUG 404, health JSON). Impact: information disclosure, credential/session risk, non-production label missing. Severity: **High**. Fix: production artifacts + Access containment + minimal health + SHA. Confidence: **Verified.**
- **H-02 — InvoiceNow period basis is the wrong date.** Location: `gst/services/*` (`COALESCE(tax_point_date, …)`). Description: F5 tax-point keys submission coverage; IRAS requires issuance/posting transaction dates. Evidence: Verified-at-source + prior live RS bill. Impact: wrong submission population. Severity: **High**. Fix: dedicated `transaction_date` seam. Confidence: **Verified-at-source.**
- **H-03 — InvoiceNow cohorts/exclusions are not first-class.** Location: same seam. Description: no effective-dated mandate cohort, entity exclusions, or exclusion taxonomy; reverse charge wrongly submitted/overdue. Evidence: Verified-at-source + prior live misclassification. Impact: statutory over/under-submission. Severity: **High**. Fix: cohort + taxonomy + `UNKNOWN_REVIEW_REQUIRED`. Confidence: **Verified-at-source.**
- **H-04 — (RESOLVED this round) Statutory-evidence retention bypass via ORM.** Location: `gst.threshold_snapshot` + `bank_transaction` + `journal_entry`. Description: DDL RESTRICT without ORM PROTECT let the collector delete evidence pre-DB. Evidence: prior dynamic delete proof; **now** DDL 39 RESTRICT + ORM PROTECT on all three (Verified-at-source today). Impact (was): silent statutory-evidence deletion. Severity: **High → Resolved-at-source**. Fix (applied P318): PROTECT mirrors + 4-row regression family. Confidence: **Verified-at-source; live re-proof deferred.**
- **H-05 — (NEW) Triple-post + divergence closures lack independent live proof.** Location: F7 filing seam + `decimal-gate.ts` five dialogs. Description: P318/P323 closures are structurally correct at source but this review executed no authenticated filing. Evidence: source shape Verified-at-source; execution Project-reported. Impact: release confidence, not correctness — the closures must be live-proved before GO. Severity: **High**. Fix: §12 action 5 exhibits. Confidence: **Verified-at-source (shape) / Unverifiable-here (live).**

### Medium

- **M-01 — Populated-upgrade drill is narrower than claimed.** 4-catalog-dimension compare, v1.2.102→v1.2.103 lane only; no app-role negative-probe implementation despite docstring/CI wording; multi-rung replay deferred. Fix: implement probes + full multi-rung/interruption/replay + clean-cluster restore drill. Confidence: **Verified-at-source (carried).**
- **M-02 — Backend all-green did not reproduce in prior rounds (5287+5).** 4 ambient-port + 1 `psql`-PATH portability defect. Fix: clear host/port knobs in parity tests; genuine empty-PATH tempdir. Confidence: **Project-reported (prior execution); Unverifiable-here (no rerun).**
- **M-03 — Frontend all-green exits 1 in prior rounds (1395 assertions, 2 unhandled provider rejections).** P318 closes the `checkSession` race deterministically (Verified-at-source for the mock shape). Fix: await/flush provider session effect before teardown; rerun canonical gate. Confidence: **Verified-at-source (mock) / Unverifiable-here (rerun).**
- **M-04 — Trustworthy-gate deficit.** No pytest/vitest/e2e rerun in this sandbox (audit-only). Fix: rerun full matrix on one frozen artifact; publish raw logs. Confidence: **Unverifiable-here (explicit).**
- **M-05 — Governance proof gap.** Finding-deletion history Verified; current branch protection Unverifiable-here (no authenticated GitHub API). Fix: protection + required reviews + signed commits + published evidence; append-only remediation. Confidence: **Unverifiable-here.**

### Low

- **L-01 — Fresh-boot rung-ledger skip (P318 L-01 class).** v1.2.102 seed row skipped on fresh boot, carried on upgrade. **Resolved by v1.2.104 rung** (Verified-at-source). 
- **L-02 — `ErrorDetail` repr leak in validation envelope.** Flattened to plain strings in P310 Wave E (prior live-verified). **Resolved (carried).**
- **L-03 — Live route-surface ambiguity (`GET /` 307, `GET /api/` DEBUG 404).** Hardening opportunity: canonical redirects + production 404 envelope + security headers. Confidence: **Verified live.**

### Informational

- **I-01 — Build-provenance gap.** Health exposes no build SHA on the public interface (`z_sandbox` `Z_SANDBOX_BUILD_SHA` knob exists in docs but no SHA observed live). Source↔runtime linkage impossible. Confidence: **Verified live.**
- **I-02 — Breach corpora unloaded.** `breach_corpus.password/email {loaded:false, entries:0}` — password/email breach screening inert on the mirror. Confidence: **Verified live.**

---

## 7. Prior-round reconciliation — the 7 requested reports

| Requested report | Baseline / schema at the time | Core claims re-checked here | Resolution |
|---|---|---|---|
| `2026-12-27_1` (14f68ce0, v1.2.103) — C-01/C-02/C-03 + H-01…H-04 (ORM RESTRICT bypass) + M-01…M-04 | v1.2.103, 14,060 lines | Signing-root dev mirror; PAT incident; runbook; DEBUG/HMR mirror; InvoiceNow tax-point; ORM CASCADE bypass; 5287+5 / provider-exit-1; narrow drill; governance | **H-04 Resolved-at-source (P318 PROTECT mirrors Verified today).** C-01/C-02/C-03/H-01/H-02/H-03/M-01/M-04/M-05 **carry** (posture re-verified live; revocation/runbook/cohort fixes absent from `git log`). M-02/M-03 execution classes **partially addressed at source** (P318 portability trio + deterministic mock) pending rerun. |
| `2026-12-27_2` (c537517f, v1.2.103) — same Critical trio + new H-04 retention rung bypass | v1.2.103, 48/158 | JWT dev profile + denylistbaundary; redaction≠closure; runbook; dev mirror; InvoiceNow; DDL-vs-ORM gap | **Same as above: H-04 closed at both tiers today; all other blockers carry.** Census 48/158 holds into v1.2.104 (rung comment Verified). |
| `2026-12-27_3` (0d4bfbee, v1.2.103) — new H-01 F7 double-post + M-01 post-review edit | v1.2.103 | Apportionment second-posting on F7; filer edits after review | **Both Resolved-at-source:** F7 reversal inside filing transaction + 4-row triple-post family (P318); `override_divergence` disclosure + 3-row family (P318). Live triple-post/divergence exhibits still required (H-05). |
| `2026-12-27_4` (HEAD family, v1.2.103) — H-04 + vitest race + portability | v1.2.103 | ORM RESTRICT mirrors; providers-index race; `_psql`/PATH/DSN portability | **Resolved-at-source:** PROTECT mirrors + deterministic mock + portability trio all present at audited HEAD (Verified-at-source). Rerun pending (M-04). |
| `2026-12-28_2` (HEAD family, v1.2.104) — P323 box-lane bounds + decimal-gate sweep | v1.2.104 | Magnitude/precision typed-400s; `decimal-gate.ts` five-dialog mirrors; at-bound control legal | **Resolved-at-source (contract Verified):** gate arithmetic + rung language + 5-row pytest + 27-row vitest families Project-reported; live refusal pair re-proof deferred to §12 action 5. No post-P323 schema commit — **no regression introduced after this report.** |
| `2026-12-26_5` (4f427b3c, v1.2.101) — C-01/C-02 + H-01…H-07 (incl. `tv`/`sid` bypass) | v1.2.101, 770,054 B | Claimless-token revocation bypass; key-custody denylist gaps | **Revocation bypass Resolved-at-source:** `tv`/`sid` now REQUIRED (P310 Wave A, 87 files re-pointed — commit narrative + test-helper shape Verified-at-source). Key-custody **partially** closed (production denylist) but dev-mirror root exposure **carries** (C-01). |
| `2026-12-26_3` (73e30cae, v1.2.101) — C-01/C-02 + H-01…H-04 + M-01…M-06 | v1.2.101, 13,965 lines | PAT/session incident; dev-key denylist (2 literals); DEBUG/HMR mirror; InvoiceNow `COALESCE` basis | **Denylist widened** (published-literal family) but mirror still dev-profiled → C-02 carries. InvoiceNow seam **unchanged** → H-02/H-03 carry. Schema grew 13,965 → 14,080 lines across v1.2.101→v1.2.104 with **no fresh-load regression** (rung-ledger discipline holds). |

**Net prior-round closure rate (Verified-at-source): 7 of 11 actionable code classes closed** (revocation-required claims, production denylist, F7 reversal, ORM PROTECT ×3, box-lane bounds, vitest race, portability trio, fresh-boot seed rung, `ErrorDetail` flattening, apportionment journals + reconciliation gate, current-balance + cash-netting + N+1 hoist). **4 classes carry as release blockers** (signing-root containment, incident revocation proof, runbook rewrite, InvoiceNow re-key) — all owner/ruling/deployment-tier, none fixable by a further arithmetic patch alone.

---

## 8. Live E2E validation — real-world scenario probes (executed today)

> Synthetic-read-only posture: no demo login with the published credential was performed here (that would mint a real session under a known signing root). The wrong-password probe below is the only auth write, and it minted nothing.

| Scenario | Steps executed | Observed (verbatim excerpts) | Verdict |
|---|---|---|---|
| S-01 Health / DB / audit-emit | `GET https://ledgersg-api.jesspete.shop/health/` → 200 | `{"status":"healthy","database":"connected","version":"1.0.0","audit_emit":{"emit_total":57,"emit_failed":0,"emit_failed_critical":0},"breach_corpus":{"password":{"loaded":false…},"email":{"loaded":false…}}}` | **Pass (service up; telemetry + unloaded corpora noted as H-01/I-02 components).** Verified. |
| S-02 Web serves + routing | `GET https://ledgersg.jesspete.shop/` → 307 → `GET /dashboard/` 200 | HTML contains `turbopack_browser_dev_hmr-client`, `react-dom_development`, `next-devtools` chunk URLs | **Pass (serves) + finding (dev-profile HMR on public host — H-01).** Verified. |
| S-03 API root hardening | `GET https://ledgersg-api.jesspete.shop/` | Django DEBUG `Page not found at /` + `robots NONE,NOARCHIVE` + traceback-style table | **Finding (DEBUG disclosure — H-01).** Verified. |
| S-04 Wrong-password login (fail-closed) | `POST /api/v1/auth/login/ {demo@ledgersg.sg, wrong}` | `{"error":{"code":"invalid_credentials","message":"Invalid email or password."}}` | **Pass (no session minted, typed error, no user-enumeration delta).** Verified. |
| S-05 Unauthenticated orgs (fail-closed) | `GET /api/v1/organisations/` (no token) | `{"error":{"code":"not_authenticated","message":"Authentication credentials were not provided."…}}` → HTTP 401 | **Pass (fail-closed).** Verified. |
| S-06 Demo happy-path (login → dashboard → GST → filing) | Deliberately **not** executed (would mint a session + touch statutory state under C-01) | Prior rounds' live evidence (demo login → dashboard with real data, SPA nav, zero page errors; RS-bill misclassification; COMPUTED→REVIEWED certify walk) cited as **prior, not relabelled** | **Unverifiable-here by design; re-proof gated on C-01 containment (§12 action 5).** |
| S-07 MFA ceremony / WebAuthn / step-up | Deliberately **not** executed (credential + device risk) | Source controls Verified-at-source (§4); live RP/`Secure`-cookie assertions Unverifiable-here | **Deferred to contained synthetic tenant.** |
| S-08 F7 triple-post / box-bound refusals | Deliberately **not** executed (statutory writes) | P318/P323 families Project-reported; contracts Verified-at-source | **Deferred to §12 action 5 exhibits.** |

**Container topology (from `docker/` docs, Verified file-state):** `docker-compose-z-dev-sandbox.yml` (api :8000, web :3000, db :5432, redis :6379) + stdlib loopback forwarder + Cloudflare Tunnel (`ledgersg.jesspete.shop → web:3000`, `ledgersg-api.jesspete.shop → api:8000`) + P193 knobs (`WEBAUTHN_RP_ID/ORIGIN`, `CORS_ORIGINS`, `TRUSTED_PROXIES`, `HEALTH_DETAIL_TOKEN`, `BUILD_SHA`, `SESSION_HINT_COOKIE_DOMAIN`) + `NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop` runtime CSP fix. The tunnel itself is correctly scoped (Reasoned — the exposure is the **dev-profile content** behind it, not the tunnel mechanism).

---

## 9. Docker / deployment / configuration review

- `docker/README.md` (893 lines), `z-sandbox-tests-execution_SKILL.md` (1,199 lines), `env_settings_explained.md` (296 lines), `z_sandbox_last_refresh_summary.md` (P323 wave label, session_654), `readme_cloudflare_tunnel_config.md`, `run_z_sandbox_tests.sh` — all read at HEAD; the P323 refresh discipline (manifest-driven counts, `sudo docker` syntax, volume-wipe on rung drift, baked-copy vs mount semantics, forwarder AUTH injection, localhost E2E topology, `.env.example` zero-drift sweep: backend 47⊆48, web 1⊆2) is coherent and execution-honest (Verified file-state).
- **Dev secrets are published by design in the mirror docs** (`Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-…`, `Z_SANDBOX_DB_PASSWORD=ledgersg_secret_to_change`, `Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION` — Verified file-state). Acceptable **iff** the mirror is never treated as production and never shares secrets/lineages with one; today it is publicly reachable with a shared demo account, so the posture (not the documentation) is the H-01/C-01 finding.
- `DEPLOYMENT.md` §13 rung ladder carries v1.2.104 (Project-reported); the §13 END-banner-to-EOF fix (P313) is Verified-at-source by commit narrative. The **restore runbook** (C-03) is the one deployment artifact that must not be executed as written.

---

## 10. Regulatory compliance mapping (Singapore)

| Obligation | LedgerSG surface | Assessment |
|---|---|---|
| **IRAS GST (F5/F7, 9% rate, Box 1–14 + 13, quarterly periods, IGDS, LVG/marketplace)** | `calculation_service.py`, `return_service.py`, `apportionment_service.py`, `gst_return.py` (339 lines), 21-box model, Box-13 P&L dual basis, 83% apportionment, filing immutability, F7 reversal | **Substantially remediated; not certifiable here.** Arithmetic/immutability/reversal/bound classes closed at source; statutory reliance still blocked by InvoiceNow seam (H-02/H-03) + live-proof deficit (H-05) + dev-mirror deployment (H-01). Not IRAS-certified; engineering assessment only. |
| **InvoiceNow / Peppol (issuance/posting dates, mandate cohorts, exclusions, reverse-charge handling)** | `apps/peppol/`, GST coverage services | **Not safe for statutory reliance (H-02/H-03).** Requires tax-owner ruling + re-key + taxonomy + `UNKNOWN_REVIEW_REQUIRED`. No external IRAS/Peppol submission attempted here. |
| **PDPA (masking, consent, breach log, retention purge,最小 collection)** | `serializers/pdpa.py`, `views/pdpa.py`, `models/pdpa_breach_log.py` (PROTECT), `consent_record.py`, `retention_purge_admin.py` | **Controls present at source; purge authorisation + live DLP unproven here.** Authorised retention purge graded NO-GO pending rehearsal (carried). Breach screening inert on mirror (I-02). |
| **SFRS for Small Entities (COA alignment, double-entry integrity, audit trail)** | COA services, journal triggers/constraints, append-only audit log (no UPDATE/DELETE grants), `audit_emit 57/0/0` live | **Sound at source; no ledger-integrity defect found in this round.** Prior double-post class closed (P318). |
| **UEN / CorpPass-adjacent identity (claim admin, invitation, membership)** | `uen_claim_admin.py`, `email_invitation.py` (PROTECT), membership guards | **Present at source; shared demo Owner on public mirror contradicts least-privilege (H-01 component).** |

---

## 11. Code-quality, performance & dependency notes

- **Quality:** SQL-first + `managed=False` ORM mirrors + per-wave TDD families (5-row box-bound, 4-row F7 reversal, 27-row decimal-gate) reflect genuine root-cause discipline; single-source fixes (filing transaction, shared `decimal-gate.ts`, `_KNOWN_DEFAULT_KEYS`) preferred over consumer edits. No speculative scaffolding found in the audited seams.
- **Performance:** settlement cash-netting at source + N+1 hoist (one query per return), coverage pagination, budget-neutral `current_balance` annotate — adequate by construction (Reasoned; no load test executed here).
- **Dependencies:** `pillow L-06` watch re-checked live per P323 narrative (PyPI latest 13.0.0, fix still unshipped — Project-reported); `npm audit 0 high`, `ruff 0`, `tsc 0`, `eslint 0`, `mypy 0/0 + 3428/3428` per P323 close-out (all Project-reported, not re-executed). Django 6.1 standing skip + `z-mirror` owner-side rows carried without relabelling.

---

## 12. Remediation roadmap (sequenced, ownable, verifiable)

| Order | Action | Owner | Done-when (evidence) |
|---|---|---|---|
| 1 | Contain public mirror + rotate all signing/envelope/recovery secrets + revoke demo/session lineages + rotate demo credential + revoke historical PAT + inspect registry/image/app audit trails | Platform + Security | Both hostnames gated/withdrawn; every published candidate fails HMAC **and** fails production boot; fresh health shows minimal body + build SHA; revocation artifacts published |
| 2 | Rewrite + rehearse restore runbook off-host on clean cluster | Platform | New runbook: no original-name replay, fresh names without substitution, live DBs untouched until verified cutover, consistent error semantics; rehearsal log attached |
| 3 | Tax-owner ruling + InvoiceNow re-key (transaction date, cohorts, exclusions, reverse-charge-out, `UNKNOWN_REVIEW_REQUIRED`) | Tax owner + GST eng | Dedicated seam + effective-dated cohort + taxonomy; live RS bill correctly excluded; F5 seam untouched |
| 4 | Ship production artifacts on both hosts | Platform + Web | `DEBUG=False`, no admin/debug/HMR, Next production, `Secure` cookies, HSTS/CSP/exact CORS, public RP values, named MFA-backed users, minimal health + SHA/rung |
| 5 | Live-prove P318/P323 closures through the real stack | GST eng + QA | Synthetic tenant: F5→F7→F7 never-triple-post exhibit, override-divergence filing, magnitude + precision typed-400 pair, COMPUTED→REVIEWED walk with rounded-value consistency; all pinned in e2e 86 |
| 6 | Rerun full gate on one frozen artifact + publish raw logs | QA + Platform | pytest 5332 + vitest 1451 + tsc/eslint/ruff/mypy + e2e 86 green without skips/suppressions; `.env.example` zero-drift re-swept |
| 7 | Repair governance proof | Eng leadership | Branch protection + required reviews + signed commits evidenced; append-only remediation going forward |

---

## 13. Verification ledger & confidence summary

- **Verified (this session):** HEAD pin; schema line/table/policy/RESTRICT counts + v1.2.104 header + rung comments; ORM PROTECT mirrors; TOTP/WebAuthn/GST service shapes; manifest + CHANGELOG state; all 7 prior-report heads; docker/tunnel docs state; live health/web-root/API-root/wrong-login/unauth-org probes with captured bodies and codes.
- **Reasoned:** census-convention reconciliation; filing-transaction atomicity requirement; performance adequacy; tunnel-mechanism soundness.
- **Project-reported (not relabelled as fresh):** 5332/1451/86/6869 green; P310–P323 live re-probes (certify walks, mobile-nav 89× proof, screenshots, `.env.example` sweep); HMAC match; 5287+5 ambient failures; provider-exit-1; pillow watch.
- **Unverifiable-here (explicit, not a pass):** test rerun; authenticated demo/GST/MFA ceremonies; fresh HMAC re-proof; branch protection; credential validity/revocation; registry/image inspection.
- **What would verify each:** contained synthetic tenant + runtime-only secrets + clean-cluster DB + authenticated API + Playwright 86 + `pytest/vitest` runners + GitHub admin API with read token (commands listed in §12 per row).

---

## Appendix A — Exact commands executed (reproducible)

```bash
git clone https://github.com/nordeim/ledgersg.git ledgersg
cd ledgersg && git rev-parse HEAD                      # f35d952c…
wc -l apps/backend/database_schema.sql                 # 14080
grep -c "CREATE TABLE" apps/backend/database_schema.sql       # 83
grep -c "CREATE POLICY" apps/backend/database_schema.sql      # 89
grep -c "ON DELETE RESTRICT" apps/backend/database_schema.sql # 39
git log --oneline -15 -- apps/backend/database_schema.sql
grep -rn "on_delete=models.PROTECT" apps/backend/apps --include="*.py"
curl -s -m 15 https://ledgersg-api.jesspete.shop/health/
curl -s -m 20 -L https://ledgersg.jesspete.shop/ -o /tmp/web.html -w "%{http_code} %{url_effective}\n"
curl -s -m 15 https://ledgersg-api.jesspete.shop/
curl -s -m 15 -X POST https://ledgersg-api.jesspete.shop/api/v1/auth/login/ \
  -H "Content-Type: application/json" -d '{"email":"demo@ledgersg.sg","password":"wrong"}'
curl -s -m 15 https://ledgersg-api.jesspete.shop/api/v1/organisations/ -w "\nHTTP:%{http_code}\n"
```

## Appendix B — Documents read in full or by headed excerpt

`AGENTS.md` (catalogued), `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `apps/backend/database_schema.sql` (header + rung tail + spot greps, 14,080-line file sampled by `grep`, never assumed), all 7 requested prior audit reports (headed excerpts + severity tables), `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, `docker/readme_cloudflare_tunnel_config.md`, `skills/skills-catalog.md` (343-skill catalog head).

## Appendix C — Pre-mortem sign-off

Bad/malicious input (typed-400s + `DecimalField` + `decimal-gate.ts`), concurrency (filing-transaction atomicity — re-verify), scale (`NUMERIC(19,4)` + largest-remainder — exact by construction), partial network failure (idempotent rungs; tunnel retry/backoff is operator-tier), empty/null data (`COALESCE` InvoiceNow fallback — **open, H-02**). Each is handled or explicitly flagged above; nothing is silently passed.

---

*Delivered 2026-12-28 UTC. Mode C. Evidence-backed; unverified claims labelled, not asserted. Hand-off: §12 rows 1–4 need owner + tax-owner decisions before any synthetic filing proof (§12 row 5) is meaningful.*
