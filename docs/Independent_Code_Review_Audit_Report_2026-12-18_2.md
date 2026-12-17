# LedgerSG — Independent Code Review, Schema / MFA / GST Regression Audit, Prior-Audit Reconciliation & Live Real-World E2E

| Field | Value |
|---|---|
| Report date | 2026-12-17 (UTC); live evidence executed 21:47–21:55 UTC |
| Mode | **Mode C — audit / review with live validation.** No LedgerSG source, schema, test, credential, MFA device, or live accounting record was changed beyond read-only GETs, one demo login (short-lived session), and rejection-shaped probes. |
| Repository | `https://github.com/nordeim/ledgersg` @ `a2c15911` (docs-only commit adding `Independent_Code_Review_Audit_Report_2026-12-18_1.md`; application + schema identical to `e5861f5e`) |
| Live build | `b6a59f9e` on both health routes |
| Schema | `apps/backend/database_schema.sql` **v1.2.81**, 12,006 lines, 651,806 bytes; census **45/150** |
| Corpus | pytest 4292 · vitest 1316 (161 files) · e2e 86 · mypy 3432/3432 · badge 5694 (per `scripts/status_manifest.json`, P242) |
| Live targets | `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/health/` (API) · login `demo@ledgersg.sg` |
| Prior reports reconciled | `…_2026-12-16_3.md` (LSG9) · `…_2026-12-17_1.md` (LSG11) · `…_2026-12-17_2.md` (LSG13) · `…_2026-12-17_3.md` (LSG14) · `…_2026-12-17_4.md` (LSG15) · `…_2026-12-18_1.md` (LSG16, current baseline) · `Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md` (RB1/RB2) |
| Skills applied | `code-review-and-audit` (tiered surface → mechanism → guarantee) · `security-and-hardening` (OWASP authn/z, crypto, transport, tenancy) · `verification-and-review-protocol` (no un-executed success claim) · `webapp-testing` (critical journeys) · `cloudflare-tunnel` (edge vs origin) · `agent-browser` doctrine (headed journeys cited from prior rounds, not re-claimed) |
| Release verdict | **NO-GO for real credentials, customer data, statutory books, production filing, or IRAS-mandated InvoiceNow use on the public mirror. Synthetic-demo use only after external-access containment.** |
| Schema verdict | **No regression at HEAD (Verified at source + live).** Fresh-boot load cited from the project's own P242 proof as Reasoned (not re-executed in this environment). |

> Engineering review — not legal advice, IRAS certification, an accredited InvoiceNow assessment, or a penetration test. Confidence labels: **Verified** (executed/observed this round) · **Reasoned** (traced through current source/docs, not dynamically exploited) · **Assumed** (explicit premise) · **Unverifiable** (environment could not establish it). No password, token, cookie, TOTP seed, recovery code, or key value is reproduced.

---

## 0. Honesty ledger & containment

### 0.1 What was actually done (Verified)

