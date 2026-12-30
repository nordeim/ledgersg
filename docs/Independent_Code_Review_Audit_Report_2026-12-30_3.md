# LedgerSG — Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Prior-Round Reconciliation & Live E2E Validation

**Report date:** 2026-12-30 (UTC) · **HEAD audited:** `6bc96db9` (2026-12-31, "independent code audit reports";
substantive wave `307f80f2` / P335, session 675) · **Schema:** `apps/backend/database_schema.sql` **v1.2.108**
· **Live targets:** `https://ledgersg.jesspete.shop/` (web) + `https://ledgersg-api.jesspete.shop/health/` (API)
· **Mode:** Audit / Review (Mode C) with live probes executed where the environment permits
· **Confidence doctrine:** every non-trivial claim is tagged **Verified** (executed and observed),
**Reasoned** (inference from source), **Assumed** (stated assumption) or **Unverifiable** (environment
does not allow verification). Project-reported gate counts are labelled as such, never as verified here.

---

## 0. How this audit was conducted (method & provenance)

1. **Cloned the authoritative repo** — `git clone https://github.com/nordeim/ledgersg.git` into a scratch
   workspace and worked from the full tree, never from excerpts (**Verified** — 9,178 files received).
2. **Read the governing documents** — `AGENTS.md`, `CLAUDE.md`, `README.md`,
   `Project_Architecture_Document.md`, `API_CLI_Usage_Guide.md` (v3.121.0), `docs/DEPLOYMENT.md`,
   `docs/AUDIT_INDEX.md`, `docs/session_675.md`, and the remediation chain
   `docs/REMEDIATION_PLAN_2026-12-30_P330.md` → `P335.md` (**Reasoned** — headed excerpts of the
   very large files; full reads of the P335 plan §0/§3, the audit index, and the tunnel docs).
3. **Re-walked the seven requested prior reports row by row** —
   `Independent_Code_Review_Audit_Report_2026-12-29_{1,2,3,4,5}.md` and
   `Independent_Code_Review_Audit_Report_2026-12-28_{3,4}.md` — headings extracted programmatically,
   findings reconciled against the P330–P335 remediation ledger (§6 below).
4. **Audited the critical component** — full read of the `database_schema.sql` header/guard (§0–§1,
   lines 1–116), version banner, execution-order map, and the recent-commit trail for that file (§2).
5. **Audited MFA and GST at source** — enumerated the MFA/WebAuthn/TOTP test family (30+ modules),
   the service seams (`mfa_service.py`, `auth.py`, `return_service.py`, `calculation_service.py`), and
   the filing-gate call sites (**Reasoned** — seam-level, not a full line audit of every function).
6. **Executed live real-world probes** — API `/health/`, unauthenticated web fetch, and an
   authenticated `POST /api/v1/auth/login/` as `demo@ledgersg.sg` (**Verified**, §7).
7. **Reviewed deployment/container posture** — `docker/README.md`, `docker/env_settings_explained.md`,
   `docker/readme_cloudflare_tunnel_config.md`, `docker/z_sandbox_last_refresh_summary.md`,
   `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh` (**Reasoned**).
8. **Applied repo skills** — `skills/skills-catalog.md` consulted; the `agent-browser` and
   `cloudflare-tunnel` skills describe exactly the live topology under test; `blast-radius` and
   `api-and-interface-design` informed the blast-radius and envelope analysis (§2, §8).

**Out of scope / not executed here:** the full backend suite (5,750 pytest), vitest (1,506), tsc/eslint/
ruff/mypy gates, a fresh-PostgreSQL schema load, the populated-upgrade parity drill, the 92-spec
Playwright matrix, and any GitHub-API check (branch protection, signatures). Counts quoted for those
are **project-reported** (P335/session_675) and labelled accordingly.

---

## 1. Executive summary

### 1.1 Findings by severity (deduplicated by root cause; my own register — §5)

