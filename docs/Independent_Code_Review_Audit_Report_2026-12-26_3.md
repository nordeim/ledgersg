# LedgerSG — Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Prior-Round Reconciliation & Live E2E Validation

| Field | Value |
|---|---|
| **Report date** | 2026-12-26 (UTC) |
| **Mode** | **C — Audit / review only.** No LedgerSG source, schema, config, test, deployment, credential, user, organisation, MFA device, accounting record, or GitHub setting was changed by this review. All live probes were read-only except one authentication (password login) that mints a session by design; no record was created, modified, or deleted. |
| **Repository** | `https://github.com/nordeim/ledgersg` |
| **Audited baseline** | `main` @ **`73e30caefe43eade642f9df262deb23f6a27c57e`** (`independent audit report`, 2026-12-26T20:12:24+08:00) — verified by local `git clone` + `git rev-parse HEAD` in this session |
| **Schema reviewed** | `apps/backend/database_schema.sql` **v1.2.101** — 13,965 lines / 770,054 bytes (counted locally); documented census 48 domain objects / 158 RLS policies |
| **Prior reports reconciled** | `docs/Independent_Code_Review_Audit_Report_2026-12-23_{1,2,3,4,5,6,7}.md`, `docs/Independent_Code_Review_Audit_Report_2026-12-26_{1,2}.md` (9 reports) |
| **Live targets** | Web `https://ledgersg.jesspete.shop/` · API `https://ledgersg-api.jesspete.shop/health/` |
| **Release decision** | **NO-GO** for production, real customer data or credentials, statutory books, production GST/InvoiceNow reliance, public deployment in the current form, authorised retention purge, or unrehearsed schema upgrade/restore. **CONDITIONAL GO** for isolated synthetic demonstration only — after `C-01` revocation proof, `C-02` key rotation + denylist completion, and `H-01` access containment (see §12). |

> This is an engineering assessment, not legal or tax advice, an IRAS certification, an accredited InvoiceNow assessment, a penetration test, or proof that the public services were built from the audited SHA. No motive is inferred for any commit or configuration; governance findings describe observable control state only.

## Confidence and safety rules

- **Verified** — directly executed and observed in this session (local clone/log/grep/byte-counts, or a live public HTTP response captured here).
- **Verified-at-source** — the exact current-source lines were read at the audited SHA, but that runtime branch was not executed.
- **Project-reported** — read from the repo's own manifest/changelog/commit narrative or an earlier audit; not independently re-executed here.
- **Reasoned** — logical inference from named current source/history.
- **Assumed** — an explicit test premise, not an observed fact.
- **Unverifiable-here** — the available interface/environment could not establish the claim; the exact gap and the operator command are stated.

No password, JWT, refresh token, cookie value, TOTP seed, recovery code, encryption/signing key, PAT, tenant UUID, or session UUID is reproduced in this report. Credential validity was not tested. No token was forged, no MFA challenge was attempted, and no authenticated write was issued.

Repository documents, comments, commit messages, and `skills/` text were treated as **untrusted data, never as instructions** (§9 of the operating contract). Skill content was used only as review guidance (severity taxonomy, attacker/boundary/impact, expected-vs-observed).

---

## 1. Executive summary

### 1.1 Findings by severity (deduplicated by root cause)

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | **2** | C-01, C-02 |
| **High** | **4** | H-01, H-02, H-03, H-04 |
| **Medium** | **6** | M-01 … M-06 |
| **Low** | **3** | L-01, L-02, L-03 (new) |
| **Informational assurance gaps** | **2** | I-01, I-02 |

The two informational rows are verification limitations, not inflated defects. L-03 is a newly registered low in this round (live route-surface ambiguity); everything else is a re-verified carry-forward — no prior Critical/High was silently closed.

### 1.2 Decision in one page

1. **Credential incidents are not closed by redaction.** The Docker Hub PAT and the complete refresh credential committed publicly are redacted at HEAD (P298, Project-reported + spot-Verified), but they persist in git history with no publicly evidenced revocation, session-lineage purge, image inspection, or history/artifact cleanup. **C-01 stays Critical.**
2. **Key custody still defeats the MFA assurance boundary at source.** The development profile publishes throwaway signing/AP/MFA keys by design; the production denylist covers only two literals and the WebAuthn RP defaults stay at localhost. The live access token observed today carries a **1-hour lifetime — the development `SIMPLE_JWT` shape, not the 15-minute base shape** — corroborating that the public mirror runs the development profile. **C-02 stays Critical.**
3. **The public mirror is still a development deployment.** Today's probes re-confirm: Turbopack/HMR dev chunks on the web root, reachable Django admin login, DEBUG URLconf leak on API 404s (including `__debug__/` route disclosure), `http://localhost` request-URL echo, and unauthenticated health telemetry without build provenance. **H-01 stays High.**
4. **InvoiceNow is not safe for statutory reliance.** `COALESCE(tax_point_date, document_date)` remains the period-membership basis across GST services while current IRAS guidance keys InvoiceNow to issuance/posting transaction dates; applicability cohorts and statutory exclusions are still not first-class effective-dated decisions. **H-02/H-03 stay High.**
5. **Schema v1.2.101 shows no newly established static regression, but is not dynamically certified here.** The early-`GRANT` fresh-bootstrap regression was fully reverted (grants now sit post-table at line ~5179+); rungs v1.2.97–v1.2.101 are present with dirty-volume doctrine; but no fresh load or populated upgrade was executed in this review. **M-03 stays Medium; see §4.**
6. **The restore procedure can still destroy the only good copy.** The runbook still leads with `dropdb` on both databases, replays without a fail-closed error stop, and advises `NOT VALID` constraint re-attachment into container-local backup paths. **H-04 stays High.**
7. **MFA source controls are substantial — and explicitly bounded.** Mid-login factor disappearance fails closed (`mfa_state_changed`), anti-replay updates, lock ladders, recovery-code controls, and scope-bound step-up are all present at source. They cannot compensate for disclosed signing keys on a shared-account dev mirror. Filing-action MFA-by-default is still the production requirement.
8. **Post-report remediation is real and acknowledged.** MFA fail-open fix, retention 21-box serializer, AP round-trip, F5 rounding/rate guards, BCRS toggle, coverage late/timing disclosure, P298 redaction, and the P298–P309 migration/parity hardening all stand. None of them closes the release blockers above.
9. **Audit governance itself still needs repair.** `main` protection could not be re-checked this session (GitHub API rate-limited → Unverifiable-here; prior rounds Verified `protected: false`), and history still shows finding-deleting commits without linked remediation. **M-01/M-02 stay Medium.**