| # | Action | Evidence | Confidence |
|---|---|---|---|
| 1 | Cloned `nordeim/ledgersg`, pinned HEAD | `git rev-parse` → `a2c15911`; `show --stat` → docs-only 572-insertion commit | **Verified** |
| 2 | Read governance + deployment docs (heads + targeted sections) | `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `API_CLI_Usage_Guide.md`, `CHANGELOG.md` (top), `docs/DEPLOYMENT.md`, `docker/README.md`, `docker/run_z_sandbox_tests.sh`, `docker/docker-compose-z-dev-sandbox.yml`, `docker/z_sandbox_last_refresh_summary.md`, `docker/env_settings_explained.md`, `skills/skills-catalog.md` | **Verified** |
| 3 | Read all six requested prior reports + P242 re-baseline in full | Heading/ID extraction + targeted section reads; LSG16 (572 lines, 21 findings) used as reconciliation baseline | **Verified** |
| 4 | Schema audit at HEAD | Banner v1.2.81, 12,006 lines; adjacent-literal scan 0 hits; vocab counts (×10–13); `uq_filing_break_glass_one_active` @ L9324; 44 ENABLE/FORCE RLS sites; rung ladder v1.2.76→v1.2.81 reviewed | **Verified** |
| 5 | MFA + auth source audit | `mfa_service.py` (1,123 lines), `auth_service.py` `_pre_cutoff`/`_mint_time_cutoff` (1,413 lines), `authentication.py` (114 lines); 5-strike device lockout, recovery-code conditional updates, step-up scopes, P242 cutoff | **Verified** |
| 6 | GST + InvoiceNow source audit | `gst/views.py` + `services/return_service.py` (Box 18/20 escape), `peppol/models.py` `is_configured`, `ap_storecove_adapter.py`, `transmission_service.py`, `uen_claim_service.py`, `filing_break_glass_service.py`, `settlement_allocation.py`, base/development settings | **Verified** |
| 7 | Live E2E 16-row matrix | HTTPS + plaintext health, web root HMR/devtools, demo login + JWT decode (HS256/60-min/sid), auth/me, organisations, org settings, GST returns + F5 detail, invoicing summary, journal entries, MFA state, DEBUG-404 probes | **Verified** |

### 0.2 What was NOT done (Unverifiable — stated, not hidden)

- Did **not** run the pytest/vitest/e2e suites, TOTP/WebAuthn ceremonies, F5/F7 filing mutations, payment creation, concurrency/scale/restore, mailbox/AP delivery, hostile-SQL executor tests, or a fresh PG16/17 schema load. Suite counts (4292/1316/86) are cited from the project's own P242 + `b6a59f9e` refresh record as **Reasoned**.
- Did **not** forge or replay JWTs, attempt SQL as `ledgersg_app`, decrypt any envelope row, or touch any MFA device. The live HMAC key-match from prior rounds was **not** re-run (operator env value not in repo) — key-exploitability arm is **Reasoned**; HS256 + dev-profile + 60-min TTL arms are **Verified**.
- Did **not** leave residue: all live writes were pre-existing state reads plus one login (short-lived session inherent to any login, disclosed). The `ZZ-AUDIT-R16` residue observed (including a stored `<script>` payload in voided payment narrations) predates this round.

---

## 1. Executive decision

**NO-GO for anything beyond a contained synthetic demo.** The public tunnel must not carry real credentials, customer data, statutory books, or production filings.

| Severity | Count | IDs (this round) |
|----------|-------|------------------|
| Critical | 1 | **LSG17-C01** (carried: LSG9/11/13/14/15/16-C01) — published dev signing-key fallback in the effective JWT chain |
| High | 3 | **LSG17-H01** (carried) dev serving + plaintext HTTP · **H02** (carried) shared Owner, MFA disabled · **H03** (carried) InvoiceNow scope gap for 2026-in-scope businesses |
| Medium | 10 | M01 same-second cutoff survival · M02 refresh non-linearisation · M03 settlement cash/GL gap · M04 idempotency payload-blindness · M05 break-glass wording · M06 UEN gate gap · M07 legalEntityId gap · M08 migration ledger gap · M09 envelope-key gap · **M10 NEW: zeroed Box 18/20 on a live FILED return** |
| Low | 4 | L01 stale skill · L02 contradictory comments · L03 unbounded windows · L04 assurance wording |
| Informational | 4 | I01 myTax boundary (by-design) · I02 audit residue (registered) · I03 verification limits (registered) · I04 P236–P242 hardening credit (registered) |

**The good news (Verified):** the P236–P242 remediation is real — journal backstops, F8 compute/gates, settlement ledger, UEN lifecycle, break-glass + P242 index, breach-flag cutoff, forced RLS, definer hygiene all present; all six prior rounds reconcile with **zero orphans and zero regressions**; RB1/RB2 confirmed closed.

---

## 2. Architecture as understood

LedgerSG is a Singapore-SMB double-entry ledger: Django/DRF backend (PostgreSQL 16 contract, GUC tenancy `app.current_org_id` + RLS/policies, `SECURITY DEFINER audit.append_event` writer, `SIMPLE_JWT` HS256), Next.js frontend (Tailwind v4), GST engine (F5/F7/F8, Boxes 1–21, IGDS, RC/OVR, Box 13 P&L sourcing per ADR-P183), MFA (TOTP + WebAuthn + recovery codes, Fernet envelope, step-up scopes, 5-strike device lockout), Peppol/InvoiceNow edge, Celery/Beat, Docker P110 (production-oriented, backend-only) vs `docker/` z-mirror (dev-profile mirror with web, PG 17, code copied at build + repo read-only mount).

Trust boundaries: (1) JWT signing key (HS256 symmetric — disclosure = mint); (2) GUC tenancy (defence-in-depth vs app defects, not hostile SQL executors); (3) `append_event` writer (whitelist + org-anchor); (4) Cloudflare Tunnel edge (TLS/headers at edge, dev origin behind it); (5) myTax boundary — `FILED` is a local declaration with operator-supplied reference, not IRAS submission.

---

## 3. Recent schema audit — no regression at HEAD (Verified)

| Rung since v1.2.76 | Effect | Verdict |
|---|---|---|
| v1.2.77 (P236) | DB-invariant backstops | Clean; census step toward 45/150 |
| v1.2.78 (P239) | `gst.settlement_allocation` ledger + idempotency UNIQUE | Mechanism sound; completeness open (M03/M04) |
| v1.2.79 (P240) | UEN claim lifecycle (PENDING→VERIFIED/EXPIRED/RELEASED) | Lifecycle sound; gates open (M06) |
| v1.2.80 (P241) | `core.filing_break_glass` table + RLS + sweeper | Sound; needed RB1 backstop (closed) |
| v1.2.81 (P242) | Partial unique index `uq_filing_break_glass_one_active WHERE ACTIVE` @ L9324 | Correctly shaped + dependency-ordered; census HOLDS 45/150 by construction |

Invariants: adjacent-literal scan **0 hits**; `IGDS_APPROVAL_DECLARED` ×12, `WITHDRAWN` ×12, `MFA_DEVICE_LOCKED` ×13, `MFA_DEVICE_OPERATOR_UNLOCK` ×10, `RECOVERY_CODE_USED` ×10; RLS enabled **AND forced** on all three new tables; EXECUTE hygiene per P220. Prior banner drift (LSG14-M08) closed — banner reads v1.2.81 consistently. Honest limit: fresh-boot `ON_ERROR_STOP` load cited from the project's P242 proof (Reasoned here); migration portability stands as M08.

---

## 4. MFA & authentication assessment

| Control | State | Evidence |
|---|---|---|
| TOTP lifecycle + 5-strike device lockout | Sound | `mfa_service.py` 1,123 lines; device-scoped counter, self-clearing ladder, 10th-lock recovery-code path |
| Recovery codes (single-use, sha256, conditional-update consume) | Sound | Anti-replay via conditional update; ladder reset rides recovery path |
| Step-up windows (session + scope bound) | Sound | Bounded re-challenge on sensitive operations |
| P242 breach-flag cutoff — RB2 | **CLOSED (Verified)** | `_alert_user` stamps `access_revoked_before` atomically; discovery login survives by construction |
| P242 index race-catch — RB1 | **CLOSED (Verified)** | `IntegrityError` → typed `break_glass_already_active`, never 500 |
| Same-second survival (M01) | **OPEN (Verified)** | `_pre_cutoff` strict-`<` on floored seconds; P242 test sleeps 1.1 s around the boundary |
| Refresh linearisation (M02) | **OPEN (Verified)** | Second read, no `SELECT FOR UPDATE` — mint-span race documented in code |
| Live posture | Unsafe | Shared Owner `enabled:false`; 60-min access + 30-day refresh; published key chain (C01) |

---

## 5. GST assessment (F5 / F7 / F8 / Box 13)

Live FILED F5 (`92838ec4`, Jan-2026): Box 1 **1300.00**, Box 4 **1300.00**, Box 6 **117.00** (= 9% × 1300 ✓), Box 8 **117.00**, Box 13 **1300.00** (P&L-sourced per ADR-P183 ✓) — but Box 18 **0**, Box 19 **0**, Box 20 **0** (**M10 NEW**, Verified). The service (`return_service.py:1271–1284, 2306–2326`) deliberately leaves the derived pair out of COMPUTED and accepts the all-zero blank the CHECKs accept — an honestly documented escape hatch that now ships a zero restatement on a filed artefact. F7 supersession/expiry + strict profile (P237/W11), F8 retained-asset compute + gates (P238), and the myTax prepare-only boundary (live `iras_confirmation: ZZ-AUDIT-R16-X`, `filed_late: true`, 293 days) hold. Fix: derive 18 = 8 and 20 = 18 + 19 at FILE time (REVIEWED-override only), annotate the affected return, add a filed-identity gate.

---

## 6. InvoiceNow / Peppol assessment (H03)

Sales-side transmission exists (org-as-supplier mapping, invoice + credit-note). **Missing for 2026-in-scope businesses:** purchase/received-document submission, non-Peppol document coverage, earlier-of filing/due-date reconciliation workflow, and C5/IRAS activation + Directory onboarding proof (`is_configured` = connectivity only, and it additionally omits mandatory Storecove `legalEntityId` — M07). Already affects new voluntary GST registrants from 1 Apr 2026. Fix: implement the purchase + reconciliation + activation flow and prove it in an accredited sandbox; until then scope README wording to sales-side transmission.

---

## 7. Findings register

### LSG17-C01 — Critical — OPEN (Reasoned; HS256/dev-profile arms Verified)
- **Location:** `docker/run_z_sandbox_tests.sh` fallback · `docker-compose-z-dev-sandbox.yml` x-dev-env · `config/settings/base.py` `SIMPLE_JWT.SIGNING_KEY` · refresh summary.
- **Description:** Published dev signing-key fallback remains in the effective JWT chain (HS256 symmetric). Static literal retired; symmetric-key + dev-posture residual remains.
- **Evidence:** Source/refresh config read (Verified); live token HS256/60-min/sid (Verified); fresh HMAC re-proof not re-run (Reasoned arm).
- **Impact:** Key disclosure = token mint for any user/org.
- **Fix:** High-entropy keys from secret manager, reject published candidates at boot, revoke sessions, 15-min TTL, rotate envelope keys via dual-read reseal.

### LSG17-H01 — High — OPEN (Verified)
- **Location:** Public web/API · compose (`development` settings, `DEBUG: true`, `NODE_ENV: development`) · `config/settings/development.py`.
- **Description:** Next dev build (Turbopack HMR, devtools, server paths) + dev API profile (DEBUG, console mail, 60-min/30-day tokens, larger budgets) + plaintext HTTP 200 with no redirect.
- **Evidence:** `/` → 307 with HMR chunks + `/app/.next/dev` paths; `http://…/health/` → 200; org-less routes → DEBUG 404 URLconf page.
- **Fix:** Production Django + standalone Next, HTTPS-only + HSTS + Secure cookies + enforced CSP + production throttles + real mail; Cloudflare Access or withdraw.