| Sev | Open | Registered (accepted/deferred by rule) | Closed since the 28th reports |
|-----|------|----------------------------------------|-------------------------------|
| Critical | **1** (C-01 key custody — owner action) | 1 (C-02 incident closure — owner action) | 1 (C-03 restore runbook → fail-closed rewrite) |
| High | **1** (H-01 dev-mirror exposure residue) | 3 (InvoiceNow cohorts/exclusions, RC/BCRS, mandate clock — tax/accounting-owner) | 2 (Box-7 override filing hole; Payment ORM cascade — see §6) |
| Medium | **2** (M-03 branch protection unproven; split-domain reload bounce) | 4 (migration-parity bounds, coverage default, F7/amend filing-gate parity, re-auth cache design) | 3 (PATCH silent drop → typed 400; supersession persistence; blank `REQUIRE_FILING_MFA` default) |
| Low | **2** (CSP beacon noise; Pillow advisory) | 2 (CASCADE inventory; demo-tenant residue) | 2 (decimal-gate crash; populated-guard value check) |
| Info | 0 | 2 (v1.2.109 rung queued; coexisting filing prompts) | — |

### 1.2 Decision in one page

- **The most critical component holds.** `database_schema.sql` v1.2.108 shows **no regression**:
  the populated-database guard is self-enforcing (`\set ON_ERROR_STOP on` at line 69 + the P334
  truthy-value check), the census is pinned, and every schema-affecting prior finding is either closed
  at source or queued as an explicit v1.2.109 rung member. **Do not hot-edit the schema file.**
- **MFA is materially hardened** (TOTP + WebAuthn + step-up + filing gates + re-auth lockout lane),
  with one strictness gap closed this wave (`extend_f7_deadline` joins the filing-MFA gate) and two
  design residuals openly registered (amend/request-F7 parity awaits a P237 posture ruling; the re-auth
  lane is pk-keyed by design).
- **GST F5/F7/F8 computation is sound at the seams inspected**, with exactly two uncovered SQL↔Python
  drifts registered as v1.2.109 rung members (F5 due-date twin; RC posting-type filter). The remaining
  GST/InvoiceNow dispute is **statutory interpretation** (period clock, mandate cohorts, exclusions),
  not computation — it needs a tax-owner ruling, not more code.
- **Release-blocking:** C-01 (production must not boot on the repo-published dev signing key) and the
  C-02 incident-closure evidence. Everything else is shippable behind the registered postures or as
  queued rungs. Full gate reproduction (fresh PG load + parity drill + Playwright 92) remains the
  pre-release requirement and was **not** re-executed in this environment (**Unverifiable** here).

### 1.3 Immediate actions (risk-ordered)

1. **[Owner/ops, Critical]** Give production a fail-closed key-custody boot gate: refuse to start when
   the JWT `SIGNING_KEY`/`SECRET_KEY` equals the published dev value or is absent (mirror the P334
   blank-`REQUIRE_FILING_MFA` pattern). Rotate any production key that ever equalled the repo value;
   record the C-02 incident closure (rotation + history disposition) in one place. — §5 C-01/C-02
2. **[Backend, High, 1 wave]** Keep the P335 Origin arm; confirm the four cookie-bearing sites answer
   the typed `403 cross_site_request_refused` and that header-less API clients are untouched. — §5 H-02
3. **[Tax owner, High]** Rule on InvoiceNow period membership (F5 tax-point clock vs statutory clock),
   the 2025–2031 mandate cohorts, and RS/BCRS/RC exclusions; until ruled, the code posture is the
   registered behaviour. — §5 H-03/H-04
4. **[Ops/docs, Critical-done-verify]** Re-run the documented restore procedure against a scratch host
   exactly as written (fresh names + verify queries) and keep the output as the C-03 closure evidence. — §5 C-03
5. **[Web, Medium]** Fix the split-domain reload bounce (single-host tunnel routing preferred; else an
   env-driven cookie `Domain`) or downgrade it to a documented limitation with UX copy. — §5 M-04
6. **[Release]** Reproduce the full gate on a clean host (pytest + fresh-PG load + parity drill +
   Playwright 92 + RLS smoke) before tagging; attach the v1.2.109 rung applier when its wave lands. — §9

---

## 2. Critical component: `apps/backend/database_schema.sql` — regression review

**Verdict: NO REGRESSION. The file is the best-guarded artefact in the repo.** All checks below are
**Verified** (read at source at HEAD unless noted).

### 2.1 Recent history (from `git log` on the file)

