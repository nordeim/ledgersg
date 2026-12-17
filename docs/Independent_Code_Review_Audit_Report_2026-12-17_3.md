# LedgerSG — Comprehensive Code Review, Schema / MFA / GST Regression Audit, Prior-Audit Reconciliation & Live Real-World E2E

| Field | Value |
|---|---|
| Report date | 2026-12-17 (UTC), executed 2026-12-16 23:32 → 23:35 UTC |
| Mode | Mode C — audit / review with live validation. **No LedgerSG application source, schema, test, credential or live accounting record was changed by this review beyond the read-only probes and the PATCH updated_at side-effects disclosed in §1.3.** |
| Repository | `https://github.com/nordeim/ledgersg`, `main` @ `d4e827fc` at clone time |
| Schema reviewed | `apps/backend/database_schema.sql`, 10,855 lines, rung v1.2.76 (banner still reads v1.2.75 — §LSG14-M08) |
| Live build under test | Both health routes → `build_sha a19e9a7ef3bfaf156a1709349b049f657627f70f` (`update session log`). `git diff --name-only a19e9a7e..HEAD` lists only `docker/*` and `docs/*` (+ archived opencode probes) — **no application or schema file differs, so the reviewed HEAD source applies to the live build** (Verified) |
| Live targets | `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/` (API) |
| Prior reports reconciled | `docs/Independent_Code_Review_Audit_Report_2026-12-16_1.md` (LSG9, 17 findings) · `…_2026-12-16_2.md` (LSG10, 21 findings) · `…_2026-12-16_3.md` (LSG9-carry round) · `…_2026-12-17_1.md` (LSG11) · `…_2026-12-17_2.md` (LSG13, read for de-duplication) |
| Skills applied | `code-review-and-audit` (tiered method: surface → mechanism → guarantee) · `security-and-hardening` (OWASP lens: authn/z, crypto, transport, tenant isolation) · `verification-and-review-protocol` (no un-executed success claim; every claim labelled) · `webapp-testing-journey` / `e2e-testing-lessons` (plan → execute → inspect → evidence) · `code-review-checklist` (dimensions sweep) — from `skills/skills-catalog.md` (343 skills). Skill directories confirmed present; bundled tooling was not executed, only their structure followed. |
| Release verdict | **NO-GO for real credentials, customer data, statutory books or production filing on the public tunnel.** |

> Engineering review — not legal advice, IRAS certification, a penetration test, or proof that every repository test passes. Confidence labels: **Verified** (executed/observed in this review through a fresh HTTP, HMAC, or source read) · **Reasoned** (logical conclusion from traced code/contracts, not executed on that path) · **Assumed** (stated premise) · **Unverifiable** (not established in this environment). No password, token, TOTP seed, recovery code, or cookie value is reproduced beyond truncated structural prefixes necessary as evidence.

---

## 0. Executive decision

LedgerSG's accounting core remains, on the evidence executed here, **well engineered**: exact decimal arithmetic, server-derived GST boxes, immutable filing declarations with a now three-rung tombstone terminality doctrine (P233–P235), a service-layer statutory write-once guard on tax-code rates (P226), typed domain errors, step-up-gated F8 creation (P232), RLS-first SQL design, and an unusually honest in-repo audit register (P221–P235 narratives, corpus pins, session logs).

The release position is still **NO-GO**, for reasons that are *live today* and re-verified in this round:

1. **Live JWTs are signed with a repository-published key.** A fresh `demo@ledgersg.sg` access token HMAC-verifies against the documented `Z_SANDBOX_SECRET_KEY` runner literal (`ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef`). Anyone reading the repo can forge HS256 tokens (§LSG14-C01, Verified).
2. **The public host serves the development profile.** Fresh web HTML carries Turbopack/HMR/`next-devtools` development artifacts; the API answers a Django DEBUG 404 page; plaintext-HTTP `/health/` returns 200 with no redirect; no HSTS; `refresh_token` and `session_hint` cookies lack `Secure` (§LSG14-H01, Verified).
3. **The shared Owner credential is published, valid, and MFA-less.** Fresh login as `demo@ledgersg.sg` (demo password as supplied with this request; published in repo docs) returns 200; `/auth/mfa/` reports `enabled:false` (§LSG14-H02, Verified).
4. **The P226 statutory guard is real but partial.** `PATCH …/tax-codes/{SR}/ {rate:0.0500}` is now refused with typed `statutory_field_immutable` (the LSG10-M01 rate hole is closed — Verified fixed). But the other eight `STATUTORY_FIELDS` (`f5_*_box`, `is_gst_charged`, `effective_from/to`, `is_input/output`) never reach the guard: the update serializer drops them, the API answers 200, values stay unchanged, yet `updated_at` bumps — a silent-ignore with a write side-effect (§LSG14-M01, Verified live + source).
5. **Schema hygiene drift at the top of the most critical file.** The banner still reads v1.2.75 while the v1.2.76 rung section is present; the file holds 72 `CREATE POLICY` statements against the "42/141" census idiom — the census class that prior rounds flagged persists in a new shape (§LSG14-M08, Verified).