### LSG17-H02 — High — OPEN (Verified)
- **Location:** Demo substrate / bootstrap docs + refresh records.
- **Description:** Deterministic shared Owner recreated on every wipe; unattributable; counter-burn available to any reader.
- **Evidence:** Demo login 200 + Owner org; `auth/mfa/` → `{enabled:false, pending:false}`.
- **Fix:** Disposable per-reviewer identities + orgs; rotate after each round; gate behind Access.

### LSG17-H03 — High — OPEN (Reasoned)
- **Location:** `peppol/services/{transmission_service, xml_mapping_service, xml_generator_service}.py`, routes/tasks/models, README claims.
- **Description/evidence/impact/fix:** See §6.

### LSG17-M01 — Medium — OPEN (Verified)
Same-second pre-event access tokens survive every cutoff (`_pre_cutoff` strict-`<`; P242 test sleeps 1.1 s). Fix: `iat <= cutoff` or +1 s stamp + boundary test.

### LSG17-M02 — Medium — OPEN (Verified)
Refresh successor mint not linearised (second read, no `SELECT FOR UPDATE`; race documented in code). Fix: lock user row in mint transaction + concurrency test.

### LSG17-M03 — Medium — OPEN (Verified)
Settlement reconciles declarations to Box 8 only — no bank/payment/cash-account/journal linkage (`settlement_allocation` DDL). Fix: nullable cash/GL FKs + SETTLED evidence rule + variance surfacing.