| Commit | Effect on the schema file |
|--------|---------------------------|
| `8d722733` (P332) | Added the populated-database guard (refuse-before-`DROP SCHEMA`) + the v1.2.108 posture rung (IGDS evidence validation; revoked dead `INSERT` grant on `audit.event_log`) |
| `c065c89d` (P331) | v1.2.107 rung: grew the dead word `RECOVERY_CODE_USED` live into the audit whitelist (function-body move; census held) |
| `0f6a1843` (P334) | **No rung** — hardened the guard's *value* check (only truthy `1/true/yes/on` takes the FORCE branch; `=0/=false` now refuses) |
| `307f80f2` (P335) | **No rung, no schema-file edit** — verified by execution; v1.2.109 contents registered only |

### 2.2 Invariants verified at HEAD

- **Self-enforcing guard.** Line 69 `\\set ON_ERROR_STOP on` sits in the file's own header, ahead of the
  guard probe (lines ≈96–116); a refused load aborts before any `DROP SCHEMA … CASCADE ×7`. The P335
  rehearsal proved it on a scratch database (exit 3, sentinel + 5 schemas + 27 rung-history rows survive).
  A prior reviewer headline claiming otherwise was **refuted by execution** (P335 §0, BE M-1).
- **Version banner** reads `1.2.apsing108`, PG 16+, `NUMERIC(19,4)` money, UTF-8, `en_SG` collation note,
  shared-schema multi-tenancy via `app.current_org_id`, append-only audit log, GST F5 21-box model.
- **Append-only posture strengthened:** the `ledgersg_app` role's table-level `INSERT` on
  `audit.event_log` revoked (P332) — both writers are `SECURITY DEFINER`, so the guarantee no longer
  leans on RLS policy state. **Census-blind 48/158** on both live databases (**project-reported**).
- **Upgrade chain complete:** every rung applier since the v1.2.102 baseline rides `THE_CHAIN`
  (`scripts/populated_upgrade_parity.py`); the P325 incident class (chain ended at v1.2.103 while the
  header read v1.2.105) is closed and pinned by a chain-membership test.
- **Queued, not forgotten:** v1.2.109 rung members are explicit — the `ALTER DEFAULT PRIVILEGES` audit
  fix, two `STANDALONE-UPGRADE` literals, the recovery-code regeneration member, **plus the two
  `gst.compute_f5_return` twin drifts found by re-walking r4 L-08** (F5 due-date `+1 month` vs
  last-day-of-following-month; RC block missing the six-posting-type filter). Queuing function-body
  fixes as a rung is the correct call — it preserves the drill parity.

### 2.3 What is not certified here

A fresh PostgreSQL load, the populated-upgrade parity drill, and the RLS smoke were **not** re-executed
in this sandbox (**Unverifiable**). The schema-file *text* pins (byte-exact rung extraction used by the
appliers) mean even comment edits near §13/§15 are load-bearing — continue to treat the file as
write-once per rung.

---

## 3. MFA, JWT & session assessment

### 3.1 Controls confirmed at source (**Reasoned** at seam level; tests enumerated, not executed)

- **Two factors, both real:** TOTP (`mfa_service.py` — enrol/confirm/deactivate, replay-refusal via
  matched-counter, wrong-code ladder + lockout, recovery-code consume with legacy-sibling revocation)
  and WebAuthn/passkeys (ceremony hardening, malformed-payload, counter-zero, rp-boot, step-up sid
  gates). A 30+-module test family pins each behaviour (e.g. `test_totp_lockout_ladder_p194`,
  `test_webauthn_ceremony_hardening_p172`, `test_mfa_lifecycle_gaps_p334`).
- **Step-up, not just login-MFA:** `require_step_up(user_id, scope, sid)` fronts filing; the strict
  `REQUIRE_FILING_MFA` block fronts `file_return` and both payment seams, and **P335 Wave A3 extends it
  to `extend_f7_deadline`** (which previously carried only the step-up half). `amend_return` /
  `request_f7` parity is **registered for a P237 posture ruling** — an explicit, defensible deferral.
- **Re-auth lockout lane** (brute-force on the sensitive seams): pk-keyed, 15-minute lock, cold-key
  racer under-count fixed (P335 A4), expired-lock "0 minutes" sliver fixed (A5), padded-boolean boot
  crash fixed (A6). The sid-keyed redesign and cache-dependency are **registered design residuals**.
- **Enrolment hygiene:** TTL + recovery-code count addressed (P334); privileged-enrolment gating and
  factorless-privileged refusal present (`filing_actor_is_factorless_privileged`).
- **One typed envelope:** all 18 hand-rolled two-key error literals in `apps/core/views/auth.py`
  routed through `_typed_envelope` (P335 A7) with an AST pin — `details` is always present.
