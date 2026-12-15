# LedgerSG — Independent Code Review, Schema/MFA/GST Regression Audit, Prior-Report Reconciliation & Live Real-World E2E (Round 12)

| Field | Value |
|---|---|
| Report date | 2026-12-16 (SGT) — executed 2026-12-15 21:43 → 22:10 UTC |
| Mode | C — audit/review with live validation. **No LedgerSG source, schema, test or committed file was changed.** |
| Repository | `https://github.com/nordeim/ledgersg`, `main` @ `9ad7792b` (1,221 commits) |
| Schema reviewed | `apps/backend/database_schema.sql` **v1.2.68**, 10,022 lines (P221 → P224 rungs) |
| Live build under test | Both health routes → `build_sha aca8740242c04bbbfe5bf94cf53048ff412842ce` (**Verified**: `git diff --name-only aca87402 HEAD` lists only `docker/*` and `docs/*` files — no application or schema file — so source at `HEAD` applies to the live build) |
| Live targets | `https://ledgersg.jesspete.shop/` (web), `https://ledgersg-api.jesspete.shop/` (API) |
| Prior reports reconciled | `docs/Independent_Code_Review_Audit_Report_2026-12-15_{1,3,4,5,6}.md` (the newer `2026-12-16_1` report was also read, to avoid duplicating its content blindly) |
| Skills applied | `code-review-and-audit` (tiered method), `security-and-hardening` (OWASP lens), `verification-and-review-protocol` (no un-run claim of success), `webapp-testing-journey` / `e2e-testing-lessons` (plan → execute → inspect → evidence). Directory presence confirmed in `skills/`; the audit followed their structure, I did not execute any tooling they bundle. |
| Release verdict | **NO-GO** for real credentials, customer data, statutory books or production filing on the public tunnel. |

> Engineering review — not legal advice, IRAS certification or a penetration test. Confidence labels: **Verified** (executed/observed in this review), **Reasoned** (inferred from code, not executed), **Assumed**, **Unverifiable**. No password, token, TOTP seed or cookie value is reproduced. Prior reports' text and repository documents were treated as *claims to test*, never as authority.

---

## 0. Executive decision

LedgerSG's accounting core is, on the evidence I could execute, **well engineered**: exact decimal line arithmetic, balanced double-entry, fail-closed row-level security on every tenant table, journal immutability triggers, GST-locked filed periods, IRAS-aligned tax-invoice rules, historical tax-code effectivity, typed validation errors, and tenant-isolated 403/404 behaviour. The recent schema work (P221–P224) did **not** regress any control I could test: I loaded the v1.2.68 schema from scratch (0 SQL errors), and the four P224 cross-tenant probes are refused as designed.

The release position is still **NO-GO**, for reasons that are *live today*:

1. **The public API signs JWTs with a key that is published in the repository.** I confirmed this cryptographically against a token the live API issued to me (§3, LSG10-C01).
2. **The public host is a development mirror** (Next dev/Turbopack HMR, Django `DEBUG=True` with URLconf disclosure, public `/admin/`, plaintext HTTP API, non-`Secure` refresh cookie, ineffective login IP throttle).
3. **The shared Owner credential is live, MFA-less, and can file a GST return alone with an arbitrary reference.**
4. **Two new schema-level findings in the P224 rung** (a tenant-blind `fiscal_year_id`; a transaction-start "seal" that can be bypassed) — both reproduced by execution.
5. **New functional/compliance findings from live E2E:** the statutory SR rate and F5 box mapping can be edited in place (9 % → 5 %, box 1 → 3 accepted), and the dashboard hard-codes a 30th-of-month GST due date and calendar quarters for every organisation.

### 0.1 Findings by severity (this round, deduplicated by root cause)

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | LSG10-C01 |
| High | 2 | LSG10-H01, LSG10-H02 |
| Medium | 8 | LSG10-M01 … LSG10-M08 |
| Low | 6 | LSG10-L01 … LSG10-L06 |
| Informational | 4 | LSG10-I01 … LSG10-I04 |
| **Total** | **21** | Ordered by severity in §3 |

### 0.2 Immediate actions (ordered)

1. Put both hostnames behind Cloudflare Access (or take them down) **before anything else**; the repo's own `docker/readme_cloudflare_tunnel_config.md` already documents the Access procedure.
2. Replace the effective `SECRET_KEY`/JWT signing key with a non-repository secret, remove the runner's literal fallback, and make the stack refuse to boot when the key matches any published literal. Invalidate all sessions.
3. Rotate/withdraw the published Owner credential; use disposable reviewer identities.
4. Stop serving `config.settings.development` / `next dev` on a public hostname; use production settings (HTTPS-only, `Secure` cookies, `DEBUG=False`, admin unmounted).
5. Make statutory tax-code fields (rate, effective window, F5 box mapping, `is_gst_charged`) immutable through the tenant API; change rates only by adding a new effective-dated row.
6. Add the two P224 regression shapes in §4.3 and a composite `(fiscal_year_id, org_id)` key before calling the journal rung closed.

---

## 1. Verification and honesty ledger

### 1.1 What I actually did

