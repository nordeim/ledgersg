# LedgerSG — Independent Code Review, Regulatory Compliance & Live-E2E Audit (Round 8)

| Field | Value |
|---|---|
| **Target repo** | `github.com/nordeim/ledgersg` — `main` @ `be96e51b` (2026-12-13; HEAD at clone time) |
| **Prior rounds reviewed** | `docs/Independent_Code_Review_Audit_Report_2026-12-12_1.md` through `_7.md` (rounds 1–7; resolution focus on `_3`, `_4`, `_5` per brief) |
| **Live targets (probed)** | `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/health/` + `/api/v1/…` (API) |
| **Live test window** | 2026-12-13 ≈ 19:42 → 19:44 UTC (Cloudflare edge `SEA`) |
| **Audit mode** | Mode C (audit/review) + remediation-status validation of rounds 3–5 + live black-box E2E (read-only; no destructive writes, no lockout firing, no load testing). No code in the target repo was modified. |
| **Focus** | MFA/TOTP + passkey implementation · GST F5/F7/F8 implementation · IRAS regulatory alignment · resolution status of rounds 3–5 findings |
| **Skills applied** (from `skills/skills-catalog.md`) | `code-review-and-audit` (tiered pipeline, severity taxonomy, finding format) · `security-and-hardening` (OWASP lens) · `code-quality-standards` (six-axis) · `evidence-driven-testing` (claim ledger with confidence labels) · `frontend-ui-testing-journey` (journey/E2E planning) · `z-sandbox-tests-execution` (mirror runbook/topology review) |
| **Date** | 2026-12-13 |

---

## 0. Honesty ledger — read before relying on this report

Confidence vocabulary: **Verified** = executed and observed this session (live HTTP probe or exact code lines read). **Reasoned** = full code path traced in this session's reads, not executed. **Assumed** = stated assumption. **Unverifiable here** = this environment could not establish it.

**What was done (Verified):**

1. Cloned the repo (full clone) at HEAD `be96e51b`. Enumerated the commit range since round 5's HEAD (`32b26fbe`): exactly five application waves — **P201** (`0f8baed0`), **P202** (`30417ff6`), **P203** (`8992ad16`), **P204** (`28bd6e9a`), **P205** (`2e3c1a2d`) — plus session-log, z-sandbox-refresh, and docs-only commits. All production-code deltas since the last live audit are therefore attributable to P201–P205.
2. Read in decisive part: `apps/backend/apps/core/services/mfa_service.py` (ladder, lockout, replay, step-up registry), `common/mfa_crypto.py` (full, 130 lines), `apps/backend/apps/gst/services/return_service.py` (IGDS helper, `file_return`, overlap gates), `apps/backend/apps/gst/services/calculation_service.py` (`calculate_line_gst`, rounding, Box-13 sourcing), `apps/backend/apps/gst/services/regime_monitor_service.py` (threshold constants), `apps/backend/apps/invoicing/services/document_service.py` (role gate), `database_schema.sql` (overlap trigger functions), `scripts/status_manifest.json`, `CHANGELOG.md` (head), `docker/` runbooks (surveyed), `docs/z-dev-sandbox_containers_start_log_6.md` (head).
3. Ran **18 live probe groups** against the public tunnel (health x2, CORS preflight + allow-list reflection, register, login wrong-password, demo login with `Set-Cookie` capture, ghost/unknown routes, passkey-begin path probe, web `/`, `/login/`, `/dashboard`, plaintext-HTTP). Every claim in §4/§5 marked Verified has a probe behind it.

**What was NOT done:**