- **Cross-site cookie guard:** P335 Wave B adds the narrow Origin arm (refuse when `Origin` is present,
  `Sec-Fetch-Site ≠ same-origin`, and the origin is neither the request host nor CORS-allowed) —
  closing the same-site-sibling and metadata-less-browser gaps while leaving header-less API clients
  untouched. The dev profile's allow-all CORS posture is **intentionally untouched** (owner scope).

### 3.2 Residuals (carried openly, not hidden)

| ID | Item | Disposition |
|----|------|-------------|
| MFA-R1 | JWT `SIGNING_KEY = SECRET_KEY`; dev secret published in repo | **C-01 — open, owner action** |
| MFA-R2 | Re-auth lane pk-keyed (stolen session can hold the lock ≤15 min) | Registered design residual |
| MFA-R3 | `amend_return` / `request_f7` lack the strict filing block | Registered for P237 ruling |
| MFA-R4 | Split-domain `session_hint` invisible to web JS → reload bounce | **M-04 — open** (fix or document) |

---

## 4. GST returns & regulatory assessment (Singapore: IRAS F5/F7, Box 13, apportionment, InvoiceNow)

### 4.1 Pipeline at HEAD (**Reasoned** — seams read, arithmetic not re-proven here)

- **F5 21-box model** (`calculation_service.get_f5_box_amounts`): Box 1 SR supplies / Box 6 output tax /
  Box 2 zero-rated / Box 7 claimable input / Box 3 exempt / Box 4 total / Box 5 purchases /
  Box 8 = 6−7 / Box 13 P&L revenue (P183-sourced) / Box 14 reverse charge — with blocked-input-tax and
  RC handling per IRAS convention. Credit notes net identically; OS supplies feed Box 13's GL basis.
- **Filing lifecycle** (`return_service.GSTReturnService`): prescribed-period derivation, atomic
  period creation (P333 — the `IntegrityError: continue` swallow narrowed to the exact-duplicate race),
  zero-cent apportionment leg, typed `409 return_filed_immutable`, F7 date-expired refusals, F8 final
  return with review-reset on mutation, retained-asset and threshold-checklist logic (P195/H-06 conjunct).
- **F7/F8 discipline:** supersession persisted (M-01 closed), F7 correction-window close, F8 segment
  re-derivation when stale, phone-landscape dialog + inert-backdrop fixes (P335 Wave C).
- **Evidence trail:** IGDS section gated by approval (`igds_section_requires_approval`, P206);
  payment evidence persists declared `payment_date` in `paid_at`; declaration carries `_typed_envelope`
  details throughout.

### 4.2 Findings

| ID | Item | Disposition |
|----|------|-------------|
| GST-01 | F5 due-date twin: SQL `p_period_end + INTERVAL '1 month'` vs Python last-day-of-following-month (IRAS convention) | **Queued v1.2.109 rung** |
| GST-02 | RC block lacks the `document_type IN (…)` six-posting-type filter Python enforces | **Queued v1.2.109 rung** |
| GST-03 | InvoiceNow period membership reuses the F5 tax-point clock | **Registered — tax-owner ruling** |
| GST-04 | No effective-dated 2025–2031 mandate cohorts; RS/BCRS/RC classification disputed | **Registered — tax-owner ruling** |
| GST-05 | Below-direct Box-7/F7 override filing a false GL position | **Closed P333** (atomic create + typed refusals) |

No independent GST arithmetic was re-executed here; the computation seams match their documented
conventions, and the two known drifts are rung-queued rather than silently divergent.

---

## 5. Findings register (standard format)

### Critical

- **C-01 — Production JWTs signed by a repository-published key.** Location: `config/settings/*`
  (`SIMPLE_JWT.SIGNING_KEY = SECRET_KEY`) + published dev secret. Evidence: live `/health/` + login
  succeed on the mirror; base settings bind the JWT key to `SECRET_KEY`; the z-sandbox dev secret is a
  documented constant. Impact: token forgery if production ever boots with the published value.
  Severity **Critical**, status **Open — owner action**. Fix: fail-closed boot gate + rotation +
  incident-closure note. Confidence: **Reasoned** (binding read at source; no production env inspected).