| # | Activity | Method | Result | Confidence |
|---|---|---|---|---|
| 1 | Cloned repo, read heads/outlines of `AGENTS.md`, `PAD`, `docs/DEPLOYMENT.md`, `README.md`, API guide, `docker/*` | `git clone`; section outlines + targeted greps (the documents are 0.1–0.5 MB each and mostly historical narrative) | Architecture, SQL-first/RLS/service-layer doctrine, tunnel topology understood | Verified as **section-based**, not line-by-line, review |
| 2 | Live health + headers | `curl` ×3 | `healthy`, `database=connected`, build SHA `aca87402…`; plain-HTTP also answers 200 | Verified |
| 3 | JWT key check | Offline HMAC-SHA256 of **my own** login token against three repository literals | Runner fallback key **matches** (§3 C01) | Verified |
| 4 | Live authenticated E2E (≈45 API scenarios, §5) | Python harness, one scratch org | See §5 | Verified |
| 5 | **Fresh schema execution** | Loaded `database_schema.sql` into a scratch PostgreSQL **15.19** database (copy with the `>= 160000` version gate relaxed to `150000`; original untouched). 41 base tables, 141 RLS policies, 67 triggers, 37/37 RLS tables `FORCE`d, 0 load errors | Loads cleanly | Verified on PG15; PG16/17 behaviour **Reasoned** |
| 6 | P224 probes with real COMMITs, 3 concurrent sessions | Node `pg` harness | 4 controls refused; 4 new probes accepted (§4.3) | Verified (as superuser — constraints/triggers apply regardless; RLS probed separately as `ledgersg_app`) |
| 7 | RLS / immutability as `ledgersg_app` | `psql` | No org context → 0 rows; line `UPDATE`/`DELETE` raise | Verified |
| 8 | Schema history regression scan | `git show` of the 14 most recent schema commits, removed lines only | No dropped constraint/policy/trigger found (§4.1) | Verified for removed lines |
| 9 | Source review: MFA, GST return/dashboard, tax-code service, settings, URL mounting | Targeted reads | §3–§6 | Verified at source |

### 1.2 What I could **not** do