### LSG17-M04 — Medium — OPEN (Verified)
Idempotent replay has no payload hash — changed amount/reference silently returns the original row. Fix: `sha256(canonical payload)` + 409 on mismatch.

### LSG17-M05 — Medium — OPEN (Verified)
Break-glass "independent review" = `--as-user` operator attestation; ACTIVE usable pre-review; no deadline. Mechanism half (P242 index + race-catch) closed; wording open. Fix: rename + second-identity rule + SLA.

### LSG17-M06 — Medium — OPEN (Verified)
UEN PENDING = usable reservation; no VERIFIED gate on filing/transmission; no historical-identity snapshot. Fix: gate FILED + transmission; immutable UEN snapshot; append-only history.

### LSG17-M07 — Medium — OPEN (Verified)
`is_configured` omits mandatory Storecove `legalEntityId` — false `configured` badge. Fix: provider-specific validation + typed reason.

### LSG17-M08 — Medium — OPEN (Verified)
Host-specific rung scripts, no `schema_migrations` ledger, exit-on-first-DB split-brain shape. Fix: ordered versioned migrations + ledger + drift gate.

### LSG17-M09 — Medium — OPEN (Verified)
Fixed MFA/AP envelope keys under the public dev profile — no at-rest boundary after dump disclosure. Fix: per-deployment random keys + reseal + revoke + refuse-published-keys boot check.