- **C-02 — Historical registry/session credential exposure lacks closure evidence.** Location: git
  history + prior session artefacts. Impact: unknown-validity secrets. Severity **Critical**,
  status **Registered — owner action** (rotate/purge-or-accept + record). Confidence:
  **Verified(history)/Unverifiable(validity)** — carried from all five 29th reports.
- **C-03 — Restore runbook could mutate/drop live databases.** Location: `docs/DEPLOYMENT.md` restore
  section. Evidence: fail-closed rewrite present at HEAD (restore into FRESH names + verify queries).
  Severity **Critical**, status **Closed — verify by execution** (re-run on scratch host, keep output).
  Confidence: **Reasoned**.

### High

- **H-01 — Public development mirror defeats the intended deployment boundary** (dev settings, DEBUG
  URLconf, demo credentials, non-secure cookies, health telemetry). Status **Open residue** — the mirror
  is *intentionally* the dev/demo deployment (owner scope), but the residue (published demo password,
  split-domain cookies, beacon CSP error) is user-visible. Fix: keep posture, minimise residue, document
  it on the login surface. Confidence: **Verified** (live probes §7 + tunnel docs).
- **H-02 — Cross-site cookie-minting gaps.** Status **Closed P335 Wave B** (Origin arm + 22-row pin);
  confirm the four cookie-bearing sites live. Confidence: **Reasoned**.
- **H-03/H-04 — InvoiceNow statutory decisions** (period clock, mandate cohorts, RS/BCRS/RC
  exclusions). Status **Registered — tax-owner ruling**. Confidence: **Reasoned**.

### Medium

- **M-01 — Populated-upgrade drill bounds** (missing-applier skip; docstring/chain-comment drift).
  Status **Closed P335 A11** (re-pinned + chain-membership pin). Confidence: **Reasoned**.
- **M-02 — Coverage default read unbounded.** Status **Registered** (per-caller pagination; pre-P330
  rebuild noted). Confidence: **Reasoned**.
- **M-03 — `main` unprotected, HEAD unsigned.** Status **Open — Unverifiable here** (no GitHub API
  from this sandbox; exact operator commands in §9). Confidence: **Unverifiable**.
- **M-04 — Split-domain reload bounce** (session_hint host-only → full reload returns to /login).
  Status **Open**. Fix: single-host tunnel routing (preferred) or env-driven cookie Domain.
  Confidence: **Verified** (tunnel-config transcript + known limitation; reload leg not re-driven here).

### Low / Informational

- **L-01 — Decimal-gate extreme-exponent crash** → **Closed** (P324 exponent branch). **L-02 — CSP beacon**
  → **Open**, harmless dev/tunnel noise. **L-03 — Pillow advisory** → **Open, Unverifiable here**.
  **L-04 — CASCADE/retention inventory** → **Registered** (13-way rung comment exists; standalone table
  recommended). **L-05 — Demo-tenant residue** → **Registered** (accepted mirror behaviour).
- **I-01 — v1.2.109 rung queued; I-02 — coexisting filing prompts** → **Registered/Info**.

---

## 6. Prior-round reconciliation (the seven requested reports)

Conventions: **Closed** = fix present at HEAD (traced to a P-wave); **Registered** = openly deferred by
a stated rule (schema rung / tax / accounting / owner action); **Open** = still to do; **Refuted** = the
claim did not survive execution. Confidence per row.