* **Repository test suites** (pytest 3,879 / Vitest 1,314 / Playwright 86) were **not run** — they need the Docker stack (PG 17 + Redis); this sandbox has neither. Every "suite green" statement in the repo is therefore *Unverifiable here*.
* **No browser UI E2E** (no Chromium). Web evidence is limited to HTTP-level probes of `ledgersg.jesspete.shop`.
* **MFA lifecycle was not exercised live.** Arming TOTP on the shared account would have locked out the owner (a previous audit did exactly this — `2026-12-15_3` §0.1). MFA conclusions are from source and from the unenrolled-state behaviour.
* **F7 and F8 return types were not executed**; their status below is from source and from the prior reports.
* **I did not forge or replay any token.** The key match proves *capability*; actual exploitability depends on server-side session (`sid`) checks I did not probe (Reasoned).
* Cross-**user** tenant isolation was not tested (needs a second verified user; registration email is not readable). Cross-**org** (same user) and random-org isolation were tested.
* PostgreSQL 15 vs the required 16+ (§1.1 #5) is a deviation; all P224 results are version-independent DDL/trigger behaviour, but I do not claim a PG16 run.

### 1.3 Residue left on the live mirror (all labelled)

| Residue | Detail |
|---|---|
| Scratch org `ZZ-AUDIT-R12-1797371162` | id `b5b22709-c826-4d5c-82b3-cbce90daa963`, owned by the demo user: 2 contacts (one with an HTML-payload name), 5 numbered invoices (INV-00001…00005; some voided) plus draft invoices, one Q3-2026 F5 that I filed → paid → set to AMENDED, one Q4 F5 at REVIEWED, one org-copy SR tax code edited then **restored** to 9 % / box 1. |
| Logins | ≈ 14 successful demo logins; **36** failed logins against nonexistent identity `rl-probe-r12@example.test` (rate-limit probe). |
| `Ledger Demo Pte Ltd` (the seeded org) | **Read-only** — never written. |
| MFA | Never armed. `GET` shows the demo user still password-only. |

---

## 2. Architecture and trust boundaries (as verified)

```
Browser ─HTTPS─▶ Cloudflare Tunnel ─▶ Next.js (npx next dev :3000)      [web  – DEV server]
                                  └▶ Django (config.settings.development :8000) ─▶ PostgreSQL / Redis
Docs claim: SQL-first schema; managed=False models; ledgersg_app role; FORCE RLS on tenant tables;
            SET LOCAL app.current_org_id per request; JWT access in memory + HttpOnly refresh cookie.
```

* `docker/docker-compose-z-dev-sandbox.yml` states its own purpose as **"TEST MIRRORING, not serving"** (loopback-bound by default; `DJANGO_SETTINGS_MODULE: config.settings.development`; `npx next dev`). The tunnel makes this mirror internet-reachable — the central deployment fact behind C01/H01/H02.
* Trust model per the repo: the application role is trusted; RLS defends against *application query bugs*, not a compromised app role (documented, and acceptable).
* **Key-chain (Verified source + live):** `base.py:28` reads `SECRET_KEY` from env; `base.py:350` binds `SIMPLE_JWT["SIGNING_KEY"] = SECRET_KEY` **at base import**; `development.py:30` then rebinds the module-level `SECRET_KEY` to a literal — *after* the JWT key was captured. The live token matches the **runner** fallback (`docker/run_z_sandbox_tests.sh:62`), i.e. the env value injected by `docker-compose` from `Z_SANDBOX_SECRET_KEY`, which the runner defaults to a committed literal.

---

## 3. Findings — ordered by severity

### Critical

#### LSG10-C01 — Live JWTs are signed with a repository-published key
* **Location:** `docker/run_z_sandbox_tests.sh:62` (default literal), `docker/docker-compose-z-dev-sandbox.yml:30`, `apps/backend/config/settings/base.py:350`, `development.py:30`.
* **Evidence (Verified):** Login returned an HS256 token (claims `user_id, sid, jti, default_org_id, exp, iat`, 3600 s TTL). Recomputing `HMAC-SHA256(header.payload)` with the three repository literals: `dev_literal` → no match; `testing` → no match; **`runner_fallback` → MATCH**.
* **Impact:** anyone who reads the public repository can compute valid signatures. Whether a forged token is *accepted* also depends on server-side `sid` session validation, which I deliberately did not test (**Reasoned**: high likelihood; prior reviewers (`15_1`, `15_3`, `15_4`) reported cryptographic confirmation against issued tokens; this review re-confirms the key-match on a fresh token).
* **Recommendation:** (1) no default for the secret in any script — fail if unset; (2) in `development.py`, stop overwriting a value that has already been consumed by `SIMPLE_JWT` — read `SIGNING_KEY` lazily or set both from one variable; (3) add a startup assertion rejecting any value found in a published-literals list, in **every** settings profile (production already has `_KNOWN_DEFAULT_KEYS`; `development`/`service` do not cover the runner's literal); (4) rotate and revoke sessions.
* **Confidence:** Verified (key match); Reasoned (forgery acceptance).

### High

#### LSG10-H01 — Internet-facing development serving, DEBUG, public admin, plaintext HTTP
Evidence (all **Verified**, 2026-12-15 21:43–22:08 UTC):
* Web HTML contains `[turbopack]_browser_dev_hmr-client`, `next-devtools`, five `.next/dev` paths; web CSP `script-src 'self' 'unsafe-eval' 'unsafe-inline'`.
* API `GET /nope` returns Django's debug 404 containing `DEBUG = True` / "Using the URLconf" (route map disclosure). `GET /admin/login/` → **200** (admin publicly mounted). `/__debug__/` → 404 (toolbar off).
* `http://ledgersg-api…/health/` → **200** (no HTTPS redirect). API CSP is `-report-only`.
* Refresh cookie: `HttpOnly; SameSite=Lax; Path=/api/v1/auth/; Max-Age=2592000` — **no `Secure`** attribute.
* `OPTIONS` with `Origin: https://attacker.invalid` → no `Access-Control-Allow-*` (the earlier CORS reflection is **fixed**); the real origin is allowed with credentials.
* **Recommendation:** production profiles for both tiers; "Always Use HTTPS" at the edge; unmount `/admin/` or restrict by Access policy; `Secure` cookies.

#### LSG10-H02 — Published shared Owner credential is live; MFA off
* **Evidence (Verified):** `POST /auth/login/` with the credential in the repository's runbooks returned 200; `GET /auth/organisations/` shows an **Owner** role with all 12 permission flags on the seeded org and on a prior audit's scratch org. Any holder can create unlimited organisations (my scratch org took 0.5 s) and — because MFA enrolment needs only the password — can arm MFA and lock the legitimate owner out (reproduced by `15_3`; not re-executed here to avoid repeating the incident).
* **Recommendation:** remove the password from docs/seeds, per-reviewer identities, restricted role, Access gate.

### Medium

#### LSG10-M01 — Statutory GST rate and F5 box mapping are editable in place by a tenant user *(new — Verified live)*
* **Location:** `apps/gst/services/tax_code_service.py:288-314` (`update_tax_code`: `setattr` for any `hasattr` key), view `TaxCodeDetailView.patch` (permission `can_manage_coa` only).
* **Evidence:** on the scratch org's *current* SR row (`is_system:false`): `PATCH {"rate":"0.0500"}` → **200**, rate now 5 % while `description` still reads "Standard-Rated Supply (9%)"; `PATCH {"f5_supply_box":3}` → **200** (SR supplies would be declared as *exempt*, box 3). Out-of-range rates are refused (400). I restored 9 % / box 1.
* **Impact:** a mistaken or malicious edit silently mis-states output tax and F5 boxes for every *new* document (existing lines carry their own stamped rate). The statutory rate (9 % since 1 Jan 2024) is law, not tenant configuration. No step-up, no effective-dating, no audit emphasis on this write (audit emission not verified — Reasoned).
* **Fix:** make `rate`, `effective_from/to`, `f5_*_box`, `is_gst_charged` write-once; rate changes = new row with a new effective window; gate any remaining edit behind `can_file_gst` + step-up; add a regression test patterned on `TaxCodeService.update_tax_code`.

#### LSG10-M02 — P224 leaves `journal.entry.fiscal_year_id` tenant-blind and unreconciled with the period *(Verified by execution)*
* **Location:** `database_schema.sql:1030` (`fiscal_year_id UUID NOT NULL REFERENCES core.fiscal_year(id)` — single-column FK); P224 composite keys cover `fiscal_period_id` only.
* **Evidence:** probe N1 — an org-A entry carrying **org B's** `fiscal_year_id` → **ACCEPTED**; probe N2 — an org-A entry whose year is FY2025 while its period is Jan-2026 → **ACCEPTED**.
* **Impact:** year-keyed reports/closing logic could read or attribute entries to the wrong year/tenant; the P224 header claims the tenancy gap is closed.
* **Fix:** `UNIQUE (id, org_id)` on `core.fiscal_year`, composite FK `(fiscal_year_id, org_id)`, plus a composite `(fiscal_period_id, fiscal_year_id)` FK to `core.fiscal_period(id, fiscal_year_id)` (needs `UNIQUE(id, fiscal_year_id)`).

#### LSG10-M03 — P224 insert "seal" is bypassable by transaction interleaving and by a future `posted_at` *(Verified by execution)*
* **Location:** `journal.seal_line_insert()` (`database_schema.sql` ≈8600): refuses only when `posted_at < pg_stat_activity.xact_start`.
* **Evidence:** N3 sequential later-transaction append → **REFUSED** (design works). **N4** — transaction B starts, transaction A then posts entry E and commits, B then appends a balanced pair to E → **ACCEPTED** (E ends with 4 lines, posted with 2), because `E.posted_at` (= A's start) is *later* than B's start. **N5** — an entry inserted with `posted_at = now()+1 day` stays appendable by later transactions.
* **Impact:** the DB-level immutability doctrine ("append-after-posting refused") does not hold under concurrency; `posted_at` is writable at INSERT by the app role. The balanced appended pair still passes the balance check, so no integrity alarm fires.
* **Fix:** seal on *row creation transaction identity* — e.g. store `xmin`/`txid_current()` in the entry (`posting_txid bigint DEFAULT txid_current()`) and compare to `txid_current()` in the trigger; forbid client-supplied `posted_at` (trigger forces `now()`); add the t0/t1/t2 test to `tests/invariants/test_journal_insert_seal_p224.py`.

#### LSG10-M04 — Login IP rate limit does not engage on the public mirror *(Verified behaviour; cause Reasoned)*
* **Evidence:** `base.py:392` documents `LOGIN_RATELIMIT_IP = "10/minute"`. **36 consecutive** wrong-password logins from one client within ~90 s all returned **401**; none returned 429.
* **Probable cause (Reasoned):** empty `TRUSTED_PROXIES` behind the tunnel (all traffic shares one/Cloudflare address or the key resolves unpredictably) and/or a per-process cache; `production.py:62-71` already warns about exactly this class. Per-account lockout exists in source (not triggered — I used a nonexistent identity so as not to lock the demo user).
* **Fix:** set `TRUSTED_PROXIES`/`RATELIMIT_IP_META_KEY` to `HTTP_CF_CONNECTING_IP` behind Cloudflare, back the limiter with Redis, and add an e2e that asserts a 429 on the 11th attempt.

#### LSG10-M05 — Filing governance: a sole, MFA-less Owner files and amends with no second control *(Verified live)*
* **Evidence:** on a past period (Jul–Sep 2026): `compute → review → file` with an arbitrary `filing_reference` → **FILED** (no maker-checker, no step-up, no proof of IRAS submission); `amend` immediately → **AMENDED**; `pay` with free-text reference → recorded. The GET afterwards returned `filing_reference: null` although one was submitted — the filing reference is not echoed back (inconsistent record; **Reasoned** that it is stored under another field, not verified).
* **Positive:** the engine refuses filing while the period is still open (`first fileable day is 2027-01-01`), refuses refiling (`return_already_filed`), and GST-locks the period.
* **Status vs prior reports:** carried (`LSG7-M06`, `A3-M06`, `LSG-M07`, `LSG8-M05/M07`) — **still open**.

#### LSG10-M06 — Dashboard GST period and due date are hard-coded *(new — Verified live + source)*
* **Location:** `apps/reporting/services/dashboard_service.py:90-111` and `:445-460`.
* **Evidence:** the MONTHLY-frequency seeded demo org shows `current_gst_period = 2026-10-01…2026-12-31`, `filing_due_date = 2027-01-30`, while the return service (`return_service.py:752-811`) correctly derives the *last day of the following month* (a quarterly return created in my scratch org shows `2027-01-31`). The dashboard assumes calendar quarters and day **30** for every organisation.
* **Impact:** wrong due date (Jan 30 vs Jan 31; Jul 30 vs Jul 31; Oct 30 vs Oct 31), wrong period for monthly filers and for staggered quarters (Dec–Feb etc. which P111 supports), wrong "days remaining" and deadline alerts (`:459-470`). Not fatal (it errs early) but it is an IRAS-deadline display defect on the primary screen.
* **Fix:** delegate to `return_service`'s period/due arithmetic (single source of truth); test with MONTHLY + offset-quarterly orgs.

#### LSG10-M07 — Statutory lifecycle redesigns remain open *(carried; Verified where noted)*
F7 successive supersession / 14-day request expiry; F8 filing completeness (retained assets, Box 1/6) and its public creation route; GST payment evidence one-shot and unreconciled (**Verified**: second payment refused; I paid exactly the liability so under/over-payment reconciliation was not exercised); **global `uen VARCHAR(20) UNIQUE`** at `database_schema.sql:175` (**Verified** at source: squatting + existence oracle remain by design). See §6.

#### LSG10-M08 — Public development profile pins MFA/AP envelope keys to published values *(Verified at source)*
`development.py:33-38` sets `AP_ENCRYPTION_KEY` and `MFA_ENCRYPTION_KEY` to base64 literals. Because the live process runs this profile, TOTP seeds and Access-Point secrets sealed on the mirror are decryptable by anyone with a database/backup copy. **Fix:** envelope keys from env, startup refusal on the published values, re-seal on rotation.

### Low

| ID | Finding | Evidence | Fix |
|---|---|---|---|
| LSG10-L01 | **7 of 8 `SECURITY DEFINER` functions keep `PUBLIC EXECUTE`** — `audit.append_event`, `audit.log_change`, `core.claim_webauthn_credential`, `core.list_organisation_ids`, `core.list_overdue_breach_org_ids`, `core.purge_expired_pdpa_tokens`, `gst.list_inflight_transmission_pairs`; only `resolve_enforced_mfa_bindings` is revoked. (Verified by `has_function_privilege('public', …)` on the fresh load.) | executed | `REVOKE EXECUTE … FROM PUBLIC; GRANT … TO ledgersg_app` for each; add a census test. |
| LSG10-L02 | **Payment date off by one day in two read surfaces.** I submitted `payment_date: 2026-12-10`; the nested `payment.paid_at` returns `2026-12-09T16:00:00+00:00` and the "already recorded" error says `2026-12-09`, while top-level `paid_at` is `2026-12-10T00:00:00+08:00`. UTC/SGT mismatch (source stores `datetime.combine(date, time.min)` at `return_service.py:2965`). Verified live. | live | serialise a `DateField`, not a UTC datetime; format messages with the local date. |
| LSG10-L03 | **Box 13 variance false positive:** an approved out-of-scope (`OS`) S$10 supply — legitimately in revenue but not an F5 supply — blocks filing with `box13_variance_review_required` until the REVIEWED transition. Gate works, but common OS revenue makes the review mandatory every period. Verified live. | live | exclude OS from the document-sum basis or label it as a known reconciling item. |
| LSG10-L04 | **Org creation silently ignores unsupported keys:** `gst_filing_frequency: MONTHLY`, `gst_scheme` were accepted (201) and dropped; the org defaulted to QUARTERLY (later F5 creation refused `MONTHLY`). P223 fixed this class for the settings PATCH but not `OrganisationCreateSerializer`. Verified live. | live | reject unknown keys on create (same typed 400) or accept the fields. |
| LSG10-L05 | **Router hides module failures:** `config/urls.py:272-292` wraps each app include in `with suppress(ImportError)`. An import error in `gst` or `invoicing` removes the module's whole API while `/health/` stays green. | source | log at ERROR and fail boot outside tests; add a route-census smoke test. |
| LSG10-L06 | **Current-status drift:** PAD header `schema v1.2.67` vs schema file v1.2.68; "33 tables + 1 view" doctrine vs **41** base tables in the seven schemas on a fresh load (census text says 42 — plausibly including a public-schema table, not checked); `docs` and `AGENTS.md` call the corpus "5,279 passing" which this review cannot confirm. | source + executed | pin the PAD header to the manifest like the README table (P225 did for the README only). |

### Informational
* **LSG10-I01** — Health exposes the full build SHA (useful for provenance, mildly useful to attackers).
* **LSG10-I02** — An HTML payload stored as a contact name is returned verbatim by the API (`<img src=x onerror=…>`); React escapes by default, but the PDF/e-mail/Peppol renderers were not examined — add an output-encoding test per renderer. (Reasoned; UI rendering not exercised.)
* **LSG10-I03** — Access-token TTL is 3600 s on the mirror; arming MFA revokes refresh tokens but existing access tokens survive their TTL (carried `LSG8-L03`; Reasoned).
* **LSG10-I04** — `core.app_user`, `core.currency`, `coa.account_type`, `coa.account_sub_type` have no RLS (the only four): expected for global reference data, but `app_user` holds password hashes and is readable by the app role by design; keep the column-level grants tight.

---

## 4. Schema regression assessment (the most critical component)

### 4.1 History scan — "removed lines only" across the 14 latest schema commits

| Commit | Removed non-comment lines | Assessment |
|---|---|---|
| `4ee78ef8` (P224, v1.2.68) | 0 | purely additive |
| `f0546963` (P223) | `v_org_id := v_src_id;` → replaced by a SELECT with live-row existence check (LSG8-M09) | intended; probe in §4.2 |
| `c20f9ce8` / `ea8dde5f` (P222) | the missing-comma CHECK vocab rows | intended fix |
| `5a7f74ad` | dynamic `EXECUTE format(...)` org lookup replaced | intended; `REMINDER_SENT` still present in a CHECK (verified) |
| `6e4f0aff` | the positional role-seed `INSERT … VALUES` | rewritten; the five system roles still seed (`Owner, Admin, Accountant, Bookkeeper, Viewer`, verified) |
| older (`0f8baed0`, `be1a0feb`, `a8ecd1ec`…) | CHECK/trigger text rewrites | no dropped control found |

### 4.2 Execution evidence on the fresh v1.2.68 load

* **Loads with 0 errors.** `audit.event_log` CHECK vocabulary has no merged word (the P222 comma class is closed).
* **RLS:** 37/37 RLS tables are `FORCE`d; as `ledgersg_app`, no `app.current_org_id` → 0 rows on `journal.entry` and `core.organisation`; with org A set → only org A.
* **Immutability:** `journal.line` UPDATE/DELETE raise ("Journal lines are immutable / cannot be deleted").
* **P224 controls:** T8c (`fk_line_entry_org`), T12 (`fk_line_account_org`), T13 (`fk_entry_fiscal_period_org`) **refused**; T11 sequential append **refused**.
* `audit.append_event`'s P223 live-subject check could not be called as written (my argument signature was wrong; the function takes 13 parameters) — **not verified** here; only the signature was confirmed.

### 4.3 What P224 does **not** establish (new)

| Probe | Result | Finding |
|---|---|---|
| N1 org-A entry with org-B `fiscal_year_id` | accepted | LSG10-M02 |
| N2 year/period mismatch inside one org | accepted | LSG10-M02 |
| N3 sequential append to a posted entry | refused | control OK |
| N4 interleaved transaction appends to a just-committed entry | **accepted** | LSG10-M03 |
| N5 future-dated `posted_at` then later append | **accepted** | LSG10-M03 |

**No-regression statement:** *I found no regression of previously-closed schema controls.* I do **not** certify the journal rung complete (M02, M03), and I did not run the repo's own 3,879-test suite.

---

## 5. Live real-world E2E (scratch organisation, all via the public API)

| # | Scenario | Expected | Observed | Result |
|---|---|---|---|---|
| 1 | Health ×3 (HTTPS, `/api/v1/`, HTTP) | healthy | healthy, SHA `aca87402…`; HTTP also 200 | ✅ / ⚠ H01 |
| 2 | Login demo user | 200 + tokens + HttpOnly refresh | 200; cookie lacks `Secure` | ✅ / ⚠ |
| 3 | `/auth/me`, `/auth/organisations` | profile; 2 orgs, Owner | as expected | ✅ |
| 4 | Demo-org read-only tour (dashboard, documents summary, GST returns, trial balance, settings, members) | consistent | AR 1,417.00 equals TB AR; summary outstanding = AR; credit-note netted | ✅ (A3-M01 **resolved**) |
| 5 | Create org (GST-registered) | 201, seeded CoA (65 accounts) + tax codes | ✅; unsupported keys silently dropped | ✅ / ⚠ L04 |
| 6 | Invoice with SR 9 % / ZR / ES33 / OS lines | GST on SR only | line GST 90.00 on 999.99; total 2,349.99 | ✅ |
| 7 | Pick a **non-current** SR (7 %) tax code (my harness error) | refuse | 400 "not effective on the document date" | ✅ (historical effectivity enforced) |
| 8 | Approve invoice > S$1,000 without customer address | IRAS tax-invoice rule | 400 requires customer address | ✅ |
| 9 | Approve; re-approve | posted once; second refused | INV-00001; 2nd → 400 | ✅ |
| 10 | Trial balance | balanced | Dr 2,349.99 = Cr 2,349.99 | ✅ |
| 11 | Negative qty / 20-digit price / unknown tax code / negative journal amounts / unknown settings key | typed 4xx | 400/400/404/400/400 | ✅ (LSG8-M02, M03 **resolved**) |
| 12 | IGDS on without reference | refuse | 400 evidence required | ✅ (A3-M05 partly resolved) |
| 13 | **PATCH statutory SR rate 9 % → 5 % / box 1 → 3** | refuse | **200 both** | ❌ **M01** |
| 14 | F5 create `MONTHLY` for QUARTERLY org | refuse | 400 `filing_frequency_conflict` | ✅ |
| 15 | F5 (Oct–Dec) compute | box1 999.99, box2 1,000, box3 250, box4 2,249.99, box6 90.00, box13 2,259.99, OS excluded from box4 | **exact match** | ✅ |
| 16 | File with OS revenue present | variance noted | blocked until REVIEWED | ⚠ L03 |
| 17 | File a period that has not ended | refuse | 400 "first fileable day 2027-01-01" | ✅ |
| 18 | Q3 return: compute → review → **file as sole Owner, no MFA, arbitrary ref** | governance control | **FILED**, `filed_late` 46 days (correct arithmetic) | ❌ M05 |
| 19 | Backdated approve / void / manual journal into the filed period | blocked | all three 400 "GST-locked" | ✅ |
| 20 | Re-file | refused | `return_already_filed` | ✅ |
| 21 | Pay return; pay again | one payment | 1st ok; 2nd refused; date displayed −1 day | ✅ / ⚠ L02, M07 |
| 22 | Amend without step-up | step-up if enforced | **AMENDED** (no MFA enrolled → no step-up demanded) | ⚠ M05 |
| 23 | Cross-org doc read with another org's id | 404 | 404 | ✅ |
| 24 | Random org id / no token | 403 / 401 | 403 / 401 | ✅ |
| 25 | CORS from `attacker.invalid` | no ACAO | none | ✅ |
| 26 | Public admin / DEBUG 404 | closed | `/admin/login/` 200; DEBUG page | ❌ H01 |
| 27 | 36 bad logins/90 s from one IP | 429 after 10 | all 401 | ❌ M04 |
| 28 | Dashboard due date | 2027-01-31 | **2027-01-30**, monthly org shown quarterly | ❌ M06 |

Scenario logic scripts were kept under `/tmp/e2e` in the audit sandbox and are not committed; every request used a descriptive `User-Agent` (`LedgerSG-audit-e2e/1.0 (authorised review)`) because the default Python agent is blocked at the edge (Cloudflare 1010).

---

## 6. MFA and GST regulatory assessment

### 6.1 MFA (source review of `mfa_service.py`, 1,090 lines; not exercised live)
* **Strong controls observed:** RFC 6238 verification with `hmac.compare_digest` over encoded bytes; ±window matching; **anti-replay** via persisted `last_used_counter` with a conditional `UPDATE … WHERE last_used_counter < matched` (a losing concurrent verify returns False); recovery-code consumption inside a locked check-then-set; **lockout ladder** 15 min → 60 min → 24 h with a 10th-lock never-clearing cap, computed inside the `UPDATE` (`Case()` on the pre-update `lock_count`) so concurrent wrong codes cannot skip a rung; enrolment serialised per user (`FOR UPDATE` on the `AppUser` row, `uq_totp_device_live` backstop); **password re-auth required** for begin-enrolment and for deactivate, which additionally requires a fresh scoped step-up; per-endpoint rate limits (`MFA_*_RATELIMIT_*`).
* **Residuals:** (a) *enrolment needs only the password* — together with H02 any holder can seize the account (no out-of-band recovery); (b) step-up and MFA are **conditional** — an organisation without MFA (every org in this review) gets none, so filing/amend/role-grants proceed single-factor (M05); (c) envelope keys public in the served profile (M08); (d) `DEVICE_LOCK_CAP` permanently locks after the 10th lock with operator unlock only — safe, but an operational lock-out lever against a known identity; (e) access tokens outlive MFA arming (I03). My grep found 7 distinct literal `scope="…"` strings (8 call-sites) in the views/services; the claimed **12-scope** registry (prior report `16_1`) was **not independently counted** — treat `LSG7-L01`/`LSG-L01` as *not re-verified*.

### 6.2 GST (IRAS alignment)
| Topic | Status |
|---|---|
| F5 Box 1–8, 13 derivation, rounding | **Verified** exact for SR/ZR/ES/OS mix (scenario 15) |
| Tax-invoice rule (customer address when total > S$1,000) | **Verified** enforced |
| Historical rates (7 %, 8 %, 9 %) with effectivity | **Verified** (list + refusal of non-current rate) |
| Filing only after period end; due date = end of following month | **Verified** in the return service; **dashboard disagrees** (M06) |
| Late-filing day count | **Verified** (46 d for 2026-10-31 → 2026-12-16) |
| Filed-period lock for postings/voids | **Verified** (3/3 blocked) |
| One payment per return; future dates refused | **Verified**; reconciliation to liability not exercised |
| F7 supersession chain / 14-day expiry | **Not verified here**; open per `15_1`, `15_6`, `16_1` |
| F8 completeness, creation route, Box 1/6 | **Not verified here**; open per the same reports; routes `declare-final` and `retained-assets/` exist in `gst/urls.py` |
| IGDS | Evidence triple required on enable (**Verified**); DB `CHK` is `NOT VALID` (grandfathered rows, Reasoned) |
| Statutory rate immutability | **Fails** (M01) |

---

## 7. Prior-audit resolution matrix

Legend: ✅ resolved (evidence) · ◐ partially · ❌ open · ⓘ not re-tested.

### 7.1 `2026-12-15_1` (LSG7)
| ID | Subject | Status | Evidence |
|---|---|---|---|
| C01 | JWT signed with published key | ❌ | Verified HMAC match (C01) |
| H01 | Dev tooling/DEBUG/non-Secure cookie on tunnel | ❌ | Verified (H01) |
| H02 | Published Owner password | ❌ | Verified login 200 |
| M01 | F7 supersession/expiry | ❌ⓘ | Not executed; reports `16_1` M03 |
| M02 | F8 retained-asset rules | ❌ⓘ | as above |
| M03 | GST settlement one-shot/unreconciled | ◐ | future-date refusal added; one-shot + no reconciliation remain (Verified) |
| M04 | IGDS evidence-free | ◐ | evidence required (Verified); still self-declared, label `declared` |
| M05 | UEN squatting/oracle | ❌ | global `UNIQUE` still at schema `:175` |
| M06 | Maker-checker / privileged MFA optional | ❌ | Verified live (M05) |
| M07 | Manual-journal guard vs opening equity | ⓘ | not re-tested (`3000` journal not posted); `A3-M02` evidence Reasoned |
| L01 | Only 2 of 12 step-up scopes stamped | ⓘ | not independently counted (§6.1) |
| L02 | `IntegrityError` → "duplicate UEN" mapping | ❌ⓘ | `organisation_service.py:127,436` still catch `IntegrityError`; branch logic unread |
| L03 | Resolver caller-binding / EXECUTE hygiene | ◐ | resolver revoked from PUBLIC; 7 other DEFINER functions are not (L01) |
| L04 | Absolute security wording | ◐ | wording softened; drift remains (L06) |
| I01 | Suites not independently run | ❌ | still unverifiable here |

### 7.2 `2026-12-15_3` (A3)
| ID | Subject | Status | Evidence |
|---|---|---|---|
| C01 | JWT key published | ❌ | Verified |
| H01 | Dev stack public | ❌ | Verified |
| H02 | Owner password + lock-out risk | ❌ | Verified login works; MFA currently **off** (the earlier lock-out was reset by the operator — state: `mfa disabled`, login 200) |
| M01 | Document summary mis-states outstanding/overdue | ✅ | Summary 1,417.00 = AR in TB; credit note netted (Verified, demo org) |
| M02 | Manual-journal guard blocks Share Capital | ⓘ | not retested |
| M03 | Payment evidence one-shot | ◐ | as LSG7-M03 |
| M04 | UEN global uniqueness | ❌ | `:175` |
| M05 | IGDS self-declaration | ◐ | as LSG7-M04 |
| M06 | Sole factor-less Owner files from COMPUTED | ❌ | Verified (M05) — though COMPUTED→REVIEWED→FILED path now needs the review step when a Box 13 variance exists |

### 7.3 `2026-12-15_4` (LSG)
| ID | Subject | Status |
|---|---|---|
| C01 | Compose default key signs JWTs | ❌ Verified |
| H01/H02 | Dev serving; shared Owner | ❌ Verified |
| M01 | F7 successive amendments | ❌ⓘ |
| M02 | F8 not initiable; dereg date unwritable | ◐ — dereg date write validated (P223, Reasoned); creation route not re-verified |
| M03 | F8 files without retained-asset declaration | ❌ⓘ |
| M04 | Payment evidence one-shot | ◐ (as above) |
| M05 | UEN squatting | ❌ |
| M06 | IGDS evidence-free | ◐ |
| M07 | Maker-checker/MFA optional | ❌ Verified |
| M08 | Manual-journal guard vs opening equity | ⓘ |
| M09 | Dev profile fixes MFA/AP envelope keys | ❌ Verified at source (M08) |
| L01 | 2/12 step-up scopes stamped | ⓘ |
| L02 | Resolver trusts argument | ◐ |
| L03 | Operator-unlock audit non-atomic/fail-open | ⓘ not read |
| L04 | `IntegrityError` → duplicate UEN | ❌ⓘ |
| L05 | Security notifications not user-effective on mirror | ⓘ (console e-mail backend in dev profile, Verified at source) |
| L06 | Assurance wording | ◐ |

### 7.4 `2026-12-15_5` (LSG8, first set)
| ID | Subject | Status | Evidence |
|---|---|---|---|
| C01/H01/H02 | key / dev stack / owner | ❌ | Verified |
| M01 | Line/entry tenancy & immutability at DB level | ◐ | **Closed for 3 of 4 probes** (T8c/T12/T13 verified refused; T11 sequential refused) — **but** new bypasses M02/M03 |
| M02 | Negative journal amount → HTTP 500 | ✅ | Live: typed 400 |
| M03 | `gst_dereg_date` unvalidated; unknown settings keys report success | ✅ | Live: unknown key → 400, nothing written |
| M04 | Registered statutory redesigns open | ❌ | as LSG7 M01–M05 |
| M05 | Factor-less Owner files from COMPUTED | ❌ | Verified |
| M06 | "Fail-open" audit emission poisons the transaction | ✅ (Reasoned) | P223 savepoint; schema/gate not executed here |
| L01 | PUBLIC EXECUTE on 7 of 8 DEFINER functions | ❌ | **Verified still true** on v1.2.68 (L01) — the P223 note on this row addresses only the IGDS label |
| L02 | Argument-binding closes accidental, not hostile SQL | ⓘ | |
| L03 | Assurance wording | ◐ | |

### 7.5 `2026-12-15_6` (LSG8, second set)
| ID | Subject | Status | Evidence |
|---|---|---|---|
| C01 | Runner-fallback JWT key | ❌ | **Verified (exact key match)** |
| H01 | Dev serving, plaintext, DEBUG/admin, cookies | ❌ | Verified |
| H02 | Owner credential valid; MFA disabled | ❌ | Verified (login 200; no MFA) |
| M01 | F7 terminal-row reuse | ❌ⓘ | |
| M02 | F8 no creation route | ❌ⓘ | |
| M03 | F8 completeness | ❌ⓘ | |
| M04 | Payment evidence nominal | ◐ | |
| M05 | IGDS evidence-only PATCH invalidation; incomplete CHECK | ◐ | P223 extended rules (commit text); not live-tested for evidence-only writes |
| M06 | UEN | ❌ | |
| M07 | Maker-checker / immediate privileged MFA | ❌ | Verified |
| M08 | Envelope keys | ❌ | Verified at source |
| M09 | `append_event` org-branch existence skipped | ◐ | Source shows P223 rewrite (`SELECT` replaces bare assignment); function not executed by me |
| L01 | `igds_verification` mislabels non-IGDS orgs | ✅ | Live settings read: `igds_approved:false → igds_verification:"none"` |
| L02 | Notifications not effective on mirror | ⓘ | |
| L03 | MFA arming leaves access tokens alive | ❌ (Reasoned) | |
| L04 | README status table stale | ✅ | P225 gate (`tests/security/test_readme_status_table_p225.py`) exists; but PAD header still v1.2.67 (L06) |

**Net:** of ~70 distinct prior rows, **the code-level fixes landed in P217–P225 verifiably hold** (negative amounts, unknown settings keys, document summary, IGDS evidence, composite FKs). **Every Critical/High deployment row and every statutory-lifecycle redesign row remains open.** Where the previous round closed a row at the schema level (P224), the closure is incomplete (M02, M03).

---

## 8. Review-dimension coverage and pre-mortem

| Dimension | Coverage | Result |
|---|---|---|
| Correctness | F5 arithmetic, TB balance, rounding, effectivity, period locks, due dates | 1 defect class (dashboard), 1 data-shape (payment date) |
| Security | JWT, cookies, admin/DEBUG, CORS, RLS, rate limit, authz (cross-org/unauth), key handling | C01, H01, H02, M04, M08 |
| Data integrity | FK/trigger/RLS execution; immutability; seal interleaving | M02, M03 |
| Error handling | validation paths, typed errors | strong; L05 (silent module drop) |
| Performance | endpoint latency 0.26–0.75 s in the tunnel path | no concern at this scale; no load test run |
| Testing | repo suites **not run** | Unverifiable (§1.2) |
| Maintainability | documents 0.1–0.5 MB of historical narrative per file; status drift | L06 |
| Dependency health | not scanned (no `pip audit`/`npm audit`) | Unverifiable |

**Pre-mortem (what breaks first in real use):** a leaked/forged token → silent cross-tenant access; a mistaken tax-code edit → mis-declared GST with no alarm; a long-running reconciliation transaction → append to a "posted" entry (M03); a Dec–Feb registrant → wrong dashboard deadline (M06); an out-of-scope-revenue registrant → review friction every period (L03).

---

## 9. Prioritised remediation plan

**P0 (same day)** — Access-gate/withdraw hostnames; rotate JWT + envelope keys; remove runner fallback; rotate/remove Owner credential; production settings + `Secure` cookies + HTTPS redirect; unmount `/admin/`; fix limiter (`TRUSTED_PROXIES`, Redis).
**P1 (schema/statutory)** — make tax-code statutory fields write-once (M01); composite year key (M02); txid-based seal + forced `posted_at` (M03); REVOKE PUBLIC on 7 DEFINER functions (L01); dashboard → return-service date logic (M06); finish F7/F8/payment/UEN rows with the scenario matrix.
**P2 (assurance)** — org-create unknown-key rejection (L04); payment date serialisation (L02); OS handling in Box 13 (L03); router boot-failure logging (L05); PAD/AGENTS status pinned to the manifest (L06); CI job that loads the schema into a **fresh** PG 16/17 and runs the P224 probe set N1–N5 as permanent regression tests.

### Suggested regression tests (concrete)
1. `test_journal_year_tenancy`: insert entry with other-org `fiscal_year_id` → expect `foreign_key_violation`.
2. `test_journal_seal_interleaving`: t0 `BEGIN; SELECT 1` → t1 post+commit → t0 append pair → expect refusal.
3. `test_tax_code_statutory_fields_immutable`: PATCH `rate`/`f5_supply_box` on a non-draft code → 4xx.
4. `test_dashboard_due_date_matches_return_service` for MONTHLY, calendar-quarter and offset-quarter orgs.
5. `test_login_ip_throttle_429_behind_proxy` with `CF-Connecting-IP`.
6. `test_published_secret_literals_rejected_in_every_profile`.

---

## 10. Final determination

* **Release:** NO-GO on the public tunnel (C01/H01/H02 are live and independently re-verified today).
* **Accounting engine:** no defect found in the exercised double-entry, GST-box, tax-invoice and filed-period paths; the one engine-adjacent gap is the mutable statutory tax code (M01).
* **Schema:** no regression of earlier controls detected; P224 is *better than before but not closed* (M02, M03). Fresh-load, RLS and immutability evidence is **Verified on PG 15**.
* **Prior audits:** code-level rows from P217–P225 hold; deployment-posture and statutory-lifecycle rows remain open.
* **Not established:** the repo's own test suites, dependency vulnerabilities, F7/F8 live behaviour, MFA live lifecycle, forged-token acceptance, UI rendering.

## Appendix A — Decisive source and evidence locations
| Item | Location |
|---|---|
| JWT key chain | `apps/backend/config/settings/base.py:28,350`; `development.py:30`; `docker/run_z_sandbox_tests.sh:62`; `docker/docker-compose-z-dev-sandbox.yml:30,37` |
| Public envelope keys | `development.py:33-38` |
| Mutable tax code | `apps/gst/services/tax_code_service.py:288-314` |
| Dashboard deadline | `apps/reporting/services/dashboard_service.py:90-111,445-470`; contrast `apps/gst/services/return_service.py:752-811` |
| P224 DDL / seal | `apps/backend/database_schema.sql` (v1.2.68 changelog block; `journal.seal_line_insert`); `journal.entry` DDL ≈ line 1030 |
| Global UEN uniqueness | `database_schema.sql:175` |
| Silent route-mount suppression | `apps/backend/config/urls.py:272-292` |
| Rate-limit knobs | `base.py:378-431`; `production.py:62-71` |
| MFA service | `apps/core/services/mfa_service.py` (ladder `:66-112`, anti-replay `:349-373`, enrolment `:442+`, deactivate `:596+`) |

## Appendix B — Reproduction commands (non-secret)
```bash
# JWT-key capability check (use your own token; never print it)
python3 - <<'PY'
import hmac,hashlib,base64
h,p,s=TOKEN.split(".")
for k in CANDIDATE_LITERALS:
    sig=base64.urlsafe_b64encode(hmac.new(k.encode(),f"{h}.{p}".encode(),hashlib.sha256).digest()).rstrip(b"=").decode()
    print(k[:12],"MATCH" if sig==s else "no")
PY
# Fresh-schema load (PG16+/17 recommended)
createdb ledgersg_audit && psql ledgersg_audit -v app_password=… -v owner_password=… -f apps/backend/database_schema.sql
# SECURITY DEFINER hygiene
psql ledgersg_audit -Atc "select n.nspname||'.'||p.proname, has_function_privilege('public',p.oid,'EXECUTE') from pg_proc p join pg_namespace n on n.oid=p.pronamespace where p.prosecdef and n.nspname not in ('pg_catalog','information_schema')"
```