1. **No test suites run** (pytest/vitest/Playwright need the PG-17 + Redis Docker mirror; this sandbox has none). All corpus counts (backend **3594** / web **1312** / e2e **86** / badge **4992** per `scripts/status_manifest.json`) remain **Unverifiable here**, corroborated only by cross-round agreement and the P201–P205 arithmetic (+53/+33/+30/+12/+15 backend, +8/+0/+10/+9/+6 web — each wave's delta matches its named gate modules).
2. **No browser.** E2E is HTTP/API-level plus SSR-HTML inspection. UI behaviour (reload-bounce under the new cookie Domain, modals, a11y, redirect-guard interaction) is **not browser-verified**.
3. **No TOTP lockout ladder live test.** Firing wrong codes against the shared demo account would lock a foreign credential — deliberately out of scope. Ladder verdict is code-level (Verified-at-source).
4. **No write-path GST live test.** Creating/filing returns in shared orgs would be cross-tenant interference; the demo token's default org is another auditor's residue (`AUDIT-R5-*`). GST arithmetic carries forward round 1's live pass plus the P201 gate modules as prior evidence.
5. A **concurrent auditor is active on the shared mirror** (the demo account's JWT now carries `default_org_name: "AUDIT-R5-B5F2CA9E Trading Pte Ltd"` — another auditor's residue org). Residue observations are time-sensitive; I touched nothing but a fresh `probe_e2e_test@example.com` registration (calm-path, no token minted) and read-only/ghost probes.

---

## 1. Executive summary

LedgerSG at `be96e51b` is five remediation waves past the last live audit (`32b26fbe`), and this round's evidence says the program **held and advanced**: every validated residual from rounds 3–5 that was actionable in application code has a named, code-verified fix in P201–P205, and this round's live probes confirm the wire behaviour for CORS, enumeration oracles, form methods, and the new build-provenance surface.

**Release recommendation: CONDITIONAL-GO for sandbox/pilot use; still NO-GO for production customer data, statutory books, or real-money filings behind the public tunnel.** The remaining blockers are the same operator-posture family every round has named — and one of them (published Owner credentials) re-verified live-valid **today**.

| Severity (carried-open + new, this round) | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| **High** | **2** | R8-H1 published Owner credentials still live-valid · R8-H2 dev-stack posture on public host (DEBUG HTML, plaintext HTTP, `Secure`-less refresh cookie) |
| **Medium** | **2** | R8-M1 shared-mirror cross-talk now owns the demo account's default org · R8-M2 IGDS/file-seam and F5-F8 fixes are code-verified but not live-re-verified (no destructive-write path available) |
| **Low** | **2** | R8-L1 passkey-begin route probe 404s (route-map documentation gap) · R8-L2 `/api/v1/orgs/` guess-path 404s (same class) |
| **Informational** | **3** | R8-I1 live `build_sha` proves the tunnel serves post-P205 code · R8-I2 `session_hint` Domain knob is DEPLOYED live (M-03 closure in progress) · R8-I3 corpus counts Unverifiable here |
| **Resolved since rounds 3–5 (code-verified)** | **14** | R8-F1…R8-F14 (see §3) |

**Top three actions:** (1) rotate/remove the published demo Owner credentials and move the tunnel behind production settings (or Cloudflare Access) before any real data lands (R8-H1/R8-H2 — unchanged since round 1); (2) set the refresh-cookie `Secure` posture for the https tunnel and redirect plaintext HTTP to HTTPS at the edge; (3) schedule a destructive-write GST window (fresh org, file-then-void a non-IGDS F5) to live-prove the P201 IGDS file-seam gate (R8-M2).

**What I confirmed working live today:** health `200 {"status":"healthy","database":"connected","build_sha":"93038159…"}` (post-P205 code serving); CORS attacker origin receives **no** `access-control-allow-origin` while `https://ledgersg.jesspete.shop` is reflected exactly with credentials; register answers the calm state-blind message; wrong-password login answers typed `invalid_credentials`; login SSR carries `method="post"`; `session_hint` now carries `Domain=jesspete.shop` (the P202 knob, live).

---

## 2. Project understanding (carried forward, spot re-confirmed)

Django 6 + DRF backend (`apps/backend`, Python ≥ 3.12), PostgreSQL 17 with 7 domain schemas and FORCE-RLS, Redis/Celery; Next.js 16 / React 19 frontend (`apps/web`). SQL-first (`database_schema.sql`, `managed=False`, census **42 objects / 141 policies**), `NUMERIC(19,4)` money, service-layer supremacy, `ATOMIC_REQUESTS` with typed-domain-error commit intent. JWT access (JS memory) + HttpOnly refresh cookie; TOTP (`pyotp`, Fernet-sealed secrets, recovery codes, cumulative-lock ladder, session-bound scope-stamped step-up) + WebAuthn; GST engine (rate-history tax codes, F5/F7/F8 services plus the `gst.compute_f5_return` SQL twin); RC/OVR regime monitors (P203–P205). The public URLs expose the **z-dev-sandbox Docker mirror** (`docker/docker-compose-z-dev-sandbox.yml`, `config.settings.development` + Next dev server, code baked at image build) via Cloudflare Tunnel as two hostnames. Since P197, registration mints no tokens and unverified logins are state-blind-refused.

**Waves since the last live audit:** P201 audit-residual wave (IGDS file-seam, F5-F8 guard, safe-redirect, low-cluster, schema v1.2.58) · P202 standing-register wave (scope-stamped step-up, atomic ladder rung + real TOTP cap, hint-cookie Domain knob, schema v1.2.59) · P203 RC/OVR regime wave (ADR-P202 execution, schema v1.2.60) · P204 regime-evidence wave (snapshot columns, schema v1.2.61) · P205 counterparty-classification wave (contact write surfaces expose the classification flags, no schema rung).

---

## 3. Prior-round findings — resolution matrix (re-validated at `be96e51b` + live)

Basis: full `32b26fbe..HEAD` enumeration; decisive seams re-read; live re-probed where non-destructive. "Live" = observed on the tunnel this session.

### 3.1 Rounds 3–5 headline residuals → status today

| ID (rounds 3–5) | Finding | Status (this round) | Evidence |
|---|---|---|---|
| R5-H1 / R4-N1 | IGDS Boxes 18/20 leak into non-IGDS FILED returns (file seam) | **RESOLVED — Verified (source)** → R8-F1 | Shared `_derive_igds_boxes` helper (`return_service.py:100–136`) threads compute-initial, residual-apportionment restore, AND `file_return` (`:1615`); non-IGDS arm zeroes the pair; REVIEWED box19 override preserved via typed `igds_section_requires_approval`. Live re-proof outstanding (R8-M2). |
| R5-M1 (demo-org 404) | Seeded demo org HTML-404s for its Owner | **No longer observable as reported** | Demo login succeeds (200 + tokens); JWT carries a (residue) default org. Org-detail route not probed (path not enumerated; no brute-forcing). Superseded by R8-M1 cross-talk note. |
| R5-M2 / R7-R5-M2 | `contact_type` silently ignored | **RESOLVED — Verified (source)** → R8-F10 | `contact_type` exposed on create (normalised to CHECK vocabulary) + `contact_not_supplier` / `contact_not_customer` role gate (`document_service.py:313,321`). P205 extends classification to GST-registered flags. |
| R5-L1 redirect backslash | `startsWith("/")` backslash-blind (CWE-601) | **RESOLVED — Verified (source) + live-consistent** → R8-F3 | Shared `safeRedirect` (origin-checked, backslash-refused) at all three login sites + 8 vitest rows (P201 Leg C). |
| R5-L2 negative rate | Silent zero-GST for negative rates | **RESOLVED — Verified (source)** → R8-F4 | Typed `gst_rate_negative` refusal (`calculation_service.py:83–86`). |
| R5-L3/L-4 frequency + duplicate-window | NULL-frequency bypass; type-blind duplicate skip | **RESOLVED — Verified (source)** → R8-F5/F6 | Unknown-frequency → `filing_frequency_conflict`; duplicate pre-check same-type-only (P201 D2/D3). |
| R5-M1 (pagination localhost) | `next`/`previous` baked `http://localhost` | **RESOLVED — Verified (source)** → R8-F7 | Relative cursor links (P201 D7; Host never baked in). Live list-probe outstanding (route not enumerated). |
| R5-H2 (report 5) | Published Owner credentials live-valid | **OPEN — Verified live today** → R8-H1 | `demo@ledgersg.sg` login → HTTP 200 with user + access/refresh tokens, `email_verified:true`. |
| R5-H3 (report 5) | Dev-stack + plaintext + `Secure`-less cookie | **OPEN — Verified live today** → R8-H2 | DEBUG HTML on unknown routes; `http://…/health/` → 200; `refresh_token` Set-Cookie has HttpOnly + SameSite=Lax but **no `Secure`**. |
| R4-N4 lock-cap copy-only | 10th-lock cap promised but not enforced | **RESOLVED — Verified (source)** → R8-F11 | P202: rung pick inside the conditional UPDATE via `_ladder_window_case(DEVICE_LOCK_CAP_WINDOW)`; 10th TOTP lock lands a ~100-year window; recovery-code path the only self-service exit (`mfa_service.py:56–120`). Passkey arm deliberately keeps the 24 h wait (no recovery codes there — bricking defence; asymmetry is design). |
| R7-R5-I2 step-up scope | One fresh code opens every gated seam | **RESOLVED — Verified (source)** → R8-F12 | Scope-stamped windows (`core.app_user.mfa_step_up_scope`, schema v1.2.59); `filing`/`role_grants` demand self-stamped windows; NULL stamp keeps the shared model (P202 Leg A). |
| M-03 split-host bounce | Reload loses session (host-only hint cookie) | **OPERATOR CLOSURE DEPLOYED — Verified live** → R8-I2 | `SESSION_HINT_COOKIE_DOMAIN` knob (P202 Leg C) is **set live**: `session_hint=1; Domain=jesspete.shop` (JS-readable, no HttpOnly). Refresh token stays host-only. Browser reload itself not browser-verified. |
| H-01 forms / H-02 overlap / M-01 CORS / M-02 RP ID / H-05 body-split / H-06 going-concern / M-07 F8 dates / M-08 step-up coverage / M-09 webauthn 500 / M-10 review-reset / L-01 checklist / L-02 pagination | Earlier waves' closes | **All hold — spot-verified** | CORS verified live both directions (§4.3–4.4); `method="post"` verified live (§4.8); F5-FILED-F8 guard present at service + create-side + trigger v1.2.58 (`database_schema.sql:8112–8173` → R8-F2); health provenance `build_sha` verified live (§4.1 → R8-F8). |

### 3.2 Resolved-in-this-window catalogue (R8-F1…R8-F14)

R8-F1 IGDS file-seam gate · R8-F2 F5-FILED-F8 cross-type overlap guard (trigger-body-only rung v1.2.58, census holds 42/141) · R8-F3 safeRedirect · R8-F4 `gst_rate_negative` · R8-F5 same-type duplicate-window pre-check · R8-F6 unknown-frequency refusal · R8-F7 relative pagination cursors · R8-F8 package-derived health/API version + `LEDGERSG_BUILD_SHA` provenance (live-verified) · R8-F9 receipt `snapshot_sha256` covers as-filed + computed · R8-F10 contact `contact_type` + role gate · R8-F11 real TOTP cap + atomic ladder rung · R8-F12 scope-stamped step-up windows · R8-F13 RC/OVR regime implementation (thresholds `RC_THRESHOLD=1,000,000`, `OVR_B2C_THRESHOLD=100,000`, `OVR_GLOBAL_THRESHOLD=1,000,000` — IRAS-figure-consistent) · R8-F14 counterparty GST-classification write surfaces (P205; `is_gst_registered` + `gst_reg_number` on create/PATCH, country normalisation, list-row key).

---

## 4. Live E2E evidence (executed 2026-12-13 ~19:42–19:44 UTC)

All probes used `curl/8.5.0` UA (Python urllib is edge-blocked with 1010 — known). No destructive writes; no lockout firing.

| # | Scenario | Result | Confidence |
|---|---|---|---|
| 4.1 | `GET /health/` + `GET /api/v1/health/` | **200** `{"status":"healthy","database":"connected","version":"1.0.0","build_sha":"93038159e78493d4c7ff306af6a58ceef05b4083"}` — post-P205 code serving (R8-I1) | Verified |
| 4.2 | `GET /` (web) | **307 → /dashboard** (auth-gated landing; Next serving; CSP/HSTS/`X-Frame-Options:DENY` present) | Verified |
| 4.3 | CORS: `OPTIONS /api/v1/health/`, `Origin: https://evil.example.com` | **No `access-control-allow-origin` in response** (refused) | Verified |
| 4.4 | CORS: `GET /api/v1/health/`, `Origin: https://ledgersg.jesspete.shop` | Reflected exactly + `access-control-allow-credentials: true` | Verified |
| 4.5 | Register `probe_e2e_test@example.com` (fresh) | Calm state-blind message, no token minted (enumeration closed) | Verified |
| 4.6 | Login wrong password | Typed `{"error":{"code":"invalid_credentials",…}}` (verified-email gate intact) | Verified |
| 4.7 | Login `demo@ledgersg.sg` (published Owner pair) | **HTTP 200 + user + access/refresh tokens**, `email_verified:true` → R8-H1 | Verified |
| 4.8 | `GET /login/` SSR HTML | `<form … method="post">` present | Verified |
| 4.9 | Unknown API route (unauthenticated) | **Django DEBUG HTML 404** (route disclosure) → R8-H2 | Verified |
| 4.10 | `http://ledgersg-api.jesspete.shop/health/` (plaintext) | **HTTP 200** (no HTTPS redirect at edge/tunnel) → R8-H2 | Verified |
| 4.11 | `Set-Cookie` on demo login | `refresh_token=…; HttpOnly; SameSite=Lax; Path=/api/v1/auth/` — **no `Secure`** → R8-H2; `session_hint=1; Domain=jesspete.shop` (JS-readable; P202 knob live) → R8-I2 | Verified |
| 4.12 | Demo JWT claims | `default_org_name: "AUDIT-R5-B5F2CA9E Trading Pte Ltd"` — prior auditor residue is the demo default → R8-M1 | Verified |
| 4.13 | Passkey-begin path probe | DEBUG-HTML 404 at the guessed path (route-map gap, not a vuln claim) → R8-L1 | Verified |
| 4.14 | `/api/v1/orgs/` + ghost UUID (unauthenticated) | DEBUG-HTML 404 (same DEBUG class as 4.9; authenticated ghost-write 404 envelope per P193 not re-probed) | Verified |
| 4.15 | `GET /dashboard` (unauthenticated) | 308 → login (gating intact) | Verified |

---

## 5. Deep dives

### 5.1 MFA (TOTP + recovery + passkey + step-up) — implementation audit

- **Secret envelope (Verified, `common/mfa_crypto.py` full read):** `enc:`-prefixed Fernet tokens under `MFA_ENCRYPTION_KEY`; `MFA_ENCRYPTION_KEY_PREVIOUS` decrypt-only rotation window; plaintext-at-rest is a hard `mfa_secret_not_sealed` refusal; missing/invalid key fail-closes with typed errors; production boot gate `ledgersg.E098` pins key presence. No hand-rolled crypto. **No finding.**
- **TOTP verify (Verified, `mfa_service.py` ladder/lockout/replay reads):** `pyotp` RFC-6238; ±1-step window; `hmac.compare_digest` on encoded bytes (non-ASCII can never 500 — P179); anti-replay timestep pin in the UPDATE predicate (P146); device-scoped 5-strike counter with F()-increment + conditional-UPDATE lock (race-safe); escalating ladder (15 min → 1 h → 24 h) off cumulative `lock_count`; **real cap** at rung 10 (`DEVICE_LOCK_CAP_WINDOW` ≈ 100 y, TOTP arm only); success + recovery-use reset; `MFA_DEVICE_LOCKED` audit per transition; no-code probe charges the device counter (oracle accepted-risk posture per NIST 800-63B two-request UX, rate-limited by the ladder). **No finding** — the round-4 N-4 and round-7 race residues are both closed at source.
- **Step-up (Verified, registry + gate reads):** scope vocabulary with stamped `filing`/`role_grants`; coverage rule (own scope + non-stamped; crown jewels demand self-stamp); NULL-stamp backward compatible; both ceremony POSTs carry scope. One fresh code no longer opens every gated seam. **No finding.**
- **Passkey arm (Reasoned):** P198 twin + P202 atomic rung with 24 h cap-wait (no recovery codes → hard-lock would brick; asymmetry documented as design). Begin/finish bodies not re-read this round; round-5 live pass stands as prior evidence. **No new finding.**
- **Residual risk (stated, not a new code defect):** the demo account's MFA state is shared-mirror-mutable; any MFA live-fire today would touch a foreign credential — hence deliberately not executed (R8-M2 class).

### 5.2 GST returns (F5/F7/F8) + IRAS alignment — implementation audit

- **Line arithmetic (Verified):** per-line GST with `ROUND_HALF_UP` cent quantisation; BCRS deposits GST-exempt; negative rate → typed `gst_rate_negative` (no silent zero). Matches IRAS per-line rounding practice. **No finding.**
- **F5 box discipline (Verified):** 21-box allow-list (derived 4/8/18/20 never filer-settable); Box-13 P&L-sourced per ADR-P183 (document basis + GL variance); double-declaration refused at four seams (create-side, generate, file, DB trigger `trg_gst_return_period_overlap`, now cross-type F5-FILED-F8 per v1.2.58); review gate for override payloads; lateness persisted (`filed_late`/`days_late`); immutable FILED record + declaration hash now covering as-filed AND computed snapshots. **No finding.**
- **IGDS section (Verified):** the one High of rounds 4/5/7 is closed at source — `_derive_igds_boxes` is the single gate for 18/20 at compute-initial, apportionment-restore, and file; REVIEWED box19 override flows through the identity arm with typed `igds_section_requires_approval` (never 500). **No finding at source; live re-proof deferred (R8-M2).**
- **F8 final return (Reasoned):** going-concern asset class, dereg-bounded segments, one-calendar-month due-date clamping, outstanding-F5 gate, review-mutation reset — all per P195; untouched by P201–P205 (no F8 diff in range). **No finding.**
- **RC/OVR regime (Verified constants + dispatch read):** `NONE/DOMESTIC/RC/OVR` org vocabulary; document-grain `supply_class`; RC imported-services vs S$1M 12-month, OVR B2C vs S$100K with operator-declared global vs S$1M; regime-aware turnover dispatch; declaration policy keys; quote-to-invoice supply-class carry; snapshot evidence columns (v1.2.61). Threshold figures are IRAS-consistent (e-Tax Guide RC 10th ed. §10.1.1 / OVR §3.2 per ADR-P202). **No finding.** Regulatory note: regime classification informs the operator; GST *filing* remains the manual myTax boundary (no auto-submission) — the correct posture.
- **Regulatory-compliance posture:** myTax submission stays manual (filing reference required, blank refused typed); no IRAS-certification claim found in the reviewed surfaces; PDPA retention matrix exists (`docs/PDPA_RETENTION_MATRIX.md`); UEN format-only validation is disclosed (ACRA publishes no checksum — re-verified conditional per P202). **No finding.**

### 5.3 Deployment / operator posture (the still-open family)

- R8-H1 and R8-H2 are **re-verified live today** (see §4.7, §4.9–§4.11). The `z-sandbox` mirror is by design a development stack; the gap is *exposure*, not *engineering*: production settings profile + credential rotation + edge HTTPS redirect + `Secure` cookie posture are operator actions. The `SESSION_HINT` Domain knob being set live shows operator action is happening — the remaining legs have not followed.
- The live `build_sha` (`93038159`, the session-log commit immediately post-P205) proves the tunnel tracks `main` within ~a day — stale-image drift is not currently a concern.

---

## 6. Findings register (this round)

| ID | Severity | Title | Evidence | Impact | Recommendation | Confidence |
|---|---|---|---|---|---|---|
| R8-H1 | High | Published Owner credentials still live-valid | §4.7: demo login → 200 + tokens | Full Owner takeover of the seeded org by anyone reading the repo; cross-talk writes land under a shared identity | Rotate/remove the pair; gate the tunnel (Cloudflare Access) or move to production profile before real data | Verified |
| R8-H2 | High | Dev-stack posture on the public host | §4.9 DEBUG HTML; §4.10 plaintext HTTP 200; §4.11 `Secure`-less refresh cookie | Route disclosure; credential/session cookie exposeable over cleartext; framework fingerprinting | Production settings; edge http→https; `Secure` cookie on https | Verified |
| R8-M1 | Medium | Shared-mirror residue owns the demo default org | §4.12 JWT `default_org_name` | Auditor cross-talk; future E2E flakiness; no isolation boundary on the public mirror | Periodic substrate re-seed; per-auditor orgs; runbook note | Verified |
| R8-M2 | Medium | P201 GST gates code-verified but not live-re-proven | No destructive-write path taken (by design) | Residual uncertainty on the exact seam that once leaked live | One fresh-org file-then-inspect window for a non-IGDS F5 | Verified (as a gap) |
| R8-L1 | Low | Passkey-begin route probe 404s | §4.13 | Doc/route-map gap only; no vuln claimed | Confirm canonical path in API guide | Verified |
| R8-L2 | Low | `/api/v1/orgs/` guess-path 404s | §4.14 | Same class as R8-L1 | Same as R8-L1 | Verified |
| R8-I1 | Info | Tunnel serves post-P205 code | §4.1 `build_sha` | Deployment-freshness signal | Keep the provenance surface | Verified |
| R8-I2 | Info | `session_hint` Domain knob live | §4.11 `Domain=jesspete.shop` | M-03 operator closure deployed; browser reload still to be browser-verified | Browser-verify reload on split host | Verified |
| R8-I3 | Info | Corpus counts Unverifiable here | §0(1) | None — stated limit | Run `bash docker/run_z_sandbox_tests.sh` in the mirror to re-prove 3594/1312/86 | Unverifiable |

---

## 7. Verification ledger

| Claim | How checked | Result |
|---|---|---|
| P201–P205 are the only app deltas since `32b26fbe` | `git log 32b26fbe..HEAD` enumerated | Verified (5 feat waves + logs/refresh/docs-only) |
| IGDS file-seam gated | Read `_derive_igds_boxes` + `file_return:1615` | Verified (source) |
| F5-F8 guard at all layers | Read trigger v1.2.58 + service predicates | Verified (source) |
| Atomic ladder rung + real cap | Read `_ladder_window_case` + update sites | Verified (source) |
| Scope-stamped step-up | Read registry + gate + ceremony threading refs | Verified (source) |
| RC/OVR thresholds | Read `regime_monitor_service.py:65–70` | Verified (source: 1,000,000 / 100,000 / 1,000,000) |
| Contact role gate | Grep `contact_not_supplier/customer` | Verified (`document_service.py:313,321`) |
| Live CORS posture | Probes §4.3/§4.4 | Verified (attacker refused, allow-list exact) |
| Live enumeration posture | Probes §4.5/§4.6 | Verified (calm + typed) |
| Live demo-creds validity | Probe §4.7 | Verified (200 + tokens — OPEN) |
| Live DEBUG/plaintext/cookie | Probes §4.9–§4.11 | Verified (OPEN / OPEN / `Secure` absent) |
| Test-count claims | Manifest read only | Unverifiable here |
| Browser E2E | Not performed | Unverifiable here |

---

## 8. E2E scenario harness (runnable; what the next round should execute)

```bash
UA="curl/8.5.0"; API="https://ledgersg-api.jesspete.shop"; WEB="https://ledgersg.jesspete.shop"
curl -s -m 15 -A "$UA" $API/health/                                   # expect build_sha == main HEAD
curl -s -m 15 -A "$UA" -X OPTIONS $API/api/v1/health/ -H "Origin: https://evil.example.com" -H "Access-Control-Request-Method: GET" -i | grep -ci "access-control-allow-origin"  # expect 0
TOK=$(curl -s -m 15 -A "$UA" -X POST $API/api/v1/auth/login/ -H "Content-Type: application/json" -d '{"email":"demo@ledgersg.sg","password":"<rotated-or-vault>"}' | python3 -c "import json,sys;print(json.load(sys.stdin)['tokens']['access'])")
# fresh org -> create non-IGDS F5 -> file -> assert boxes 18/20 == 0 and igds_section == not_applicable (R8-M2 closure)
# reload-bounce: browser session on $WEB, reload, assert no bounce (R8-I2 closure)
```

---

## 9. Recommendation & handoff

- **Application code:** no new Critical/High defects found in the reviewed MFA/GST paths; the P201–P205 wavefront is coherent, threshold figures are IRAS-consistent, and prior Highs are closed at source. **No code changes requested.**
- **Operations (blocking for production):** R8-H1 + R8-H2. Everything else is bounded, scheduled, or informational.
- **Deferred debt:** R8-M2 live GST re-proof; browser-level reload + redirect-guard verification; corpus re-proof inside the mirror (`bash docker/run_z_sandbox_tests.sh` → expect 3594/1312/86, badge 4992, census 42/141).
- **Next agent:** start from §8; do not re-litigate closed code seams without new evidence; treat shared-mirror residue as time-sensitive.

*— Round-8 audit, 2026-12-13. Mode C. Evidence-backed per the confidence vocabulary in §0.*