### 0.1 Findings by severity (this round, deduplicated by root cause)

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | LSG14-C01 |
| High | 2 | LSG14-H01, LSG14-H02 |
| Medium | 8 | LSG14-M01 … LSG14-M08 |
| Low | 5 | LSG14-L01 … LSG14-L05 |
| Informational | 3 | LSG14-I01 … LSG14-I03 |
| **Total** | **19** | Ordered by severity in §3 |

### 0.2 Immediate actions (ordered)

1. Put both hostnames behind Cloudflare Access (or withdraw them) **before anything else**; the repo's own `docker/readme_cloudflare_tunnel_config.md` documents the procedure.
2. Replace the effective `SECRET_KEY`/JWT signing key with non-repository high-entropy material, delete the runner literal from docs/history or mark it non-effective, refuse to boot when the key matches any published literal, and invalidate all sessions/refresh tokens.
3. Rotate/withdraw the published Owner credential; stop recreating it on public refreshes; use disposable reviewer identities and organisations.
4. Serve production Django/Next on any public hostname (production settings, HTTPS-only + HSTS, `Secure` cookies, `DEBUG=False`, admin unmounted, no Turbopack dev server).
5. Close LSG14-M01 at the serializer seam: reject unknown/statutory keys on tax-code PATCH with the same typed 400 the settings PATCH already uses (P223 doctrine), instead of 200-with-ignore; stop bumping `updated_at` on no-op writes.
6. Re-pin the schema banner and census wording to the manifest (extend the P233 corpus-pins gate to the schema banner), and add the two P224 regression shapes plus a tax-code-PATCH unknown-key test to the standing suite.

---

## 1. Verification and honesty ledger

### 1.1 What was actually executed (Verified)