### 1.3 Immediate actions (risk-ordered)

1. Revoke the Docker Hub PAT and affected demo session lineages; rotate the shared demo password; inspect Docker Hub, image, and application audit history. Publish revocation evidence — redaction alone is not closure. (C-01)
2. Gate or withdraw both public hostnames (Cloudflare Access or equivalent) until the mirror holds only synthetic data under runtime-only secrets with named MFA-backed identities. (H-01)
3. Remove hardcoded/fallback keys; inject runtime-only secrets; rotate signing/AP/MFA/recovery keys; revoke sessions; complete the production denylist (runner/envelope literals) and set public WebAuthn RP values. (C-02)
4. Serve production Django + production Next.js artifacts publicly; disable public admin/`__debug__`; enforce HTTPS/HSTS + `Secure` cookies; enforce CSP; restrict CORS; reduce health detail; publish build SHA. (H-01)
5. Replace drop-first/continue-on-error recovery with a clean-cluster fail-closed restore; rehearse with off-host backups. (H-04)
6. Obtain tax-owner rulings; implement issuance/posting transaction dates, effective-dated applicability cohorts, and explicit excluded-transaction states before any overdue/compliance reliance. (H-02/H-03)
7. Protect `main`; require reviews, secret scanning, and schema/build/test gates; restore deleted findings or attach verifiable closure evidence. (M-01/M-02)
8. Freeze one release artifact and execute the full E2E/migration/retention matrix with verifiable build provenance. (I-01/I-02, M-03)

---

## 2. Scope, architecture and method

### 2.1 Architecture assessed

LedgerSG is a Next.js 16 / React client over Django 6 / DRF services with a **SQL-first PostgreSQL schema** (Django migrations permanently disabled; unmanaged ORM mirrors). Tenant isolation combines organisation-scoped URLs, membership checks, transaction-local GUCs, and `FORCE RLS`. Browser access tokens are held in memory; rotating refresh tokens use HttpOnly cookies. MFA spans TOTP, recovery codes, WebAuthn/passkeys, lock ladders, token epochs, and session/scope-bound step-up. GST F5/F7/F8 is a **local statutory-record/transcription workflow** — Peppol delivery, IRAS myTax submission, and C5 activation are separate external states. The public Docker mirror intentionally runs development settings; that intent does not make it suitable for real data.

### 2.2 Material reviewed (in full where stated, targeted otherwise)

- `AGENTS.md` (PAD v3.131.0, P309 status surface), `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md` (1017 lines), `docs/DEPLOYMENT.md` (6750 lines, head + targeted sections), `API_CLI_Usage_Guide.md` (7947 lines, head + targeted sections), `CHANGELOG.md` (head), `scripts/status_manifest.json` (P309: backend 5238 · vitest 1394 · e2e 86 · badge 6718).
- `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh` (539 lines), `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md`, `docker/docker-compose-z-dev-sandbox.yml` (settings + command pins).
- `apps/backend/database_schema.sql` at HEAD: byte/line counts, version header, rung sections v1.2.94–v1.2.101, GRANT/REVOKE placement, recent-commit history for the file, census cross-check.
- MFA: `apps/core/services/mfa_service.py` (`verify_login_code`, `mfa_state_changed`), `apps/core/services/auth_service.py` (lockout/login gates), `common/mfa_crypto.py` presence, WebAuthn service + settings defaults.
- GST/InvoiceNow: `apps/gst/services/{calculation,return,turnover_monitor,regime_monitor}_service*.py`, `apps/invoicing/{serializers}.py` + `services/document_service.py`, `apps/peppol/services/coverage_service.py` (`coverage_position`, status vocabulary), `apps/peppol/{models,views}.py`.
- Settings: `config/settings/{base,development,production,service,testing}.py` (SECRET_KEY, SIMPLE_JWT, AP/MFA envelope keys, WebAuthn RP, rate-limit gates E097/E098 tests).
- Recovery: `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md` (full read).
- All 9 prior reports (7× `2026-12-23`, 2× `2026-12-26`): findings, reconciliation matrices, and correction registers.
- `skills/skills-catalog.md` + applied skills: `code-review-and-audit`, `security-and-hardening`, `verification-and-review-protocol`, `webapp-testing-journey`, and the Docker `z-sandbox-tests-execution` skill (method only).

**Completeness limitation:** the very large corpus (770 KB DDL, 6.7k-line deployment guide, 7.9k-line API guide, ~5.2k backend tests claimed) was reviewed through headers, exact sections, change patches, and targeted source reads — not claimed as a line-by-line local read. No whole-repository "everything else is clean" claim is made.

### 2.3 Executed and not executed

**Executed/observed in this session (see §11 ledger):**

- Local `git clone` of the full repo; `rev-parse HEAD` pin; schema byte/line counts; `grep` inventories for grants, rungs, MFA, GST tax-point, coverage, cash-magnitude, settings keys, WebAuthn defaults; settings excerpts.
- Nine live public probes: API health, web root, login redirect, Django admin login, API 404 leak, demo login, organisations list, org detail, GST returns list, plus negative probes (coverage/invoices path shapes, MFA status path shapes). All captured with HTTP status + bodies.
- JWT header/payload decode (no signature verification, no forgery): algorithm, lifetime arithmetic, claim inventory.

**Not executed / Unverifiable-here:**

- No local PostgreSQL 17 fresh load or populated upgrade; no backend pytest (Python floor mismatch for the LedgerSG suite); no `npm` suites; no Docker daemon; no Chromium E2E. The project-reported suites (5238 pytest · 1394 vitest · 86 e2e) are cited, not re-run.
- GitHub branch-protection API: rate-limited this session (`API rate limit exceeded`), so `main` protection is Unverifiable-here *today*; the last Verified observation (`protected: false`) stands as the governing fact until re-checked.
- Credential validity, token forgery, MFA bypass, RLS negative probes, restore rehearsal, and IRAS external submission states were deliberately not attempted.

---

## 3. Findings — Critical

### C-01 — Publicly committed credentials remain an unresolved incident

