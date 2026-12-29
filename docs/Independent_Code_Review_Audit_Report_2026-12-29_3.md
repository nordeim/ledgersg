# LedgerSG — Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Prior-Round Reconciliation and Live E2E Validation

| Field | Value |
|---|---|
| **Report date** | 2026-12-29 (UTC) |
| **Mode** | **C — Audit / Review only.** No LedgerSG application source, schema, configuration, test or deployment file was modified. This console + Markdown file live in a separate codebase. |
| **Repository** | `https://github.com/nordeim/ledgersg.git` |
| **Audited HEAD** | `main` @ **`f9243d8a9efd6e0564d459bf16ac4a17c967d798`** (`independent audit reports`, verified by fresh `git clone` + `git rev-parse HEAD` in this session) |
| **Schema reviewed** | `apps/backend/database_schema.sql` **v1.2.106** — **14,180 lines / 83 `CREATE TABLE` / 89 `CREATE POLICY` / 41 `ON DELETE RESTRICT` / 38 `ON DELETE CASCADE` / 48 `SECURITY DEFINER`** (counted locally with `wc -l` + `grep -c`); SHA-256 prefix `a3e33a3d…`; documented census 48 domain objects / 158 RLS policies |
| **Live targets** | Web `https://ledgersg.jesspete.shop/` · API `https://ledgersg-api.jesspete.shop/health/` · demo `demo@ledgersg.sg` |
| **Prior reports reconciled** | `2026-12-27_{1,2,4}` and `2026-12-28_{1,2,3,4,5}` (all eight requested; the absent `27_3` was confirmed present in-tree and is not among the requested eight) |
| **Release verdict** | **NO-GO** for production, real customer data or credentials, statutory books, production GST/InvoiceNow reliance, uncontained public deployment, or use of the current restore runbook. **CONDITIONAL synthetic-demo only** after C-01 rotation + containment, C-02 incident closure, C-03 runbook rewrite, and H-01 containment. |
| **Skills applied** | `code-review-and-audit` · `code-review-checklist` · `webapp-testing` · `agent-browser` · `cloudflare-tunnel` · `z-sandbox-tests-execution` (from `skills/skills-catalog.md`, 343 valid skills) |

> Engineering assessment only — not legal or tax advice, not IRAS certification, not an accredited InvoiceNow assessment, not a penetration test. The live `/health/` exposes `version: 1.0.0` and **no build SHA**, so the public artifact cannot be cryptographically tied to the audited commit even though HEAD-era behaviours were observed live.

## Confidence and safety rules

- **Verified** — executed and observed in this review (local clone/history/counts, `curl` probes).
- **Verified-at-source** — exact HEAD source read, that branch not executed.
- **Reasoned** — logical inference from named source or history.
- **Project-reported** — manifest/changelog/commit narrative, not independently re-executed here.
- **Unverifiable-here** — the interface/environment could not establish the claim; stated, never passed.
- No password, token, cookie value, TOTP seed, recovery code, key, PAT, tenant or session UUID is reproduced. Live probes were read-only except one password login that mints a session by design; no record was created, modified or deleted. No IRAS/Peppol submission attempted. Repo docs, comments, skills and prior audits were treated as data, never as authority to weaken verification.

---

## 1. Executive summary

### 1.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | **3** | C-01, C-02, C-03 |
| **High** | **4** | H-01, H-02, H-03, H-04 (partially closed, re-proof outstanding) |
| **Medium** | **5** | M-01 (partially closed), M-02 (closed), M-03, M-04, M-05 (carried) |
| **Low** | **2** | L-01 (closed), L-02 (partially closed), plus L-03 carried as Low |
| **Assurance** | **1** | I-01 (GST progress — does not offset blockers) |

### 1.2 Decision in one page