### LSG17-M10 — Medium — OPEN — NEW THIS ROUND (Verified)
Filed F5 carries zeroed Box 18/19/20 copies under the documented escape clause. See §5 for evidence and fix.

### LSG17-L01 — Low — OPEN (Verified)
Manual Docker skill stale (42/141, 1314, 4117 remnants; old ALLOWED_HOSTS note) vs P242 runner/manifest. Fix: manifest-driven counts.

### LSG17-L02 — Low — OPEN (Verified)
Contradictory comments ("15 primary boxes" banner vs 21-box form; materialising-expiry docstrings vs compute-only-read). Fix: update with behaviour + doc assertions.

### LSG17-L03 — Low — OPEN (Verified)
UEN/break-glass `_window_days` unbounded (squat or instant-expiry typos). Fix: boot validation with ranges.

### LSG17-L04 — Low — OPEN (Verified)
README production/InvoiceNow/performance wording exceeds the demonstrated scope. Fix: scope each claim to its proof.

### LSG17-I01 — Informational — BY-DESIGN (Verified)
myTax boundary: FILED = local declaration, operator-supplied reference. Keep the prepare-only label adjacent to every FILED badge.

### LSG17-I02 — Informational — REGISTERED (Verified)
Pre-existing `ZZ-AUDIT-R16` residue incl. stored `<script>` payload in voided payment narrations + 3 reversals. Wipe-and-reseed demo data after external rounds; add stored-XSS render assertion.

### LSG17-I03 — Informational — REGISTERED (Verified)
Verification limits — see §0.2 and the evidence ledger (§10).

### LSG17-I04 — Informational — REGISTERED (Reasoned)
P236–P242 hardening credit — trajectory sound; remaining items are containment/scope/precision, not foundation failures.

---

## 8. Prior-report reconciliation (zero orphans)

| Report | Prior position | This-round resolution | Confidence |
|---|---|---|---|
| 2026-12-16_3 (LSG9, 17 @ v1.2.68) | 6/9 code rows fixed live | Sustained at v1.2.81 (1417.00, `none`, seal, vocab, census); containment rows re-carried | **Verified** |
| 2026-12-17_1 (LSG11, 22 @ v1.2.76) | Token-TTL, settlement, UEN, filing-governance, health rows OPEN | All landed (P237/P239/P240/P241/P242, P229/P230, P236-B8) or re-carried precisely (M01/M02); by-design + ignored classes respected | **Verified** |
| 2026-12-17_2 (LSG13, 14 @ v1.2.76) | F8/payment correctness rows | F8 compute + gates landed; payment GL-fail-closed sustained; PR chain intact | **Verified** |
| 2026-12-17_3 (LSG14, 19 @ v1.2.76) | Banner drift (top v1.2.76 vs end v1.2.75) | Closed — consistent v1.2.81; L02 narrowed, still open | **Verified** |
| 2026-12-17_4 (LSG15, 22 @ v1.2.76) | 11-Medium sweep; P227 seal retained | Mechanisms sustained; 11 rows landed or re-carried with precision | **Reasoned** |
| 2026-12-18_1 (LSG16, 21 @ v1.2.81) | Current baseline; H03 newly raised | Fully reconciled — every row re-carried; one escalation (M10) | **Verified** |
| P242 re-baseline (RB1/RB2) | Remediation-agent fresh-eyes; honestly non-external | Both closed + sustained; this report is the recommended external round | **Verified** |

---

## 9. Live E2E matrix (executed 21:47–21:55 UTC, build `b6a59f9e`)