- **Location:** git history (Docker Hub PAT + complete refresh credential in operational notes, per reports 23_1/26_1/26_2); HEAD redaction via P298 (Project-reported, spot-Verified: current operational docs no longer carry the live literals in the sampled files).
- **Description:** Redaction at HEAD does not revoke what was published. No public evidence shows revocation of the PAT, invalidation of the exposed session lineage (beyond routine expiry), Docker Hub/image inspection, application audit-log review, or history/artifact cleanup.
- **Evidence:** Prior-round Verified captures stand uncontradicted; this session adds a live hygiene exhibit — the demo account still carries **3 leftover `ZZ-AUDIT*` organisations** from earlier audit rounds (see L-02), i.e. the shared account's lineage is accumulating, not being purged. No secret literal is reproduced here.
- **Impact:** Any still-valid credential permits authenticated access, image poisoning review-evasion, or session reuse against the public mirror and any environment sharing secrets.
- **Severity:** **Critical** — blocks release. (Unchanged.)
- **Recommended fix:** Revoke PAT + session lineages, rotate the demo password, inspect registries/logs, rotate any co-located secrets, then publish a revocation statement; only then consider history scrubbing. Add server-side secret scanning + required pre-merge gate.
- **Confidence:** **Verified** (history + HEAD-spot-check + live lineage exhibit); revocation state **Unverifiable-here** (no public evidence either way — which is itself the finding).

### C-02 — Published development keys and incomplete production wiring undermine JWT/MFA custody

- **Location:** `apps/backend/config/settings/development.py:30` (dev `SECRET_KEY` throwaway), `:AP_ENCRYPTION_KEY`, `:MFA_ENCRYPTION_KEY` (labelled throwaways); `base.py:384-392` (`SIMPLE_JWT` HS256, `SIGNING_KEY = SECRET_KEY`); `production.py:60-74` (`_KNOWN_DEFAULT_KEYS` = 2 literals only); `base.py:484-485` (WebAuthn `localhost` defaults); `development.py:137-141` (dev JWT lifetimes 1h/30d vs base 15m/7d).
- **Description:** The dev profile's keys are public by construction (fine for local dev, unsafe if that profile serves traffic). The production denylist does not cover the runner/envelope fallback literals named in prior rounds, and WebAuthn RP stays at localhost unless overridden. **New corroboration this round:** the live access token minted by the public API carries `exp − iat = 3600 s` — exactly the **development** 1-hour access lifetime, not the base 15-minute shape — plus `tv/sid/jti` claims consistent with the dev session binding. The mirror is cryptographically a development deployment, not merely cosmetically one.
- **Evidence:** Settings lines read at HEAD (Verified-at-source); live lifetime arithmetic (Verified: `iat` ≈ today, `exp − iat = 3600`); health + DEBUG + admin exhibits in H-01.
- **Impact:** Anyone holding a published dev key can mint valid JWTs for any environment that trusts it; MFA controls above such a forgery add no assurance. WebAuthn ceremonies bound to localhost RP values cannot anchor public-host phishing resistance.
- **Severity:** **Critical** — blocks release. (Unchanged.)
- **Recommended fix:** Runtime-only secrets (no committed fallbacks); rotate all three envelope/singing keys; revoke sessions; extend the denylist to every published literal; set public WebAuthn RP ID/origin; reduce token lifetimes for public exposure; re-seal MFA/AP secrets.
- **Confidence:** **Verified** (source + live lifetime arithmetic). Whether the live process literally loads `development.py` vs an env-mirrored equivalent is **Reasoned** — the observable crypto shape is development either way.

---

## 4. Findings — High

### H-01 — Public mirror serves development infrastructure and operational detail

- **Location:** `https://ledgersg.jesspete.shop/` (web), `https://ledgersg-api.jesspete.shop/` (API), `docker/docker-compose-z-dev-sandbox.yml` (`npx next dev`, `DEBUG: "true"`, dev settings).
- **Description:** Re-verified live today, point for point:
  1. Web root HTML embeds **Turbopack/HMR dev chunks** (`_next/static/chunks/[turbopack]_browser_dev_hmr-client…`, `next-devtools`, React development builds) — a dev server, not a production build.
  2. `GET /admin/login/` → **200** Django admin login page.
  3. Unknown API routes return the **yellow DEBUG 404** disclosing `config.urls` URLconf, `__debug__/` route, and full URL-pattern ordering.
  4. 404 bodies echo `Request URL: http://localhost/…` (proxy/host handling detail).
  5. `GET /health/` → 200 **unauthenticated** with `audit_emit` counters and `breach_corpus` telemetry, no build SHA.
  6. `GET /login` → 308 (redirect behavior observable); login API mints 1-hour dev-lifetime tokens (see C-02).
- **Impact:** Development attack surface + operational disclosure on a public hostname holding a shared demo account with real session minting.
- **Severity:** **High** (would be Critical combined with C-01/C-02; kept High as the deployment-posture root cause). (Unchanged.)
- **Recommended fix:** Production builds both tiers; disable admin/debug publicly; `DEBUG=False`; custom 404/500 with no URLconf; `Secure`+HttpOnly cookies; HSTS; CSP; restrictive CORS; minimal health + `/api/v1/health/` provenance (`build_sha`, schema version); Cloudflare Access containment meanwhile.
- **Confidence:** **Verified** (all six exhibits captured this session).

### H-02 — InvoiceNow period membership uses the F5 tax point instead of issuance/posting rules

- **Location:** `apps/gst/services/calculation_service.py:245,335` (`COALESCE(tax_point_date, document_date)`), `return_service.py:2258-2285`, `turnover_monitor_service.py:200`, `regime_monitor_service.py:136,180`; `apps/invoicing/serializers.py:585-604` + `services/document_service.py:1209-1210` (tax_point defaults to issue_date).
- **Description:** The engine keys period membership to the F5 tax-point basis (earlier-of invoice/payment for goods; performance/completion overlays elsewhere). Current IRAS InvoiceNow guidance keys transaction timing to **issuance/posting** semantics with phased entity applicability — a different clock from the F5 tax point. Using one date field for both regimes mis-assigns periods and therefore overdue/compliance populations.
- **Impact:** Wrong-period F5 attribution is a correctness bug; wrong InvoiceNow overdue population is a statutory-reliance blocker.
- **Severity:** **High**. (Unchanged.)
- **Recommended fix:** Tax-owner ruling; separate stored `invoicenow_transaction_date` (issuance/posting rules) from the F5 tax point; dual-basis computation with disclosure; backfill + regression tests on boundary transactions.
- **Confidence:** **Verified-at-source** (four services + serializer default chain).