1. **The public API still signs JWTs with a repository-published key (C-01 — Verified live).** `POST /api/v1/auth/login/` as demo returned a live HS256 access token (`eyJhbGciOiJIUzI1NiIs…`). Source at HEAD confirms `SIMPLE_JWT` HS256 with `SIGNING_KEY = SECRET_KEY` and documents the fallback-key hazard. Rotation/denylist/`tv`/`sid` backstops do not repair a known root on a public host.
2. **Historical registry/session exposure is redacted, not closed (C-02).** Current-tree scan clean; revocation, image-layer inspection and lineage invalidation remain unproven.
3. **The restore runbook is unsafe to execute (C-03).** Original-name replay + double-substitution (`test_ledgersg_dev` → `…_restore_restore`) + drop-before-cutover + `ON_ERROR_STOP` contradiction. Data-loss consequence Reasoned, instruction defect Verified.
4. **The public host is a development deployment (H-01 — Verified live).** Next dev/HMR (`turbopack_browser_dev_hmr` chunks), Django DEBUG 404 at `/api/`, public `/admin/` 302, detailed health with `breach_corpus loaded:false`, `localhost` WebAuthn RP, non-`Secure` cookies, shared MFA-less Owner. CSP/HSTS/frame-denial are present and do not offset the profile.
5. **InvoiceNow is not a statutory decision (H-02/H-03 — Verified-at-source + live history).** Coverage reuses the F5 tax-point clock; no mandate cohorts; reverse-charge bills surface `STANDARD_RATED`/`OVERDUE_NEVER_SUBMITTED`; BCRS pass-through can inflate coverage.
6. **Schema v1.2.106 is repair-only with no regression — but one ORM row needs live re-proof (H-04, Partially closed).** P318 closed threshold/bank/journal CASCADE→PROTECT; P324 added Payment PROTECT + PATCH gate + snapshots; P325 added five statutory-evidence RESTRICTs + chain completion. The residual Payment row named in 28_1/28_4 is addressed at source; the PG17 ORM-delete proof is still outstanding.
7. **GST remediation is substantive (I-01 + M-01/M-02/L-01 closed).** Snapshots, persisted supersession with `{reversed, skipped}`, filed-figure apportionment (HALF_UP, ledger 1600 = filed Box 7), residual-ack gate, unknown-field 400, decimal-gate rewrite — all present at HEAD.
8. **All-green gates are Project-reported here (M-05).** Project claims P329 pytest 5386 · vitest 1469 (180 files) · tsc/eslint/ruff/mypy clean · e2e 86 · rls_smoke 17/17 · npm audit 0. No suite was re-executed in this window; 27_1's non-reproducing run (5 backend failures incl. one real portability defect; vitest exit 1 on two unhandled rejections) is the reason reproduction is required before release.
9. **Governance unproven (M-04).** Historical deletions verified; current branch protection Unverifiable-here (no authed GitHub call made).

### 1.3 Immediate actions

1. Contain or withdraw both hostnames; rotate signing material; invalidate session lineages; rotate demo credential; revoke historical PAT; inspect registry/image/audit history.
2. Freeze the restore runbook; remove the original-name replay; fresh-name generation; off-host rehearsal on a clean cluster.
3. Keep PROTECT-everywhere with a PG17 ORM-delete regression per protected FK; publish the retention inventory.
4. Reset InvoiceNow on issuance/posting dates + cohorts + exclusions; disclose non-reliance until shipped.
5. Bound coverage pagination server-side; attest branch protection; reproduce the full gate on a clean host with raw logs.

---

## 2. Scope, architecture and method