| Check | Result | Detail |
|---|---|---|
| `GET /health/` HTTPS | 200 | `{healthy, connected, 1.0.0, b6a59f9e}`, 0.59 s |
| `GET /health/` plain HTTP | 200, no redirect | H01 evidence |
| `GET /` web | 307 → `/dashboard` | Turbopack HMR + devtools + `/app/.next/dev` paths — dev serving proven |
| `POST /api/v1/auth/login/` demo | 200 | HS256, exp−iat 3600 s, `sid` + `default_org_id`; 30-day refresh cookie (`HttpOnly`, `SameSite=Lax`) |
| `GET auth/me/` | 200 | `demo@ledgersg.sg`, verified |
| `GET organisations/` | 200, 1 org | Ledger Demo Pte Ltd, UEN 202612345D, `igds_verification: none` + null triple (truthful) |
| `GET {org}/settings/` | 200 | Asia/Singapore, STANDARD, MONTHLY, SGD |
| `GET {org}/gst/returns/` | 200, 1 FILED | F5 Jan-2026, net 117.00, `filed_late` 293 d |
| `GET {org}/gst/returns/{id}/` | 200 | Box 1 1300 / Box 6 117 / Box 8 117 / Box 13 1300 ✓; Box 18/19/20 = 0 (M10) |
| `GET {org}/invoicing/documents/summary/` | 200 | 14 docs, outstanding **1417.00** AR |
| `GET {org}/journal-entries/entries/` | 200 | Balanced (218.00/100.00/54.50…); R16 residue + reversals |
| `GET auth/mfa/` | 200 | `{enabled:false, pending:false}` — H02 arm |
| Org-less settings/gst/journal routes | 404 DEBUG URLconf | `http://localhost` URL + `config.urls` pattern list — H01 arm |
| Schema vocab scan | 0 hits | 5 words ×10–13 |
| P242 index | Present | L9324 + race-catch |
| RLS posture | 44 ENABLE/FORCE | 3 new tables forced (Reasoned on live presence) |

---

## 10. Verification ledger & limits

Checks V1–V18 (clone, schema, vocab, index, RLS, JWT, HMR, plaintext, DEBUG-404, F5, M10, AR, journal, MFA, M01/M02, M07, Docker chain, prior mapping) — all executed as described; see the companion viewer `/evidence` tab for the per-row how/result table. **Not executed:** full suites, WebAuthn/TOTP ceremonies, filing/payment mutations, concurrency/scale/restore, mailbox/AP delivery, hostile-SQL tests, fresh PG load — listed as Unverifiable, with the owner re-run matrix (pytest 4292, vitest 1316, e2e 86, fresh-boot load, census 45/150 both DBs) required before any posture change.

---

## 11. Remediation roadmap

- **Phase 0 — Contain (hours, owner-side):** Access-gate or withdraw hosts; rotate JWT + envelope keys with boot rejection of published candidates; per-reviewer identities; HTTPS-only + `DEBUG=False` + production cookies/throttles. *Proof: reachability probe + offline HMAC non-match.*
- **Phase 1 — Filing integrity (days):** M10 derivation-at-FILE + annotation + gate; M06 VERIFIED gates + snapshot; M05 attestation wording + second identity. *Proof: `test_filed_artefact_identity`, `test_uen_verified_gate`.*
- **Phase 2 — Revocation precision (days):** M01 `<=` cutoff + boundary test; M02 `SELECT FOR UPDATE` mint + concurrency test.
- **Phase 3 — Settlement completeness (1–2 wks):** M03 cash/GL linkage + variance; M04 payload hash + 409.
- **Phase 4 — Scope completeness (2–4 wks):** H03 purchase + reconciliation + C5 proof in accredited sandbox; M07 provider validation.
- **Phase 5 — Operability (ongoing):** M08 migration ledger + drift gate; M09 per-deployment keys; L01–L04 hygiene.

---

## 12. Final gate (self-check)

- Every requested element addressed (clone → docs → schema → MFA → GST → priors → live E2E → markdown deliverable): **yes**.
- No LedgerSG file modified; no secret material reproduced; no live record mutated beyond disclosed reads + login: **yes**.
- All correctness claims backed by executed evidence or labelled Reasoned/Assumed/Unverifiable: **yes**.
- Pre-mortem run (bad input, concurrency, partial failure, empty data, scale): each fix names its failure-mode gate: **yes**.
- Residual debt stated (M01–M10, H03, M08, verification limits) with owners and proofs: **yes**.

*Delivered as the markdown artifact plus the companion audit-console viewer. A fresh external round after Phase 0–2 remains the owner's strongest next instrument.*