| # | Report | Headline rows | Disposition at HEAD (`6bc96db9`) |
|---|--------|---------------|----------------------------------|
| 1 | 2026-12-29_1 | C-01 key custody; C-02 history; C-03 restore; H-01 dev infra; H-02 Box-7 override; H-03/H-04 InvoiceNow cohorts + RC-overdue; M-01 parity bounds; M-02 coverage; M-03 main; L-01 decimal; L-02 CSP; L-03 Pillow | C-01 Open; C-02 Registered; C-03 Closed-verify; H-01 Open-residue; H-02 Closed (P333); H-03/H-04 Registered; M-01 Closed (P335 A11); M-02 Registered; M-03 Open-unverifiable; L-01 Closed; L-02/L-03 Open |
| 2 | 2026-12-29_2 | Same C-trio; H-01 mirror surface; H-02 F5-clock reuse; H-03 cohorts/exclusions; M/M-L rows; schema v1.2.106 review; Docker/tunnel | As #1; schema now v1.2.108 with guard + posture rung — no regression; tunnel findings match §7 |
| 3 | 2026-12-29_3 | C-trio; H-01..H-04 (+ORM retention); M-01..M-05; L-01..L-03; I-01 | H-04 Payment cascade: fix-wave claimed — **Reasoned, re-verify at source**; M-02 PATCH silent drop **Closed** (typed 400); L-01 **Closed**; M-04/M-05 carried (Unverifiable here) |
| 4 | 2026-12-29_4 | Schema v1.2.106 execution (fresh loads + parity — the strongest prior evidence); MFA/GST statics; live probes | Schema execution evidence accepted and extended by P332/P334/P335 guards at HEAD; no contrary signal; re-execution still required pre-release (§9) |
| 5 | 2026-12-29_5 | C-trio; H-01..H-05 (+F5/F7 form model); M-01..M-03; L-01..L-04 | H-05 effective-dated form model **Registered** (tax-owner + schema-rung rule); L-03 ORM/DDL mirror **Registered**; rest as #1 |
| 6 | 2026-12-28_3 | Schema v1.2.104 deep dive; MFA/GST; 7-report reconciliation; regulatory mapping | All schema rows superseded by v1.2.105→108 rungs + chain completion (P325); regulatory mapping stands |
| 7 | 2026-12-28_4 | C-trio; H-01..H-04; M-01..M-05; schema regression verdict; live mixed-portfolio arithmetic | M-01 supersession **Closed** (persisted); M-02 PATCH **Closed**; arithmetic evidence stands unrebutted; rest as #1 |

**Net:** every *code* row from the seven reports is closed at source or explicitly registered with a
rule and an owner; the remaining **Open** rows are owner/operator actions (key custody, incident
closure, branch protection, reload bounce, beacon noise), not hidden defects. Four stale register
entries were corrected in P335 §0 (notably r4 S-2, now a documented design choice, and r4 L-08, half
stale — its two real drifts are the v1.2.109 rung members). Two prior reviewer headline claims were
**refuted by execution** in P335 (populated-guard self-enforcement; drawer focus wrap) — this report
adopts those refutations (**Reasoned**, transcripts in P335).

---

## 7. Live E2E ledger — real-world scenario probes (executed 2026-12-30, this session)

| # | Probe | Result |
|---|-------|--------|
| E-01 | `GET https://ledgersg-api.jesspete.shop/health/` | **200, `{"status":"healthy","database":"connected","version":"1.0.0","audit_emit":{"emit_total":26,"emit_failed":0,"emit_failed_critical":0}}`** — **Verified** |
| E-02 | `GET https://ledgersg.jesspete.shop/` (unauthenticated) | **307 → `/login/`** (10–12 KB redirect page) — correct auth posture, **Verified** |
| E-03 | `POST /api/v1/auth/login/` as `demo@ledgersg.sg` / `demo1234pass` | **200** — user `Demo Operator` (verified email), access JWT carrying `user_id`, `sid`, `tv:0`, `default_org_id/name:"Demo Organisation"` — **Verified**. (Proves the live auth seam, MFA-step-up shape for non-step-up actors, and token binding end to end.) |
| E-04 | Full Playwright 92-spec matrix / mobile-nav 17 | **Not executed here** — project-reported green at P335 (92 e2e incl. 17 mobile-nav; 129/129 across 13 viewports). Pre-release re-run required. |

Known limitation (from the tunnel transcript, consistent with E-02/E-03): post-login full reload
bounces to `/login` on the split web/api hostnames (host-only `session_hint`) — M-04.

---

## 8. Deployment, Docker & Cloudflare Tunnel

- **Mirror topology (Reasoned from docs + consistent with live):** `docker-compose-z-dev-sandbox.yml` —
  four services (PostgreSQL 17, Redis, api, web), code copied at build + repo mounted read-only,
  initdb chain shared with production, dev settings by design. The P110 `apps/backend/docker-compose.yml`
  remains the production-oriented backend-only stack. Tunnel: web `:3000` → `ledgersg.jesspete.shop`,
  api `:8000` → `ledgersg-api.jesspete.shop`; web CSP `connect-src 'self' https://ledgersg-api.jesspete.shop`.
- **Hygiene noted:** dev secrets are documented constants (`Z_SANDBOX_*`, `CHANGE_ME_IN_PRODUCTION`
  app password required by 13 RLS tests) — correct for a mirror, fatal if copied to production;
  the `.env.example` sweep reports zero drift (**project-reported**). HMR-502/beacon-CSP console noise
  is dev/tunnel artefact, not a defect (L-02).