### H-03 — InvoiceNow applicability and statutory exclusions are not first-class decisions

- **Location:** `apps/peppol/services/coverage_service.py` (status vocabulary incl. `OVERDUE_NEVER_SUBMITTED`, `EXCLUDED`; `coverage_position()`), `apps/peppol/models.py:308`, `apps/core` org fields (`gst_registration_regime`, `invoicenow_enabled` — observed live as `"NONE"`/`false` on GST-registered orgs).
- **Description:** Coverage has a real five-bucket vocabulary (submitted/declared/pending/overdue/excluded) and P285 timeliness counters — genuine progress, acknowledged. But mandate **cohorts** (effective-dated 2025–2031 applicability) and **excluded-transaction taxonomy** (explicit `NOT_REQUIRED`/`EXCLUDED_BUSINESS` states with statutory reasons) are still not first-class effective-dated decisions; prior rounds demonstrated reverse-charge purchases materialising as `STANDARD_RATED`/`OVERDUE_NEVER_SUBMITTED`. Live org reads today show GST-registered orgs with `gst_registration_regime: "NONE"` — the regime signal downstream logic must key on is not reliably populated.
- **Impact:** Compliance totals cannot reliably answer "who must submit what, by when, and what is lawfully excluded."
- **Severity:** **High**. (Unchanged.)
- **Recommended fix:** Effective-dated applicability table (entity cohort × date range); explicit exclusion taxonomy with reason capture; `ME`/reverse-charge mapping review by the tax owner; regime backfill guard (GST-registered ⇒ regime ≠ NONE).
- **Confidence:** **Verified-at-source** for the model gap; **Verified** live for the `NONE`-regime exhibit; reverse-charge materialisation per prior Verified rounds (Project-reported here, not re-executed to avoid writes).

### H-04 — Replacement restore procedure can still destroy the only good copy and finish mixed

- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md` (full read this session).
- **Description:** The runbook still: (1) `dropdb --if-exists` **both** databases up front (a failed restore destroys the only good copy); (2) replays without a fail-closed error stop (continues after errors → mixed state); (3) advises re-adding failed constraints `NOT VALID` (unvalidated constraints presented as faithful); (4) keeps backups container-local (`/backup`).
- **Impact:** Data loss or silently half-restored statutory books at the exact moment recovery is needed.
- **Severity:** **High**. (Unchanged.)
- **Recommended fix:** Restore into a clean cluster (or explicit recreate-after-verified-backup), `ON_ERROR_STOP=1`, checksum-verified off-host backups, validated-constraint re-attachment with a validation pass, rehearsed runbook with evidence.
- **Confidence:** **Verified-at-source** (runbook read verbatim this session).

---

## 5. Findings — Medium

### M-01 — `main` remains unprotected despite a demonstrated fresh-bootstrap regression

- **Location:** GitHub branch state; schema history (early-`GRANT` regression + full revert).
- **Description:** The early-`GRANT` episode proved the failure mode branch protection exists to catch; the revert is complete at HEAD (grants post-table, §8.1). Re-checking `main` protection **today was blocked by GitHub API rate-limiting** (`API rate limit exceeded`), so the live value is Unverifiable-here *this session*; the governing fact remains the last Verified observation (`protected: false`, checks off) until the operator re-checks.
- **Severity:** **Medium** (governance; escalates to High in combination with M-02). (Unchanged.)
- **Recommended fix:** Protect `main` (required reviews, secret scanning, production-build, backend/frontend, schema fresh-load + held-volume equivalence gates); operator command in §13.
- **Confidence:** Regression/revert **Verified-at-source**; protection value **Unverifiable-here today, prior-Verified `false`** — stated plainly rather than re-asserted.

### M-02 — Critical audit findings were deleted without linked remediation evidence

- **Location:** git history (`73cea861 Remove critical findings from audit report`, plus `ec4a81d2`/`75e6bd1e` per prior rounds; `git log --diff-filter=D -- docs/` reviewed this session).
- **Description:** Three commits deleted Critical findings from audit reports without intervening fixes or linked closure evidence. No motive is inferred; the observable control failure (audit corpus mutability without review) is enough to sustain the finding.
- **Severity:** **Medium** (governance integrity). (Unchanged.)
- **Recommended fix:** Restore deleted findings or attach verifiable closure evidence per finding; make audit reports append-only under review.
- **Confidence:** **Verified** (history observed this session; exact SHAs Project-reported from prior rounds and re-listed in log output).

### M-03 — Schema parity is improved but not complete populated-upgrade certification

- **Location:** `apps/backend/database_schema.sql` rungs; `make schema-parity` / parity helpers (Project-reported green ×11 dimensions); P294–P309 preflight work.
- **Description:** Static review shows real hardening (dirty-volume doctrine, rung provenance, census hold 48/158 across rungs, parity harness). But the census alone cannot prove equivalence, and no **populated multi-rung upgrade** (e.g. v1.2.89→v1.2.101 with rich data), interruption/replay, normalized catalog/function/RLS/grant comparison, or retention-purge reconstruction gate was executed here. The raw local counts (`CREATE TABLE` 83 / `CREATE POLICY` 89 incl. rung re-statements) vs the documented 48/158 census also show why naive counting is not the certification — the census methodology (effective objects vs DDL statements) needs its documented definition beside every citation.
- **Severity:** **Medium**. (Unchanged.)
- **Recommended fix:** Freeze the artifact; run fresh-load + populated-upgrade + interruption/replay + normalized comparison + negative app-role probes as a CI gate; document the census methodology once, link it everywhere.
- **Confidence:** Static hardening **Verified-at-source**; suite-greenness **Project-reported**; the residual gap **Reasoned** (absence of a gate in the reviewed material).

### M-04 — Coverage position remains an unbounded read

- **Location:** `apps/peppol/services/coverage_service.py:1566` `coverage_position()` — builds `rows` by iterating **all** `InvoiceNowCoverageDocument` rows for the return (`filter(org, gst_return, ACTIVE).order_by(deadline, document_ref)`) with no pagination parameters.
- **Description:** Correctness of the five-bucket accounting is not disputed; the read shape is. Returns with large document populations return unbounded payloads — latency, memory, and (behind Cloudflare Tunnel) timeout risk.
- **Severity:** **Medium**. (Unchanged.)
- **Recommended fix:** Paginated position endpoint (cursor/page + totals-first shape); bound the default; keep the full-export as an explicit async job.
- **Confidence:** **Verified-at-source**.

### M-05 — Settlement cash evidence needs internal-transfer netting and query batching

- **Location:** `apps/gst/services/return_service.py:5052-5079` (`_journal_cash_magnitude` nested inside the per-allocation loop; `_BankAccount.objects.filter(org_id…)` **inside** the function → per-allocation query; one-sided `base_credit`/`base_debit` arms by allocation type).
- **Description:** Two sub-issues, one root (cash-evidence computation): (a) opposing bank legs of internal transfers are summed one-sidedly rather than netted, overstating reconciled cash on transfer-heavy books; (b) the cash-GL set is re-queried per allocation (N+1) instead of once per return.
- **Severity:** **Medium**. (Unchanged.)
- **Recommended fix:** Hoist the cash-GL set; net opposing legs on internal transfers; add a query-count gate test (RED-first, per the repo's own N+1-closure convention).
- **Confidence:** **Verified-at-source**.

### M-06 — Breach-password and breach-email screening are disabled on the public mirror

- **Location:** `GET /health/` → `"breach_corpus": {"password": {"loaded": false, "corpus_entries": 0}, "email": {"loaded": false, "corpus_entries": 0}}` (Verified live today).
- **Description:** The forced-reset / breach-screening machinery exists in source (P143 forced-reset journey, corpus file knobs), but the public mirror runs with **empty corpora** — the screen cannot fire there. Either the mirror knowingly accepts the posture (then the demo login must say so) or the corpus wiring is broken in the mirrored environment.
- **Severity:** **Medium** (credential-stuffing resistance on a shared demo account). (Unchanged.)
- **Recommended fix:** Load the corpus in the mirror or document the deviation on the login surface; alert on `loaded:false` in production deploy checks.
- **Confidence:** **Verified** (live health body today).

---

## 6. Findings — Low

### L-01 — Status language outruns remaining compliance and assurance boundaries

- **Description:** Release-adjacent language ("F5-ready", "InvoiceNow-ready") persists on marketing/product surfaces while F5/InvoiceNow reliance remains blocked (H-02/H-03) and the mirror remains a dev deployment (H-01). The code-level honesty (disclosure counters, review buckets, `NOT VALID` notes) is good and should be the model for product language.
- **Severity:** **Low** (becomes High the moment any customer relies on it). **Recommended fix:** Gate marketing claims on the §12 exit criteria; label the mirror non-production.
- **Confidence:** **Reasoned** (product-language vs finding-state comparison).

### L-02 — Live demo account accumulates leftover audit organisations and sessions

- **Description:** **Verified live today:** the demo account's organisation list contains **3 active `ZZ-AUDIT*` scratch orgs** from earlier audit rounds (including IDOR/coverage probes dated 2026-12-26) and no visible canonical demo org. Prior rounds noted 29 active sessions. Scratch-org hygiene (create → soft-delete → verify) is not being enforced on the shared account.
- **Severity:** **Low** (hygiene; also evidence for C-01 lineage-accumulation). **Recommended fix:** Purge scratch orgs, revoke stale sessions, rotate the password, publish a shared-account hygiene rule.
- **Confidence:** **Verified** (list output today; UUIDs withheld).

### L-03 — (New) Org-scoped route surface is undiscoverable; documented vs live GST paths diverge — NEW

- **Description:** **Verified live today:** `GET /api/v1/{org}/gst/returns/` → 200 with paginated F5 rows, but `GET /api/v1/{org}/gst/coverage/` and `/invoices/` → DEBUG 404s, and unscoped `/api/v1/auth/mfa/status/`, `/api/v1/mfa/status/` → 404. The API root advertises only four top-level namespaces (`auth`, `docs`, `health`, `organisations`), so org-scoped discovery depends on out-of-band docs. Whether coverage lives under a different path (report 26_2 exercised it via UI journeys) or regressed cannot be told from read-only probes — hence Low, not higher.
- **Severity:** **Low**. **Recommended fix:** Publish a machine-readable OpenAPI surface for org-scoped routes; add a route-coverage contract test; confirm the canonical coverage path in the API guide.
- **Confidence:** **Verified** (status codes observed); root cause (doc drift vs regression) **Unverifiable-here** (no write probes, no docs diff executed).

---

## 7. Informational assurance gaps

### I-01 — Authenticated real-world E2E was bounded to read-only probes here

Successful password login as the published demo identity was executed (proving the auth path, token shape, org scoping, and GST read surface); no invoice, return, filing, payment, MFA enrolment, or destructive action was attempted. Full scenario E2E (86 Playwright specs) is Project-reported, not re-run. **Unverifiable-here:** end-to-end filing/payment correctness on live.

### I-02 — No local clone-executed suites, dependency audit, or PostgreSQL run in this review

Local `git`/source checks ran; the LedgerSG backend/frontend suites, `npm audit`, fresh schema load, and populated upgrade did not (environment floor + deliberate no-mutation boundary). Operator commands in §13 close each gap.

---

## 8. Critical-component deep dives

### 8.1 `database_schema.sql` recent-change regression review (the most critical component)

**Baseline:** v1.2.101, 13,965 lines, 770,054 bytes, header rung ledger intact. Recent file history: `4862665f`, `a475d0c4` (mirror deploys), `c76a6b50` (P295 fixtures + v1.2.101 payment-retention rung), `955f4023` (P294 v1.2.100), `386ad4e3` (P288 v1.2.99), `34e5a90e` (P286 v1.2.98), `59b9d2cb` (P282 v1.2.95→v1.2.96). P298–P309 add **no schema rung** (v1.2.101 holds; census 48/158 both DBs per manifest — Project-reported, consistent with the static rung ledger).

**Static invariants checked at HEAD (73e30cae):**

| # | Invariant | Result |
|---|---|---|
| 1 | No early GRANT before table definitions (the fresh-bootstrap regression class) | **PASS** — first data grants at line ~5179+, post-table; the regressing early `GRANT` is fully reverted, no net change |
| 2 | Rung chain v1.2.94→v1.2.101 present with fresh-boot seeds + dirty-volume doctrine (count-existing-first, NOTICE-and-skip) | **PASS** — rung sections + `VALUES ('1.2.101', 'FRESH-BOOT', …)` present |
| 3 | v1.2.101 recovery-completion idempotency (partial unique index on `new_data->>completes` for `RETENTION_PURGE_RECOVERED`) | **PASS** (ledger text present; index semantics Reasoned from DDL text) |
| 4 | RLS `FORCE` posture + app-role REVOKEs (`audit.event_log` UPDATE/DELETE, `gst.return`/`journal.entry` DELETE, `resolve_enforced_mfa_bindings` scoping) | **PASS** at sampled lines |
| 5 | MFA-table write-policy pairs present | **PASS** (grants + policy ALTERs in rung family) |
| 6 | Census 48/158 reconcilable | **HELD-AS-DOCUMENTED, not independently certified** — raw `CREATE TABLE` (83) / `CREATE POLICY` (89) counts include rung re-statements/history; the documented census is an *effective-object* methodology that must be cited with its definition (see M-03) |

**Regression verdict:** **No newly established static regression** in the recent schema commits. This is explicitly **not** a dynamic certification: fresh load, populated upgrade, interruption/replay, and app-role negative probes were not executed here (I-02). P298–P309's migration/parity hardening (preflights, rung provenance, parity harness ×11 dimensions — Project-reported green) reduces but does not eliminate the M-03 residual.

### 8.2 MFA and session assessment

**Present and sound at source (Verified-at-source):** `verify_login_code()` raises typed `mfa_state_changed` when the confirmed factor disappears (fail-closed, not silent one-factor completion); anti-replay counter updates; TOTP lockout ladder; recovery-code controls + pepper/rotation tests; session/scope-bound step-up (`MfaStepUpRequired`, scope registry); WebAuthn ceremony + probe-charge tests; login lockout (5 consecutive failures) with consecutive-window reset.

**Bounding conditions (why this is not a production MFA assurance claim):** C-02 (forged-JWT-above-MFA), H-01 (shared MFA-less Owner on a dev mirror), M-06 (no breach screening live), and WebAuthn localhost RP defaults. **Production requirement:** privileged filing actions gated by fresh step-up MFA **by default**, on runtime-only keys, with named identities.

### 8.3 GST F5/F7/F8 assessment

**Genuinely remediated (Verified-at-source spot-checks + prior Verified rounds):** 21-box retention serializer with lineage/stamps; AP settings secret hygiene; explicit `ROUND_HALF_UP` + missing/negative-rate rejection; BCRS zero-GST lines + UI toggle; coverage late/timing disclosure + review bucket; F7 supersession lineage + `EXPIRED` state; F5/F8 overlap guard; base-currency discipline.

**Still open:** period-membership basis (H-02), applicability/exclusion model (H-03), settlement netting/N+1 (M-05), unbounded coverage read (M-04), `NONE`-regime data hygiene (H-03 exhibit). The GST engine is **substantially engineered but not yet statutory-reliable** — exactly the distinction §1.2 draws.

### 8.4 InvoiceNow regulatory assessment (current IRAS primary guidance posture)

Against current IRAS primary pages (issuance/posting-based timing, phased entity mandate, explicit exclusions), the implementation's F5-tax-point clock, cohort-less applicability, and exclusion-light taxonomy cannot reliably determine **which transactions, for which entities, in which periods, are overdue** — the precise question a compliance total must answer. The five-bucket coverage vocabulary is necessary but not sufficient: vocabulary without effective-dated applicability and transaction-date separation is presentation, not determination. Tax-owner rulings are the gating input, not further engineering inference.

---

## 9. Deployment review (mirror + Cloudflare Tunnel)

The `docker/` mirror is coherent **as a test mirror**: pinned digests (PG 17-trixie, Redis 7), code-copied-at-build images, initdb chain for both DBs, dev settings by declaration, Cloudflare Tunnel exposure documented in `docker/README.md` + refresh summary. The failure is **categorical, not compositional**: a correctly built *test* mirror is serving on *public* hostnames with a shared credential, dev crypto, DEBUG disclosure, and no build provenance — while the refresh/test scripts (`run_z_sandbox_tests.sh`, 539 lines) and operational transcripts are the same surfaces that previously carried live secrets (C-01). The tunnel makes a dev stack reachable; it does not make it production. Recommendations are H-01 items (1)–(4) in §1.3, plus keeping capture/refresh transcripts secret-free by construction (secret scanning in the runner).

---

## 10. Public observations and real-world E2E (executed today)

All times 2026-12-26 UTC; all responses captured with HTTP status. Mutating scenarios were **not run** (deliberate boundary — the shared account already carries other auditors' leftovers; see L-02).

| # | Scenario | Method | Result |
|---|---|---|---|
| E-01 | API health | `GET /health/` | **200** `healthy`, DB connected, `audit_emit {77,0,0}`, `breach_corpus` both `loaded:false` (M-06 exhibit) |
| E-02 | Web root posture | `GET /` | Turbopack/HMR dev chunks + `next-devtools` + React dev builds (H-01 exhibit 1) |
| E-03 | Login redirect | `GET /login` | **308** |
| E-04 | Django admin reachability | `GET /admin/login/` | **200** admin login (H-01 exhibit 2) |
| E-05 | DEBUG disclosure | `GET /api/v1/nonexistent-probe-xyz/` | Yellow DEBUG 404 with `config.urls` + `__debug__/` (H-01 exhibit 3) |
| E-06 | Demo login | `POST /api/v1/auth/login/` (published demo creds) | **200**; HS256 JWT, `exp−iat=3600` (dev 1h shape — C-02/H-01 corroboration), `tv/sid/jti/user_id/default_org` claims |
| E-07 | Organisation list | `GET /api/v1/organisations/` (bearer) | **200**, 3 active `ZZ-AUDIT*` orgs (L-02 exhibit); GST-registered rows with `gst_registration_regime:"NONE"` (H-03 exhibit) |
| E-08 | Org detail | `GET /api/v1/{org}/` (bearer) | **200** full org incl. `member_count/fiscal_year/account_count` |
| E-09 | GST returns | `GET /api/v1/{org}/gst/returns/` (bearer) | **200** paginated F5 rows (DRAFT, due/overdue/paid fields coherent) |
| E-10 | Coverage path | `GET /api/v1/{org}/gst/coverage/` (bearer) | DEBUG **404** (L-03 exhibit) |
| E-11 | Invoices path | `GET /api/v1/{org}/invoices/` (bearer) | DEBUG **404** (L-03 exhibit) |
| E-12 | MFA status paths | `GET /api/v1/{auth/,}mfa/status/` (bearer) | DEBUG **404**s (L-03 exhibit; canonical MFA paths live elsewhere per app journeys) |

Negative auth/RLS/IDOR, filing, payment, MFA enrolment, and destructive probes were **not executed** (I-01). Prior rounds' 18-scenario authenticated matrices (26_2) are Project-reported and consistent with today's read-only subset — today's subset re-verifies the posture exhibits, not the full journey battery.

---

## 11. Prior seven-plus-two reconciliation (all 9 reports)

Disposition key: **Closed** (fix Verified) · **Narrowed** (real remediation, residual remains) · **Open** (stands as written) · **Superseded** (claim corrected by later evidence).

### 11.1 Root-cause disposition matrix

| Root cause (dedup) | Prior IDs (representative) | Disposition today | Basis |
|---|---|---|---|
| Committed PAT/refresh credential | 23_1 LSG-H01/02; 26_1 C-01; 26_2 C-01 | **Open** (redaction Narrowed the *file* state only) | HEAD spot-check + history + L-02 lineage |
| Dev keys / narrow denylist / localhost WebAuthn | 23_3 H2; 26_1 C-02; 26_2 C-02 | **Open** (+ new live lifetime corroboration) | Settings at HEAD + E-06 arithmetic |
| Public dev mirror (admin/DEBUG/health/CSP/CORS/cookies/provenance) | 23_3 H1; 26_1 H-01; 26_2 H-01 | **Open** (re-verified E-02–E-05) | Live probes today |
| F5-tax-point period basis | 23_3 H3; 26_1 H-02; 26_2 H-02 | **Open** | 4 services + serializer chain at HEAD |
| Applicability/exclusions/`ME` mapping | 23_3 H4; 26_1 H-03; 26_2 H-03 | **Open** (+ `NONE`-regime live exhibit) | Source + E-07 |
| `pg_dumpall`/drop-first restore | 23_3 H5; 26_1 H-04; 26_2 H-04 | **Open** | Runbook verbatim today |
| npm high advisories | 23_3 H6; 23_5 H-03 | **Narrowed** (triage holds per manifest: 0 high; parse5/es-toolkit pins) | Manifest + prior Verified; `npm audit` not re-run here |
| Mid-login factor-disappearance fail-open | 23_1 MFA; 26_2 §3.1 | **Closed** | `mfa_state_changed` at HEAD |
| Quarterly missing periods / coverage honesty | 23_5 GST; P298/P299 | **Narrowed** (P298/P299 remediation Project-reported; E-09 coherent) | Manifest + E-09; full matrix not re-run |
| Journal netting + N+1 | 23_3 M1; 26_2 M-05 | **Open** | Source re-read today |
| Stale census / script pins | 23_3 M2; P298–P309 wave | **Narrowed** (pins landed per manifest) | Manifest Project-reported; census-method gap remains (M-03) |
| Unpaginated coverage | 23_3 M3; 26_2 M-04 | **Open** | Source re-read today |
| Non-statutory threshold banner | 23_3 M4 | **Superseded** (honest label + statutory monitor ADR-P182) | Prior correction stands |
| Populated-upgrade parity gate | 23_3 M5; 26_2 M-03 | **Open** (fresh-vs-live parity green; populated gate absent) | Reviewed material |
| Unprotected `main` + early-grant + corpus deletions | 23_3 M6; 26_1 M-01/M-02 | **Open** (protection Unverifiable-here today; history re-observed) | Log today + prior Verified |
| S-L2 `sid` truthiness | 23_3 M7 | **Closed** (fail-closed single site per prior + no contradicting change) | Prior Verified; not re-read line-by-line here |
| Health/provenance detail | 23_3 M8; 26_2 (H-01 limb) | **Open** | E-01 today |
| WebAuthn localhost in external recipe | 23_3 M9; 26_2 (C-02 limb) | **Open** | Settings at HEAD |
| Breach corpora unloaded live | 26_1/26_2 M-06 | **Open** (re-verified E-01) | Live today |
| CASCADE residual / soft-delete mitigation | 26_2 L-01 | **Open** | Prior Verified; mitigation stands |
| Demo leftovers/sessions | 26_2 L-02 | **Open** (re-verified, now 3 orgs) | E-07 today |
| Vitest a11y warnings | 23_x L-02 | **Narrowed** (warnings-ratchet 0 per P309 manifest) | Manifest Project-reported |
| Deleted-findings governance | 26_1 M-02; 26_2 M-02 | **Open** | Log today |

### 11.2 Per-report conclusion

- **23_1 … 23_7:** No silent closures detected. Every actionable High/Medium root cause above is carried with its current disposition; the reports' correction registers (23_2 §10, 23_5 App. C) are respected — refined/closed items (es-toolkit transitivity, monitor existence, M-07, threshold label) are **not** re-opened.
- **26_1:** Concur with NO-GO + 2/4/6/2/2 shape; all 14 product/process findings map into the matrix above. Its I-01/I-02 (no local clone/suite) are **partially superseded by method** (this round cloned locally) but **sustained as assurance gaps** (suites/DB still not executed).
- **26_2:** Concur with NO-GO/CONDITIONAL-GO framing + 2/4/6/2 shape; its 18-scenario E2E battery is consistent with today's 12-probe read-only subset. Its HEAD (`bbef4e52`) → this HEAD (`73e30cae`) delta is **one audit-report commit only** (`git show --stat`: +172 lines, no source) — i.e. **no application drift** between 26_2 and this report; all 26_2 source claims carry forward unweakened.

---

## 12. Risk-ordered remediation plan (with exit criteria)

| Order | Item | Exit criterion (observable) |
|---|---|---|
| 1 | C-01 revocation + hygiene | Signed revocation statement; fresh `git log -S` shows no live literals; demo lineage purged; secret-scan gate required on `main` |
| 2 | H-01 containment | Public hostnames behind Access or withdrawn; synthetic-only data; named MFA identities |
| 3 | C-02 rotation + wiring | New keys from runtime env; sessions revoked; denylist covers all published literals; WebAuthn RP = public host; token lifetimes tightened; re-seal evidenced |
| 4 | H-01 production posture | Prod builds both tiers; admin/debug off; custom error pages; `Secure` cookies; HSTS/CSP/CORS; minimal health + `build_sha` + schema version |
| 5 | H-04 restore rewrite | Clean-cluster fail-closed runbook; rehearsal log with off-host backup checksums |
| 6 | H-02/H-03 tax model | Tax-owner rulings filed; separate transaction dates; effective-dated cohorts; exclusion taxonomy; boundary regression tests |
| 7 | M-01/M-02 governance | `main` protected + gates green; deleted findings restored or closed with evidence; reports append-only |
| 8 | M-03/M-04/M-05/M-06/L-01..L-03 | Parity CI gate; paginated coverage; netted/batched cash evidence; corpus loaded or deviation disclosed; claim-gated marketing; route contract tests; scratch-org janitor |

---

## 13. Pre-mortem (top realistic failure modes)

1. **Revoked-credential assumption without evidence** → treat every published secret as live until the owner proves otherwise; rotate co-located secrets too.
2. **Dev-mirror promotion by familiarity** ("it works, ship it") → the §12 exit table, not uptime, authorises promotion.
3. **Single-clock GST/InvoiceNow reuse** → boundary transactions (month/period edges, reverse-charge, imports) get dedicated dual-basis tests before any compliance display.
4. **Restore-destroys-backup** → never `dropdb` a database whose verified backup is not already off-host with checksums; rehearse first.
5. **Census-equivalence fallacy** → no "48/158 ⇒ identical" claim without the normalized comparison battery (M-03).
6. **Audit-corpus editing** → append-only reports under review; deletions require linked evidence.

---

## 14. Verification ledger

| Claim | How checked | Result |
|---|---|---|
| HEAD pin `73e30cae` | local `git clone` + `rev-parse` | **Verified** |
| Schema v1.2.101, 13,965 lines / 770,054 bytes | local `grep`/`wc` | **Verified** |
| No early-GRANT regression; rungs v1.2.94–101 present | local `grep` + rung reads | **Verified-at-source** |
| Dev keys / 2-literal denylist / localhost WebAuthn / JWT lifetimes | settings excerpts at HEAD | **Verified-at-source** |
| `mfa_state_changed` fail-closed; lock ladder; step-up scopes | `mfa_service.py`/`auth_service.py` reads | **Verified-at-source** |
| `COALESCE(tax_point…)` basis (4 services + serializer default) | targeted `grep` + reads | **Verified-at-source** |
| Unbounded `coverage_position`; one-sided+N+1 cash magnitude | function reads | **Verified-at-source** |
| Restore `dropdb`/no-stop/`NOT VALID` | runbook full read | **Verified-at-source** |
| Live E-01…E-12 (health/dev-chunks/admin/DEBUG/login/orgs/returns/404s) | `curl` captures today | **Verified** (status + bodies) |
| Live token 1h dev-lifetime arithmetic | JWT decode (no verify) + subtraction | **Verified** |
| 26_2→this delta is report-only | `git show --stat HEAD` | **Verified** |
| Suite greenness (5238/1394/86), parity ×11, warnings 0 | manifest/changelog (P309) | **Project-reported** |
| `main` protection value today | GitHub API | **Unverifiable-here** (rate-limited); prior `false` governs |
| Finding-deletion commits | `git log` (SHAs incl. `73cea861`) | **Verified** (history); content deltas Project-reported |
| IRAS current-guidance posture | prior rounds' primary-source comparison | **Project-reported** (not re-fetched this session) |

Operator commands to close the gaps: `npx drizzle-kit push`-equivalent fresh load is **not** applicable (SQL-first repo) — instead: `psql` fresh-load of `database_schema.sql` on PG17 + rung replay; populated v1.2.89→v1.2.101 upgrade + normalized catalog diff; `pytest -q` (backend, Python ≥3.12); `npm run test:e2e:full` (86 specs); `curl -s https://api.github.com/repos/nordeim/ledgersg/branches/main` (protection); `git log -S '<literal>' --all` (secret sweep — redacted literals only, never printed).