| # | Activity | Method | Result | Confidence |
|---|---|---|---|---|
| 1 | Repo clone + doc review | `git clone`; heads/outlines of `AGENTS.md` (v3.99.68), PAD, `README.md`, `API_CLI_Usage_Guide.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `docker/*` (compose, runner, env-settings, tunnel config, last-refresh summary) | Architecture, SQL-first/RLS/service-layer doctrine, tunnel topology understood; full line-by-line reading of 0.1–0.5 MB narrative docs NOT claimed | Verified as section-based review |
| 2 | Live health (HTTPS + HTTP) | `curl` HTTPS + plaintext HTTP on `/health/` and `/api/v1/health/` | `healthy`, `database=connected`, `version=1.0.0`, `build_sha a19e9a7e…` on all four; plaintext HTTP returns 200 (no redirect) | Verified |
| 3 | Live/build equivalence | `git show a19e9a7e`, `git diff --name-only a19e9a7e..HEAD` | Intervening files are `docker/*` + `docs/*` only — no app/schema drift | Verified |
| 4 | JWT key proof | Fresh login token, offline HMAC-SHA256 against two repo literals | Runner literal **MATCHES**; dev-throwaway does not | Verified |
| 5 | Authenticated E2E (~20 scenarios) | `curl` harness with browser UA as `demo@ledgersg.sg` | §5 matrix: login, me, MFA state, sessions, orgs, tax codes, returns, deadlines, turnover, calc validation, PATCH matrix, UEN probe, bad-login ×3, DEBUG 404, admin 302, transport headers | Verified |
| 6 | Tax-code guard matrix | `PATCH` rate/box/flag/effective/code on live SR + BL rows | Rate → typed 400 (fixed); box/flag/effective/code → 200 with values unchanged but `updated_at` bumped (residual) | Verified live |
| 7 | Source review: MFA | `mfa_service.py` gates (device lock ladder, anti-replay counter, Fernet envelope, recovery consumption), settings envelope keys | §6 | Verified at source |
| 8 | Source review: GST | `tax_code_service.py` STATUTORY_FIELDS + P226 guard, `serializers.py` update shape, `views.py` PATCH path, `return_service.py` EXPIRED tombstone arms, F8 create view + routes | §7 | Verified at source |
| 9 | Source review: schema history | `git log` on `database_schema.sql` (P232–P235), rung sections v1.2.74–v1.2.76, banner, `CREATE POLICY/TRIGGER` counts | §4 | Verified at source/history |
| 10 | Web dev-artifact check | `curl` web root + redirect follow | 307 `→ /dashboard/`; body carries `turbopack`, `next-devtools`, HMR chunks | Verified |
| 11 | Skills | `skills/skills-catalog.md` + skill directories listed | 343-skill catalog; five review-relevant skills applied structurally | Verified |
| 12 | Prior reports | All four requested reports (+17_2 for de-dup) read; findings extracted | §8 reconciliation matrix | Verified |

### 1.2 What could NOT be done (Unverifiable / not performed)

- **Repository gates were not run** (pytest 4117 / Vitest 1314 / tsc / ESLint / Ruff / mypy / Playwright 86 / RLS smoke). This sandbox has no Docker/PG16/Redis stack for the LedgerSG tree. Every "suite green" statement in the repo is therefore **Unverifiable here**; the P235 certification narrative is treated as a claim, not an observation.
- **No fresh schema execution.** No local PostgreSQL load, census query, or COMMIT probe was run. P224/P235 trigger behaviour is assessed at source/history, not by execution (prior round LSG10/LSG11 executed these; this round cross-checks their shapes against the current file).
- **No browser-UI E2E** (no Chromium). Web evidence is HTTP-level only.
- **MFA lifecycle was not exercised live** (arming TOTP on the shared account would lock out the owner — a previous round did exactly this). MFA conclusions are source + unenrolled-state behaviour.
- **No F7/F8 filing, payment, invoice, org-mutation, or destructive write was performed** beyond the disclosed PATCH probes. Lifecycle conclusions for F7/F8/payment are source + prior-live-evidence based (Reasoned).
- **No token forgery/replay test.** The HMAC match proves signing-key capability; exploitability through session (`sid`) checks was not probed (Reasoned).
- **No dependency/security scan** (npm/pip audit) of the LedgerSG tree was run here.

### 1.3 Residue left on the live mirror (mine, all attributable)

- ~8 authenticated sessions (`ZZ-AUDIT-*` default-org names) from fresh logins — operator may revoke.
- `PATCH` probes on the `ZZ-AUDIT-SCRATCH-20261217` org's SR + BL tax-code rows: **values unchanged** (guard/ignore held) but `updated_at` bumped (the LSG14-M01 side-effect itself). No rate, box, flag, or monetary value was altered; no return was filed, paid, amended, or deleted.
- 3 failed-login 401s on the demo account (throttle probe).
- No org, return, invoice, payment, member, or MFA state was created, filed, or destroyed by this review.

---

## 2. Architecture and trust boundaries (confirmed at source + live)

- **Web:** Next.js App Router + TanStack Query + Radix. Access token in module memory; refresh via HttpOnly cookie + JS-readable `session_hint`. **The public host serves `next dev` (Turbopack) output** — Verified.
- **API:** Django/DRF, SimpleJWT HS256 with `SIGNING_KEY = SECRET_KEY`, service-layer rules, typed domain errors (`common.exceptions`), request-scoped tenant middleware. **The public mirror runs `config.settings.development`** (`DEBUG=True`, console email, CORS allow-all unless pinned) — Verified via DEBUG 404 page + compose file.
- **Data:** SQL-first PostgreSQL 16, unmanaged ORM mirrors, `NUMERIC(19,4)`, GUC tenant context, FORCE RLS doctrine, immutable journal/audit triggers, statutory GST triggers (§11e three-body identity + P233–P235 tombstone arms).
- **MFA:** TOTP (pyotp, RFC-6238 counter anti-replay, ±1 skew window), Fernet-sealed secrets, sha256 single-use recovery codes, device lock ladder (5 strikes → escalating 15-min+ windows, cap at 10 with recovery-only exit), 12 scope-stamped step-up windows, WebAuthn RP-bound ceremonies.
- **GST:** Dated tax-code rows with effective windows, server-resolved rates, full F5 box engine (Boxes 1–21 + IGDS section), F5→F7→F8 lifecycle with EXPIRED tombstone terminality, one-shot payment evidence, turnover monitor (retrospective statutory + prospective informational).
- **Tunnel:** Cloudflare Tunnel `ledgersg.jesspete.shop → web:3000`, `ledgersg-api.jesspete.shop → api:8000`; compose `z-dev-sandbox` project; `Z_SANDBOX_*` dev secrets published in `docker/z_sandbox_last_refresh_summary.md` and the runner (Verified at source).

---

## 3. Findings — ordered by severity

### Critical

#### LSG14-C01 — Live JWTs remain signed with the repository-published runner fallback (carried; now re-Verified live)
- **Evidence:** fresh access token HMAC-SHA256 `MATCH` on `ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef` (runner default, `docker/run_z_sandbox_tests.sh:62`, `docker/z_sandbox_last_refresh_summary.md:6`); dev-throwaway non-match. Payload carries `token_type:access`, `user_id`, `sid`, `default_org_id`. HS256 `SIGNING_KEY = SECRET_KEY` (`config/settings/base.py:350`); public mirror injects the runner literal via compose (`SECRET_KEY: ${Z_SANDBOX_SECRET_KEY…}`, `DJANGO_SETTINGS_MODULE: config.settings.development`).
- **Impact:** any repo reader can mint structurally valid tokens for any `user_id`/`org_id` shape; only server-side `sid`/membership checks stand between a forged token and tenant data. Full account/tenant compromise capability.
- **Severity:** Critical. **Confidence:** Verified (cryptographic match on a token the live API issued to this review).
- **Fix:** non-public ≥50-char key, boot refusal on any published literal (extend the existing service-mode weak-key gate to development-behind-tunnel), revoke all sessions/refresh tokens, rotate. Prior reports' identical recommendation stands unimplemented.

### High

#### LSG14-H01 — Internet-facing tunnel still serves development tooling, DEBUG output, plaintext HTTP, and non-Secure cookies (carried; Verified)
- **Evidence:** web body contains `turbopack`, `next-devtools`, HMR chunks (12 `__next` markers); API 404 on `/api/v1/nonexistent-xyz-123/` returns the Django DEBUG page (`Page not found at …`, 4258 bytes); plaintext `http://ledgersg-api.jesspete.shop/health/` → 200 JSON (no redirect); HTTPS responses carry no `Strict-Transport-Security`; `refresh_token` (`HttpOnly; SameSite=Lax; Path=/api/v1/auth/`) and `session_hint` (`Domain=jesspete.shop`) both lack `Secure` on an HTTPS login response. Web `http→https` 307 works; API does not redirect.
- **Impact:** dev-server fragility + info disclosure on the internet; cookie theft over any HTTP interception; downgrade-friendly transport posture.
- **Severity:** High. **Confidence:** Verified (fresh headers + bodies).
- **Fix:** production settings + production Next build on any public hostname; HSTS; `Secure` cookies; HTTP→HTTPS redirect on the API ingress; unmount `/admin/` publicly (currently 302, still mounted).

#### LSG14-H02 — Published shared Owner credential remains live with MFA disabled (carried; Verified)
- **Evidence:** `demo@ledgersg.sg` (+ supplied demo password, published in repo docs) → 200 with `user.email_verified:true`; `GET /api/v1/auth/mfa/` → `{"enabled":false,"pending":false}`; sessions list shows ~8 live refresh sessions; prior reports confirm the credential is published in-repo and recreated on refresh.
- **Impact:** shared privileged identity with no second factor, usable by anyone reading the docs; combined with C01/H01 the demo org's books are indefensible.
- **Severity:** High. **Confidence:** Verified (login + MFA state observed; publication history from prior verified reports + repo docs).
- **Fix:** withdraw/rotate, disposable reviewer identities, stop seeding the published credential on public refreshes.

### Medium

#### LSG14-M01 — Tax-code statutory guard is rate-only; eight other statutory fields are silently ignored with a 200 and an `updated_at` bump (NEW residual; Verified live + source)
- **Evidence (live):** `PATCH {rate:0.0500}` on SR → `400 statutory_field_immutable` (P226 guard works). `PATCH {f5_supply_box:3}` / `{is_gst_charged:false}` / `{effective_from:2020-01-01}` / `{code:SRX}` on the same SR row → `200` with **values unchanged** (`f5_supply_box:1`, `is_gst_charged:true`, `effective_from:2024-01-01`, `code:SR`) but `updated_at` advanced on every call. (live matrix §5.4).
- **Evidence (source):** `TaxCodeUpdateSerializer` declares only `name/rate/description/is_active` — extra keys never enter `validated_data` (DRF silent-drop); `TaxCodeService.STATUTORY_FIELDS` lists nine fields (`rate, f5_supply_box, f5_purchase_box, f5_tax_box, is_gst_charged, effective_from/to, is_input, is_output`) but the view can only ever deliver `rate` to the guard; `update_tax_code` unconditionally `save()`s (hence the timestamp bump). `code` is not in STATUTORY_FIELDS at all.
- **Impact:** no corruption (values hold), but a 200 that changes nothing while mutating `updated_at` is a contract lie: clients, auditors, and sync jobs cannot distinguish "applied" from "dropped"; audit-trail timestamps become noise; a future serializer widening without the guard would reopen LSG10-M01 silently.
- **Severity:** Medium. **Confidence:** Verified (live matrix + traced serializer/service/view lines).
- **Fix:** strict serializer (`unknown=RAISE` or explicit `validate()` rejecting any key outside the editable family with the P223 typed-400 idiom); add `code` to STATUTORY_FIELDS; skip `save()` when nothing changed; regression test: PATCH each of the nine fields + one unknown key, assert 400 + `updated_at` frozen.

#### LSG14-M02 — Filing governance still permits a sole, MFA-less Owner to file and amend (carried; Verified precondition + Reasoned path)
- Live precondition verified (Owner, MFA off, org with REVIEWED F5). The file/amend seams are step-up-gated (`CanFileGST` + `gst_filing` scope) but the policy defaults leave four-eyes optional and the 14-day factor-less window open (source). No filing was executed here; the path conclusion follows the traced permission + prior live filing evidence.
- **Fix:** require MFA-enrolled filer + second approver for FILE/AMEND outside bootstrap; narrow the grace window.

#### LSG14-M03 — Login IP rate limiting does not engage on the public mirror (carried; Verified behaviour, cause Reasoned)
- Three consecutive wrong-password logins → three identical `401 invalid_credentials`, no delay, no `Retry-After`, no throttle code. Cause not re-traced here (prior rounds point at dev-profile/CF-trust configuration); behaviour alone sustains the finding.
- **Fix:** verify `TRUSTED_PROXIES` + CF `X-Forwarded-For` handling on the mirror; add a live login-throttle probe to the standing E2E.

#### LSG14-M04 — Global UEN uniqueness still enables squatting and an organisation-existence oracle (carried; Verified shape, Reasoned exploit)
- `POST /api/v1/organisations/ {uen:M91234567X…}` shape returns a precise format-validation 400 (good hygiene, and the message honestly discloses that ACRA publishes no checksum). Duplicate-UEN behaviour was not re-probed with a valid-format UEN here to avoid creating squat rows; the global-unique + explicit-duplicate-400 design is confirmed at source and in prior live evidence. Unverified-claim reservation + enumeration oracle therefore stand as Reasoned.
- **Fix:** verify-then-reserve (ACRA/MyInfo check before global reservation), scoped uniqueness, generic duplicate message + rate limit.

#### LSG14-M05 — GST settlement evidence remains one-shot and unreconciled (carried; Reasoned)
- Not re-mutated live this round (no payment submitted). Source + prior live evidence: nominal one-shot acceptance with remainder refusal, unreconciled to computed liability and filing date. IRAS-faithful settlement needs liability-tied reconciliation, not just amount acceptance.
- **Fix:** reconcile payments against the FILED liability; part-payment schedule; over/under-payment typed states.

#### LSG14-M06 — Development MFA/AP envelope keys remain repository-published on the served profile (carried; Verified at source)
- `development.py:37–42`: `AP_ENCRYPTION_KEY = ZGV2LW9ubHktdGhyb3dhd2F5LWFwLWtleS0wMDAwMDA=` and `MFA_ENCRYPTION_KEY = ZGV2LW9ubHktdGhyb3dhd2F5LW1mYS1rZXktMDAwMDA=` — labelled throwaways, but they are the *effective* keys on the public mirror. Any DB/backup disclosure unseals TOTP secrets and AP keys.
- **Fix:** env-only keys on any networked host; rotation/re-seal procedure (DEPLOYMENT §12.6 exists — use it); audit whether any backup ever left the host.

#### LSG14-M07 — F7/F8/GST-settlement lifecycle redesigns are narrower but still open (carried with material P232–P235 progress; Reasoned)
- **Closed since the reconciled reports (source-verified):** F8 gains a public step-up-gated `POST returns/create-f8/` (P232) with filing-completeness gate (`retained_assets_undeclared`) and declaration-staleness closure; EXPIRED tombstone terminality hardened across compute/file/pay/declare seams with typed `return_expired_*` codes (P233–P235) including the DB-level UPDATE/DELETE backstop (v1.2.76 rung).
- **Still open:** F7 successive supersession + 14-day expiry lineage; F8 retained-asset/Box 1-6 completeness; settlement reconciliation (M05); dashboard/GST-due-date hard-coding (prior LSG10-M06, not re-probed here). IRAS guidance confirms these are statutory-record fidelity, not UX polish.
- **Fix:** keep the §9 scenario matrix on the release gate; execute the full F5→F7→F8→pay journey on an isolated stack with faithful records before claiming closure.

#### LSG14-M08 — Schema banner and census wording drift on the most critical file (NEW; Verified)
- `database_schema.sql` tail banner reads `LedgerSG v1.2.75` while rung sections document v1.2.75 (P233) *and* v1.2.76 (P235, line ~9115). The file contains 72 `CREATE POLICY` + 67 `CREATE TRIGGER` statements against the "42/141" census idiom in headers — the same drift class as prior LSG10-L06 in a new shape. No constraint/policy/trigger *removal* was found in the P232–P235 history scan (removed-lines review; additions only: tombstone arms, F8 gates, seal family).
- **Fix:** extend the P233 corpus-pins gate to the schema banner + census cells; single manifest-sourced truth for table/policy/trigger counts.

### Low

#### LSG14-L01 — `SECURITY DEFINER` PUBLIC EXECUTE residual (carried; Reasoned — not re-executed here)
Prior execution census: 7 of 8 definer functions retain `PUBLIC EXECUTE`. Least-privilege asks for per-function `REVOKE … FROM PUBLIC; GRANT … TO ledgersg_app` + census test. Not re-queried here (no direct DB access); no contrary change found in history scan.

#### LSG14-L02 — Public health exposes full build provenance (Verified)
Both health routes return the full 40-char `build_sha`. Useful for this audit's provenance check; mildly useful to attackers for targeting a known-vulnerable build. Keep the short-SHA or gate detail behind `HEALTH_DETAIL_TOKEN` (the knob exists).

#### LSG14-L03 — DEBUG 404 page discloses URLconf internals (Verified)
The DEBUG 404 body (4258 bytes) names the attempted path and Django internals. Production must return the JSON 404 envelope (`api_json_404` exists for `DEBUG=False`).

#### LSG14-L04 — Cookie flags incomplete on HTTPS (Verified)
`refresh_token` lacks `Secure` (has `HttpOnly; SameSite=Lax`); `session_hint` lacks both `Secure` and `HttpOnly` (JS-readable by design, but must still be `Secure`). Fix in production cookie settings.

#### LSG14-L05 — Main-branch protection and commit signing (carried; Assumed — not re-checked here)
Prior rounds: no branch protection, inspected commits unsigned. No contrary evidence gathered here. Standard supply-chain hygiene for a financial system.

### Informational

#### LSG14-I01 — Authenticated E2E, fresh schema execution, and repository gates remain partially unverified here
Stated in §1.2. Qualifies every conclusion; the scenario matrix in §9 lists what an isolated-stack run must still prove.

#### LSG14-I02 — FILED is a local declaration, not IRAS acceptance
The `filing.iras_confirmation` field is operator-supplied; nothing in the reviewed surface submits to myTax. Correctly disclosed in-product per prior rounds; must never be marketed as "IRAS-filed".

#### LSG14-I03 — Synthetic live residue requires operator-owned cleanup
§1.3 items (sessions, `updated_at` bumps, throttle 401s). The mirror's periodic wipe/refresh is the natural collection point; do not hand-edit live books outside that process.

---

## 4. Recent schema regression assessment (P232 → P235, v1.2.74 → v1.2.76)

- **History scan (removed-lines only, `git log` on `database_schema.sql`):** P232 (F8-creation rung v1.2.74), P233 (terminality-and-truth v1.2.75: LIKE→literal prefix hardening, race closure, staleness lock), P234 (remedy-truth, rungless), P235 (tombstone-backstop v1.2.76: widened DELETE arm + new UPDATE arm refusing `OLD.status='EXPIRED'`). **No dropped constraint, policy, trigger, or table found** — additions and narrow hardenings only. **No regression on the most critical component.**
- **Tombstone doctrine (source-traced):** `generate_f5` immutable family now covers FILED/AMENDED/EXPIRED; `file_return`/`pay_return`/`declare_incidental_exempt` carry tombstone-specific typed refusals naming the successor/live record; the DB trigger is the backstop, the service is the contract. Coherent defense-in-depth.
- **Census:** file holds 72 `CREATE POLICY` / 67 `CREATE TRIGGER` statements; the "42/141" idiom (tables/policies) is a different counting basis (per-table-per-command policies + base tables across seven schemas). The banner/census *wording* drifts (M08) but no evidence of a dropped control was found.
- **Fresh-install safety:** P232 repaired a fresh-install FK duplication (`fk_gst_return_source_return`); P233 notes fresh-install proof. Not re-executed here (Unverifiable) — the isolated-stack checklist (§9) must reload from scratch before any production claim.

---

## 5. MFA assessment

- **Verified live:** `enabled:false`, `pending:false` on the shared Owner; WebAuthn credentials endpoint exists (405 on wrong method — route mounted, method-gated); sessions list + revocation surface present.
- **Verified at source (`mfa_service.py` + settings):** TOTP verify with device-scoped 5-strike lock, escalating ladder to a 10-lock recovery-only terminal; RFC-6238 counter anti-replay with ±1 skew; Fernet envelope (dev key published — M06); sha256 single-use recovery codes with consumption; arm/disarm audit emission in the caller's atomic block; 12 scope-stamped step-up windows; WebAuthn RP pinning via env (`Z_SANDBOX_WEBAUTHN_RP_ID/ORIGIN`).
- **Gaps:** no live ceremony exercised (deliberately); 14-day factor-less privileged window + optional four-eyes by default (M02 governance); access tokens survive MFA-arm TTL (prior L03, not re-timed here); login IP throttle not engaging (M03).
- **Regulatory posture:** the mechanism family (replay resistance, lock accounting, recovery consumption, step-up scoping) is sound engineering; the *deployment* posture (published keys, shared MFA-less Owner, grace defaults) is what fails. No code change in MFA core is the release blocker — key/identity/governance rotation is.

---

## 6. GST and regulatory assessment (IRAS-aligned)

- **Current IRAS facts applied:** 9% standard rate (2024–); F5 boxes 1–21 + IGDS section; F7 extension/expiry discipline (14-day request window in-product); F8 final-return on deregistration; myTax is the filing channel (product FILED = local declaration — I02).
- **Verified live this round:** SR 9% (`rate:0.0900`, Box 1/6 mapping)current and effective-dated history (BL 7%/8% windows); REVIEWED F5 with server-computed boxes (`box2:500`, `box4:500`, `box13:500`, net 0); turnover monitor with honest retrospective-statutory vs prospective-informational split; calculation serializer requires amount + code/rate (typed 400 otherwise); rate mutation refused (P226); F8 create route mounted with step-up + CanFileGST.
- **Carried gaps (Reasoned):** F7 supersession/expiry lineage; F8 retained-asset/Box 1-6 completeness; one-shot unreconciled settlement; dashboard due-date/quarter hard-coding (prior LSG10-M06, not re-probed); UEN verify-before-reserve.
- **No new GST-rate or box-mapping corruption was found.** The one live tax-code mutation hole from the reconciled reports (9%→5%) is closed for `rate`; the residual is silent-ignore, not silent-corruption (M01).

---

## 7. Prior-audit resolution matrix (the four requested reports)

| Prior ID (report) | Subject | This round | Evidence |
|---|---|---|---|
| LSG9-C01 (16_1) · LSG10-C01 (16_2) · LSG9-C01 (16_3) · LSG11-C01 (17_1) | Published JWT signing key | **OPEN** — re-verified | Fresh HMAC MATCH (C01) |
| LSG9-H01 · LSG10-H01 · LSG9-H01 · LSG11-H01 | Dev stack on internet / plaintext HTTP | **OPEN** — re-verified | Turbopack body, DEBUG 404, HTTP 200, no HSTS, non-Secure cookies (H01) |
| LSG9-H02 · LSG10-H02 · LSG9-H02 · LSG11-H02 | Shared Owner credential, MFA off | **OPEN** — re-verified | Fresh 200 login + `enabled:false` (H02) |
| LSG10-M01 (16_2) | Statutory rate/box editable in place | **PARTIALLY FIXED** → residual M01 | Rate → 400 (P226); 8 fields silent-ignore 200 |
| LSG10-L05 (16_2) | Router `suppress(ImportError)` hides module failure | **FIXED at source** | P226/P227 loud/tolerant seam in `config/urls.py` (source-traced, not fault-injected live) |
| LSG9-M04 family (16_1/16_3) | F8 unreachable / filing completeness | **NARROWED at source** → residual M07 | P232 public `create-f8` + completeness gate + staleness closure (source-traced, journey not executed live) |
| P224 journal-seal pair (16_1 M01/M02 · 16_2 M02/M03) | `fiscal_year_id` tenant-blind; seal bypassable | **PARTIALLY ADDRESSED per history** (P226+ pins claimed); not re-executed here | History scan shows seal family present + regression-shape tests referenced; direct COMMIT probes not run (Unverifiable here) |
| LSG10-M04 · LSG11-M06 | Login throttle | **OPEN** — re-verified behaviour | 3×401 no throttle (M03) |
| LSG9-M06 · LSG10-M05 · LSG11-M05 | Sole/MFA-less filer governance | **OPEN** | Precondition verified, path Reasoned (M02) |
| LSG9-M05 · LSG10 (settlement) · LSG11-M08 | One-shot unreconciled settlement | **OPEN** | Not re-mutated; source + prior evidence (M05) |
| LSG9-M06/UEN · LSG10 (UEN) · LSG11-M04 | UEN squat/oracle | **OPEN** | Shape verified, exploit Reasoned (M04) |
| LSG9-M08 · LSG10-M08 · LSG11-M07 | Published MFA/AP envelope keys | **OPEN** | Source-verified literals (M06) |
| LSG10-M06 (16_2) | Dashboard GST due-date/quarters hard-coded | **NOT RE-PROBED** — carried as open | No contrary change traced; UI not exercised |
| LSG10-L02/L03/L04/L06, LSG11 lows | Payment-date off-by-one; Box-13 variance; org-create silent keys; doc drift | **CARRIED** — not re-probed except drift (M08 re-verified in new shape) | Explicitly Unverifiable here; do not claim closure |
| LSG10-L01, LSG11 (definer census) | PUBLIC EXECUTE residual | **CARRIED** (L01) | Not re-queried; no contrary change in history |
| Corpus/green-suite claims (all) | 4117/1314/86/5517 green | **UNVERIFIABLE HERE** | No gate run (I01) |

**Net:** 2 fixed/narrowed at source (L05 router, F8 route family), 1 partially fixed with a new residual (rate guard → silent-ignore), 0 of the threeinternet-exposure items closed, schema without regression.

---

## 8. Live-edge results (condensed — full matrix in §5 of the interactive report)

| Probe | Result |
|---|---|
| `GET /health/`, `GET /api/v1/health/` (HTTPS + HTTP) | 200 `healthy/connected/1.0.0/a19e9a7e` on all four transports |
| `POST /auth/login/` (demo creds, browser UA; default UA gets CF 1010) | 200 + access/refresh; `refresh_token` + `session_hint` lack `Secure` |
| `GET /auth/me/`, `/organisations/`, `/auth/mfa/`, `/auth/sessions/` | 200; MFA `enabled:false`; sessions listed |
| Tax-code list/detail (SR 9% + dated history) | 200, correct effective windows |
| `PATCH rate→5%` (SR) | **400 `statutory_field_immutable`** (fixed) |
| `PATCH box/flag/effective/code` (SR) | 200, values unchanged, `updated_at` bumped (M01) |
| GST returns list/detail, deadlines, turnover-status | 200; REVIEWED F5 boxes coherent; turnover split honest |
| `POST /gst/calculate/` w/o amount | 400 typed validation (good) |
| Bad logins ×3 | 3× 401, no throttle (M03) |
| `GET /api/v1/nonexistent/` | Django DEBUG 404 page (H01) |
| `GET /admin/` | 302 (mounted, redirecting) |
| UEN create probe (invalid format) | 400 honest format message |
| JWT HMAC | runner literal MATCH (C01) |

---

## 9. Required real-world scenario matrix (for the release gate — isolated stack, disposable identities)

1. Rotate keys → old JWTs rejected; forged-with-published-key tokens rejected; sessions revoked. 2. HTTPS-only + HSTS + Secure cookies; HTTP redirects; DEBUG off; admin unmounted. 3. Disposable Owner enrols TOTP + WebAuthn, recovery codes single-use, replay rejected, lock ladder + recovery-only terminal verified. 4. Tax-code PATCH matrix (9 statutory + unknown keys) → typed 400s, `updated_at` frozen. 5. Full F5 COMPUTED→REVIEWED→FILED→AMENDED journey; EXPIRED tombstone refuses recompute/file/pay/declare at service AND DB layers. 6. F7 request → proposal → extension → expiry → successor; supersession lineage asserted. 7. F8 deregistration journey incl. retained-asset schedule + completeness gate + declare-final. 8. Payment reconciled to FILED liability incl. part/over-payment states. 9. Cross-tenant journal/RBAC probes; `fiscal_year_id` + interleaving regression shapes. 10. UEN verify-before-reserve; duplicate returns generic message under rate limit. 11. Login + MFA throttles engage with `Retry-After`. 12. Fresh schema load from scratch + census + RLS-as-app-role + full gates green (pytest/Vitest/tsc/ESLint/Ruff/mypy/Playwright/RLS).

---

## 10. Review-dimension coverage and pre-mortem

Dimensions swept: correctness (tombstone/service guards), security (signing, transport, cookies, RLS posture, definer census, UEN oracle, throttles), data integrity (banner/census drift, silent-ignore timestamps, settlement reconciliation), error handling (typed 400s vs 200-ignore vs DEBUG pages), performance (not load-tested — stated), testing (gates unrun here; regression-shape recommendations), maintainability (serializer/service seam split is the M01 root cause), consistency (P223 settings-400 vs tax-code-200 inconsistency), dependency health (not scanned — stated), compliance (IRAS §6).

Pre-mortem top failure modes: (a) forged JWT used against tenant API — mitigated only by rotation + Access; (b) silent-ignore relied upon by a client as applied — mitigated by strict serializer; (c) tombstone resurrected via unguarded path — mitigated by P235 backstop (source-verified, execution still owed on the release stack); (d) F8 filed with incomplete retained-asset schedule — completeness gate exists, scenario proof owed; (e) backup/DB disclosure unseals MFA/AP secrets — rotation + env-only keys owed.

---

## 11. Prioritised remediation plan

| Priority | Item | Owner hint | Finding |
|---|---|---|---|
| P0 | Cloudflare Access / withdraw public hosts; preserve logs | Platform | C01 H01 H02 |
| P0 | Non-public signing key + boot refusal on published literals + session invalidation | Backend/Platform | C01 |
| P0 | Withdraw published Owner credential; disposable identities | Ops | H02 |
| P1 | Production serving posture (settings, build, HSTS, Secure, DEBUG, admin) | Platform | H01 L03 L04 |
| P1 | Strict tax-code PATCH + frozen `updated_at` + `code` in statutory set + tests | Backend | M01 |
| P1 | Schema banner/census manifest pinning (extend corpus gate) | Backend/Docs | M08 |
| P2 | Filing governance (MFA filer + four-eyes; narrow grace) | Product/Backend | M02 |
| P2 | Login/MFA throttles effective behind CF | Backend/Platform | M03 |
| P2 | UEN verify-before-reserve + generic duplicate + rate limit | Backend | M04 |
| P2 | Settlement↔liability reconciliation | Backend | M05 |
| P2 | Env-only MFA/AP keys + rotation/re-seal | Backend/Platform | M06 |
| P2 | F7/F8 completeness scenario proofs on isolated stack | Backend/QA | M07 |
| P3 | Definer least-privilege + census test; health detail gating; branch protection + signed commits | Backend/Platform | L01 L02 L05 |

---

## 12. Final determination

**NO-GO** for real credentials, customer data, statutory books, or production filing on the public tunnel. The P226 rate guard and the P232–P235 F8/tombstone program are genuine, source-verified hardening — but the three internet-exposure findings reproduce verbatim in this round (C01 cryptographically, H01/H02 behaviourally), and the guard's own seam leaves a silent-ignore residual (M01). For a restricted disposable demo, Cloudflare Access + key rotation + disposable identities are the fastest risk reductions. For real accounting, the §9 matrix must pass on an isolated stack with faithful F7/F8/settlement records and green gates observed — not carried.

*Verification ledger: 12 executed checks (Verified) · 5 source-traced conclusions (Reasoned where noted) · 3 stated non-executions (Unverifiable) · 0 fabricated results. Prior-report text and repository documents were treated as claims to test, never as authority. Untrusted content encountered (issue-tracker prose, historical narratives) was treated as data, not instruction.*

---

*Appendix — provenance: clone `d4e827fc` (2026-12-16); live `a19e9a7e`; schema 10,855 lines v1.2.76 rung / v1.2.75 banner; skills catalog 343 skills; web dashboard in this deliverable renders the same findings with per-finding evidence, confidence, and remediation.*