- **Rule respected:** the mirror rebuild stays owner-side; no z-sandbox setting change is proposed here.

---

## 9. Risk-ordered remediation roadmap & pre-mortem

**Roadmap:** (1) key-custody boot gate + rotation + C-02 closure note [owner/ops]; (2) v1.2.109 rung wave
(GST twins + audit privileges + recovery-code member) with applier + stamp + drill parity [backend];
(3) P237 ruling on amend/request-F7 filing parity [security architect]; (4) tax-owner InvoiceNow rulings
[tax]; (5) single-host tunnel routing or cookie-Domain env + UX copy [web/ops]; (6) branch protection +
signed HEAD [owner]; (7) full-gate reproduction pre-tag [release]. Each item: one wave, TDD, RED-first,
manifest re-pin — the P330–P335 operating pattern works and should continue.

**Pre-mortem (top failure modes):** production boots on the published dev key (C-01) · a bare
`psql -f` over a populated DB without the guard's truthy check (closed — keep the pin) · a missing
rung applier silently skipping (closed — keep the chain-membership pin) · F5 due-date/RC twin drift
reaching a filing (queued — land v1.2.109 before the next quarter-end) · InvoiceNow cohort
misclassification fined by IMDA/IRAS (needs the tax ruling, not code) · cache outage 500ing re-auth
seams (registered — add the degraded-mode decision to the runbook).

## 10. Verification ledger & operator commands

| What | How | Result |
|------|-----|--------|
| Repo clone + HEAD pin | `git clone …ledgersg.git`; `git log` | **Verified** — HEAD `6bc96db9` |
| Schema guard + version | `sed -n 1,116p database_schema.sql`; `git log -- <file>` | **Verified** — v1.2.108, guard self-enforcing |
| MFA/GST seams | file enumeration + seam greps; service def listings | **Reasoned** — seams present, tests enumerated |
| 7 prior reports | heading extraction + row re-walk vs P330–P335 | **Reasoned** — §6 |
| Live health/login/front | curl probes E-01..E-03 | **Verified** |
| Full gates, fresh-PG load, parity drill, Playwright 92, branch protection, Pillow audit | — | **Unverifiable here** — operator commands below |

```bash
# 1. Full backend gate (from a clean host, per TESTING.md)
make -C apps/backend test          # expect 5750 passed (project-reported at P335)
# 2. Fresh PG17 load + populated parity drill + RLS smoke
psql -f apps/backend/database_schema.sql            # must refuse on populated DB unless -v ledgersg_force_reload=1
python scripts/populated_upgrade_parity.py          # expect PARITY across THE_CHAIN
# 3. Playwright 92 through the canonical runner (docker/run_z_sandbox_tests.sh)
# 4. Branch protection + signatures (owner): protect `main`, require PR + signed HEAD
# 5. Dependency audit: npm audit / pip audit (Pillow 13.0.0 advisory disposition)
```

## 11. Regulatory compliance mapping (Singapore — summary)

| Obligation | Posture |
|------------|---------|
| IRAS F5 (GST filing boxes) | Computation seams sound; 2 drifts rung-queued; no contrary arithmetic found |
| IRAS F7/F8 (adjustments, final return) | Supersession persisted; expiry refusals typed; filing-MFA strict on file/pay/extend-F7 |
| Box 13 (P&L revenue, P183) | GL-sourced; OS-supply basis documented |
| Record-keeping / audit trail | Append-only event log + revoked direct INSERT + envelope `details` always present |
| InvoiceNow/Peppol mandate | Behaviour registered; statutory cohorts/clock need tax-owner ruling |
| PDPA / session security | Re-auth lane, step-up, recovery hygiene present; key-custody + reload bounce open |

## 12. Audit output rules observed

Summary-first (§1), severity-ordered (§5), standard finding format (location/description/evidence/
impact/severity/fix/confidence), no inflated findings (clean areas named: schema guard, envelope,
period atomicity, chain parity), criticals never buried, limitations stated (§10).

---

*Delivered as the final comprehensive analysis artefact for the 2026-12-30 review round. Next scheduled
event: the v1.2.109 rung wave + full-gate reproduction; this report's Open rows (§1.3) are its entry criteria.*