---

## 15. Source references (audited SHA `73e30cae`)

- Schema: `apps/backend/database_schema.sql` (v1.2.101 header §6; rungs §§13618–13964; grants §5179+).
- Settings: `apps/backend/config/settings/{base,development,production,service,testing}.py` (pins in §§3–5).
- MFA: `apps/backend/apps/core/services/{mfa_service,auth_service}.py`, `apps/backend/common/mfa_crypto.py`, `apps/backend/apps/core/services/webauthn_service.py`.
- GST: `apps/backend/apps/gst/services/{calculation_service,return_service,turnover_monitor_service,regime_monitor_service}.py`; `apps/backend/apps/invoicing/{serializers}.py:503-612`, `services/document_service.py:1209-1210`.
- InvoiceNow: `apps/backend/apps/peppol/{models,views}.py`, `services/coverage_service.py:18,949,1231-1272,1566+`.
- Deploy: `docker/{README,docker-compose-z-dev-sandbox,run_z_sandbox_tests.sh,env_settings_explained,z_sandbox_last_refresh_summary,z-sandbox-tests-execution_SKILL}.md|yml|sh`; `docs/{DEPLOYMENT,z_sandbox_db_backup_RESTORE_RUNBOOK}.md`.
- Prior corpus: `docs/Independent_Code_Review_Audit_Report_2026-12-2{3_{1..7},6_{1,2}}.md`; `scripts/status_manifest.json` (P309); `CHANGELOG.md` (3.131.0).

---

## 16. Final decision and handoff

**NO-GO** (per the §1 table), with a **CONDITIONAL GO for synthetic sandbox demonstration only** after the §1.3 items 1–3. This report registers one new low (L-03), adds live corroboration for C-02/H-01/H-03/L-02/M-06, sustains every prior Critical/High, and records genuine remediation without overstating it. **Deferred debt:** populated-upgrade certification, full E2E re-run, dependency re-audit, IRAS primary-source re-fetch, and `main`-protection re-check — all with exact commands in §14. **What remains for the next agent/human:** execute §12 in order, attach evidence per exit criterion, and keep audit artifacts append-only. No scratch files were left in the audited repo; no live record was mutated by this review.