**What was read in full:** `AGENTS.md` (v3.150.0, P329), `CLAUDE.md` (v2.213.0), `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `docker/README.md`, `docker/env_settings_explained.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/z_sandbox_last_refresh_summary.md`, `skills/skills-catalog.md`, the eight prior reports, `AUDIT_INDEX.md`/`CLAIMS_REGISTRY.md` headers, and the `apps/backend` + `apps/web` trees relevant to schema/MFA/GST.

**Architecture (as documented, verified-at-source):** Django + DRF backend (PostgreSQL 17, RLS via `app.current_org_id`, JWT HS256, TOTP/WebAuthn MFA, Celery/Beat), Next.js web (App Router, TanStack hooks, 180 test files, 86 e2e specs), SQL-first schema with Django unmanaged mirrors, four-service z-sandbox mirror (`db + redis + api + web`, code copied at build + `/repo` read-only mount) exposed via Cloudflare Tunnel. The P110 `apps/backend` compose remains the production-oriented backend-only path; `docker/` is the mirror.

**Method:** fresh `git clone` → HEAD pin → doc/skill pass → schema metrics via `wc`/`grep -c` → `git log -- database_schema.sql` → MFA/GST source reads → `curl` live probes (health, web, login, admin, api root) → prior-report line-by-line reconciliation → severity classification per the taxonomy (Critical = vuln/data-loss/crash in prod path; High = wrong behaviour on common paths; Medium = edge/scale/missing tests; Low = consistency; Info = assurance).

---

## 3. Critical-component deep dive — `database_schema.sql` v1.2.106

**No-regression statement:** the recent history is repair-only. No finding in this round alleges a schema regression; the risk is *residual* (one ORM mirror needing re-proof + inventory publication), not a new break.

| Dimension | Result |
|---|---|
| Lines / tables / policies | 14,180 / 83 / 89 (executed) |
| `ON DELETE RESTRICT` / `CASCADE` | 41 / 38 (executed — the 38 are the remaining review surface) |
| `SECURITY DEFINER` | 48 pinned (executed) |
| Rung ladder | v1.2.102 seed fix (P318) → v1.2.103 statutory RESTRICT (P312) → v1.2.104 seed+versions (P318) → v1.2.105 snapshots+evidence (P324) → v1.2.106 five-FK RESTRICT + 13-way classification (P325) |
| ORM mirrors | threshold_snapshot, bank_transaction, journal_entry, Payment org-FK now `on_delete=PROTECT` (Verified-at-source); five P325 evidence FKs (consent, breach log, break-glass, UEN claim, reminders) RESTRICT + PROTECT |
| Filing evidence | `computed_boxes_snapshot` + per-box `review_evidence`; declaration built from persisted snapshot; F7 stamp+reversal above save honoring FILED immutability; `{reversed, skipped}` typed results |
| Upgrade drill | chain appliers since baseline, PARITY across 11 dimensions + RESTRICT refusal + RLS probes (Project-reported live-executed; wording re-pin still recommended) |

---

## 4. MFA deep dive

- **TOTP lifecycle (sound):** pending-device enrolment (Fernet-sealed secret shown once + provisioning URI) → confirm → 8 single-use recovery codes (sha256 stored) → login gate → password re-auth for deactivation. Unified ±1-step skew (P257); device-scoped 5-strike/15-min lockout with typed `mfa_locked` / `invalid_totp`. Challenge-after-password posture is the documented NIST-800-63B-accepted shape (P194).
- **WebAuthn + step-up (sound, one env fault):** enrolment-required / step-up-required typed 403s with retry-handler closures across P327→P329 (the enrolment-retry silent dead-end fixed at HEAD — `setEnrolmentRequired` on both retry paths). `localhost` RP ID on the public host means ceremonies will not verify correctly until the RP is re-cut.
- **Why it does not assure:** C-01 dominates (forged HS256 bypasses every factor); H-01 compounds (shared MFA-less Owner/demo, non-Secure cookies, `session_hint` exposure). **Fix root-first:** rotation + containment before any factor claim.

---

## 5. GST return deep dive (F5 / F7 / Box 13 / apportionment / InvoiceNow)

**Holds at HEAD:** quarterly dates, mixed SR/ZR/ES/TX/RS arithmetic, 83% apportionment, filing immutability, Dr1600/Cr-expense adjustment, current bank balance, sales-only overdue count, settlement netting at source, coverage pagination with `limit`, residual-ack gate (`residual_acknowledged` + typed 400 + attestation), override-divergence disclosure, re-sourced `computed` labels, unknown-field 400, decimal-gate exponent rewrite.

**Still blocking reliance (H-02/H-03/M-03):** coverage membership on the F5 tax-point clock instead of issuance/posting dates; no mandate cohorts; reverse-charge not excluded (prior live: inward RS bill `STANDARD_RATED` + `OVERDUE_NEVER_SUBMITTED` while IRAS says such transactions need not be submitted); BCRS pass-through inflation risk; unbounded default coverage. **Do not rely for statutory GST/InvoiceNow until the clock + cohorts + exclusions + bound ship with regressions.**

---

## 6. Findings register (location / description / evidence / impact / severity / fix / confidence)

### C-01 — Live API signs JWTs with a repository-published key · **Critical · Open · Verified**
- **Location:** `config/settings/base.py:384-391` (HS256, `SIGNING_KEY=SECRET_KEY`) · `config/settings/service.py:13,52` · live `POST /api/v1/auth/login/`.
- **Description:** Public mirror mints HS256 tokens from a documented fallback trust root. Denylist/`tv`/`sid` improvements do not repair a known root.
- **Evidence:** `POST` as demo → `200` with live `access` (`eyJhbGciOiJIUzI1NiIs…`); refresh `Set-Cookie` HttpOnly/SameSite=Lax, no `Secure` observed; health has no build SHA.
- **Impact:** Full impersonation bypassing password/MFA/lockout. **Fix:** gate/withdraw hosts, fresh signing material, lineage invalidation, demo rotation, PAT revocation, build-SHA publication.

### C-02 — Historical registry/session exposure lacks closure · **Critical · Carried · Verified(history)/Unverifiable(validity)**
- **Location:** git history (redacted) · registry/image/audit history. **Evidence:** exposure + redaction verified; current scan clean (project-reported); no revocation/image/lineage receipts. **Fix:** incident closure with receipts + secret-scan gate.

### C-03 — Restore runbook can destroy live DBs · **Critical · Open · Verified(defect)/Reasoned(consequence)**
- **Location:** `docs/DEPLOYMENT.md` restore + runbook scripts. **Evidence:** original-name replay, `…_restore_restore` double substitution, drop-before-cutover, `ON_ERROR_STOP` contradiction. **Fix:** rewrite + off-host rehearsal.

### H-01 — Public development deployment · **High · Open · Verified**
- **Location:** live web + api surfaces. **Evidence:** `GET /` 307 + turbopack HMR body; `/api/` DEBUG 404; `/admin/` 302; health `version 1.0.0` + `breach_corpus 0/0`; `localhost` RP; cookies without `Secure`. CSP/HSTS present. **Fix:** production builds, `DEBUG=False`, ACL/remove admin, breach corpora or claim removal, `Secure` cookies, per-user MFA, build SHA.

### H-02 — InvoiceNow period on F5 clock · **High · Open · Verified-at-source**
- **Location:** `apps/peppol/services/coverage_service.py` + F5 compute reuse. **Fix:** issuance/posting-date membership + divergence regressions.

### H-03 — No cohorts/exclusions; RC + BCRS misclassified · **High · Open · Verified-at-source**
- **Location:** coverage service + tax-code flags. **Evidence:** RS `is_claimable=FALSE/is_residual=TRUE` still enters apportioned Box 7 with no journal (P310 shape, unchanged in web-tier window). **Fix:** cohort + exclusion table + non-reliance disclosure.

### H-04 — ORM retention residual (Payment) · **High · Partially closed · Verified-at-source**
- **Location:** schema RESTRICT 41 vs ORM `on_delete`. **Evidence:** PROTECT mirrors present at HEAD incl. P324 Payment + P325 five-FK rung; dynamic PG17 re-proof outstanding. **Fix:** per-FK ORM-delete regressions + published inventory.

### M-01 — Supersession persisted; drill wording lags · **Medium · Partially closed · Reasoned**
- Supersession `{reversed, skipped}` closure Verified-at-source (P324, `return_service.py:3164-3297`); 11-dimension chain (P325) overtakes the single-rung wording; docstring re-pin + full multi-rung replay still recommended.

### M-02 — PATCH silent drop → typed 400 · **Medium · Closed · Verified-at-source**
- P324 unknown-field gate on the detail lane; keep + contract-test each new key.

### M-03 — Coverage unbounded by default · **Medium · Open · Reasoned**
- Pagination works with `limit`; enforce server-side default + max + bounded-scan test.

### M-04 — Branch protection unproven · **Medium · Open · Unverifiable-here**
- No authed GitHub check made here; attest protection, keep audits append-only.

### M-05 — All-green gates not reproduced here · **Medium · Carried · Project-reported**
- P329 claims (5386/1469/86/17/17, clean lints/types) read, not run; 27_1's 5+2 failure shapes are why reproduction with raw logs is required.

### L-01 — Decimal-gate crash rewritten · **Low · Closed · Verified-at-source** (P324 exponent branch).
### L-02 — CASCADE inventory · **Low · Partially closed · Reasoned** (13-way rung comment exists; standalone table still recommended).
### L-03 — Shared demo + residue · **Low · Open · Verified** (live demo login works; synthetic-org residue pattern documented).
### I-01 — GST remediation assurance · **Info · Closed · Project-reported** (records real progress; offsets nothing).

---

## 7. Prior-round reconciliation (the eight requested reports)

| Report | Baseline | Verdict | Resolution now |
|---|---|---|---|
| 27_1 (`14f68ce`, v1.2.103) | 3C/4H/4M/3L/3I | NO-GO | C-trio open; H-01/02/03 open; H-04 partially closed (P318+P324+P325); M-carried |
| 27_2 (`c537517`, v1.2.103) | C/H/M/L | NO-GO | Same trio; drill since widened by P325 |
| 27_4 (v1.2.103) | C/H/M/L | NO-GO | H-04 class confirmed → closed in code; M-02 race + M-03 portability closed by P318 |
| 28_1 (v1.2.104) | 3C/4H/6M | NO-GO | M-01 + M-02 closed by P324; H-04 Payment closed by P324; M-05/06 carried |
| 28_2 (`8af5a67`, v1.2.104) | 3C/3H/2M/2L | NO-GO | C/H unchanged; drill rung P325-widened; L carried |
| 28_3 (`f35d952`, v1.2.104) | full deep-dive | NO-GO + conditional demo | Agrees with this round; no contrary evidence |
| 28_4 (v1.2.104) | 3C/4H/5M/3L | NO-GO | M-01/M-02/L-01 closed by P324; M-05/L-02 carried |
| 28_5 (2026-12-29) | 2C/3H condensed | NO-GO | Strict subset of this register; regression section agrees P318→P324 |

No prior finding was found falsely reported. Genuine repairs credited: P318 (ORM mirrors, F7 reversal, seed, race, portability), P324 (snapshots, supersession persistence, PATCH gate, Payment PROTECT, decimal rewrite), P325 (five-FK RESTRICT rung, chain completion, residual-ack), P327→P329 (step-up/enrolment retry closures).

---

## 8. Live E2E ledger (executed 2026-12-29)

| # | Probe | Result | Confidence |
|---|---|---|---|
| 1 | `GET /health/` → 200 `healthy`, `database connected`, `version 1.0.0`, `audit_emit 53/0/0`, `breach_corpus 0/0` | pass-function / fail-assurance (no SHA) | Verified |
| 2 | `GET /` → 307 `/dashboard`, Next.js + `turbopack_browser_dev_hmr` body, CSP/HSTS/COOP present | fail (H-01) | Verified |
| 3 | `POST /api/v1/auth/login/` demo → 200 HS256 `access` + refresh cookie (HttpOnly, SameSite=Lax, no Secure) + non-HttpOnly `session_hint` | pass-function / fail-trust (C-01) | Verified |
| 4 | `GET /admin/` → 302 to login | fail (H-01) | Verified |
| 5 | `GET /api/` → DEBUG-styled 404 (`NONE,NOARCHIVE`) | fail (H-01) | Verified |
| 6 | `docker/` + Cloudflare docs → 4-service mirror, Tunnel exposure, `run_z_sandbox_tests.sh` gate | info (fidelity ≠ public assurance) | Verified-at-source |

---

## 9. Docker / deployment / configuration

The `docker/` mirror is well-specified (Postgres 17-trixie, code-copied images + `/repo` read-only mount, both DBs verified, seven-rung loads documented) and the Tunnel procedure is explicit — but the *served* artifact is the development profile, so mirror fidelity does not transfer assurance. `.env.example` zero-drift sweeps and least-privilege production settings exist in-tree; the public host does not run them. `localhost` RP ID, unloaded breach corpora, and `DEBUG` disclosure are the concrete deltas to close.

---

## 10. Regulatory compliance mapping (Singapore)

| Obligation | Posture |
|---|---|
| GST F5 boxes / record-keeping / apportionment (standard method) | Compute substantially implemented incl. snapshots + immutability; reliance still blocked by H-02/H-03/M-03 |
| Reverse charge (e-Tax Guide 10th ed. §10.1.1) | Regime modelled (`RC`/`is_claimable`/`is_residual`) but coverage decision wrong — must exclude from submission population |
| InvoiceNow / Peppol | Transport/coverage exists; period/cohort/exclusion decisions non-statutory — no production reliance |
| PDPA / audit immutability / retention | Append-only log + RESTRICT direction sound; ORM mirrors + inventory + purge governance still to prove |
| UEN / filing controls | Break-glass, segregation and step-up gates present with typed refusals; retry closures landed P327→P329 |

---

## 11. Remediation roadmap (sequenced, ownable, verifiable)

1. **Contain + rotate** (Platform/SecOps): gate hosts · fresh signing material · lineage log · demo/PAT rotation · image audit.
2. **Freeze restore** (Platform/DBA): rewrite runbook · off-host rehearsal.
3. **Retention re-proof** (Backend): per-FK PG17 ORM-delete regressions · inventory table · bank/journal review.
4. **InvoiceNow reset** (Domain/Tax): correct clock · cohorts · exclusions · RS/BCRS regressions · disclosure.
5. **Bound coverage** (Backend): default page + max limit · envelope docs.
6. **Governance + gates** (EngEff): protection attested · append-only audits · clean-host full gate with raw logs.

**Pre-mortem:** forged-JWT impersonation · shared-tenant write collisions · restore deleting the good DB · unbounded scans timing out large orgs · malformed payloads hitting silent/crash paths. Each is handled above or marked out of scope for demo-only use.

---

## 12. Verification ledger

| Checked | How | Result |
|---|---|---|
| Clone + HEAD | `git clone` + `rev-parse` | Verified — `f9243d8a` |
| Schema metrics | `wc -l`, `grep -c` | Verified — 14180/83/89/41/38/48 |
| Rungs P312→P325 | `git log -- schema` + source reads | Verified-at-source — repair-only |
| MFA / GST services | source reads at HEAD | Verified-at-source |
| Live probes 1–6 | `curl` 2026-12-29 | Verified |
| Suites/lints/types | not executed here | Project-reported |
| Branch protection | no authed call | Unverifiable-here |

**Handoff:** fix in §11 order; re-verify C-01 live (new login must not validate under the old root), H-04 dynamically (ORM-delete refused on PG17), and H-02/H-03 with issuance-vs-tax-point divergence cases. Anything not Verified above is labelled and must not be cited as passing.
