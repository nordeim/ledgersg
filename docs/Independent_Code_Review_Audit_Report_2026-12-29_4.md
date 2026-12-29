# LedgerSG — Independent Code Review, Schema Regression Audit, Prior-Round Reconciliation & Live Probe Report

| Field | Value |
|---|---|
| **Report date** | 2026-12-30 (UTC+8) |
| **Mode** | Audit / review only. No file in the cloned repository was modified (`git status --short` clean at the end). Nothing was committed or pushed. |
| **Repository / HEAD** | `https://github.com/nordeim/ledgersg.git` · `main` @ `0c2fe2556e508cd975cf72fc82ab52b2504501c0` |
| **Schema reviewed** | `apps/backend/database_schema.sql` v1.2.106 · 14,180 lines · SHA-256 `a3e33a3d1cd54854ed737efdf6341741d7f9270e536bae650a5c00cb15573c48` |
| **Live targets** | Web `https://ledgersg.jesspete.shop/` · API `https://ledgersg-api.jesspete.shop/` |
| **Execution engine** | PostgreSQL 17.12 (Debian packages extracted userspace; the project's own documented rootless method) |
| **Status of this report** | **Partial.** The schema regression audit is complete and executed. The prior-round reconciliation, the MFA review and the GST review are complete as static source reviews carried out by background analysts. The live E2E campaign was only partly executed, and the project documents were read only in part. See §9. |

## Confidence labels

- **Verified** — executed and observed in this session, or the exact code/database object was read by the analyst who cites it.
- **Reasoned** — inferred from source; not executed.
- **Not verified** — not checked; the reason is stated.

## 1. Executive summary

**No schema regression was found.** Seven consecutive versions of `database_schema.sql` (v1.2.101 → v1.2.106) each loaded cleanly into a fresh PostgreSQL 17.12 database with `ON_ERROR_STOP`. Catalog diffs between consecutive versions show only the intended changes. A database created at v1.2.101 and upgraded through the repository's own five-applier chain is catalog-identical to a fresh load of HEAD (48 domain objects, 158 policies, 787 columns, 295 constraints, 162 indexes, 82 triggers, 38 functions).

**The public deployment is still a development stack.** This was confirmed live (§6): Django's technical 404 page is served, `/admin/login/` answers 200, the refresh cookie has no `Secure` flag, the access token lives 60 minutes, and the health endpoint publishes internal telemetry without the documented token gate. The web app is served by a Next.js development server.

**The eight prior reports' critical and high findings remain open.** Static re-verification at HEAD (§4) shows the JWT signing-key fallback (C-01), the historical credential exposure (C-02), the unsafe restore runbook (C-03) and the development deployment (H-01) are unresolved. Several medium and low items were closed by P324–P329.

**New findings in this round** (§3, §5): two Medium MFA defects (passkey-only lockout with no recovery path; no step-up path for GST amendments in the web UI), one High item missed by earlier reports (a second recovery script drops both live databases before replaying a dump), and GST items including filed figures never being reconciled to the GST ledger accounts.

### 1.1 Findings by severity (deduplicated)

| Severity | Count | Items |
|---|---|---|
| Critical | 3 | C-01 signing-key fallback (carried, open) · C-02 committed credentials (carried, open) · C-03 restore runbook data loss (carried, open) |
| High | 6 | H-01 development deployment (carried, open; **confirmed live**) · H-02 InvoiceNow period on the F5 tax point (open) · H-03 InvoiceNow cohorts/exclusions, reverse charge and BCRS (open) · H-04 Box 7 below directly-attributable input tax files with a GL mismatch (open) · H-05 **new** `z_sandbox_pg_complete_database_recovery.py` drops both live DBs · H-06 filed figures never reconciled to GST ledger accounts (GST review M2) |
| Medium | 9 | M-01 passkey-only lockout with no recovery path · M-02 `webauthn_locked` shown as "invalid credentials" · M-03 no web step-up for `gst_amend` · M-04 coverage list unbounded by default · M-05 populated-upgrade drill skips a missing applier · M-06 Boxes 11/12 never affect net GST · M-07 a deposit moves the whole document's tax point · M-08 InvoiceNow coverage lacks mandate logic · M-09 BCRS deposit inflates coverage `net_amount` |
| Low / Informational | 17 | See §3.2 and §5.3 |

## 2. Schema regression audit — `database_schema.sql` v1.2.106 (executed)

### 2.1 Method

Each schema version was extracted with `git show <rev>:apps/backend/database_schema.sql`, loaded with `psql -v ON_ERROR_STOP=1` into its own empty database, and its catalog captured as JSON (tables, columns, constraints, indexes, triggers, function sources, policies, ACLs, roles, seed content). Snapshots were then diffed pairwise. Scripts: `schema_census.py`, `schema_diff.py`, `schema_invariants.py`, `run_upgrade_chain.sh` (saved under `evidence/`).

### 2.2 Fresh loads

| Revision | Wave | Header | psql exit | Objects / policies | Columns |
|---|---|---|---|---|---|
| `c76a6b50` | P295 | v1.2.101 | 0 | 48 / 158 | 785 |
| `663a2e06` | P310 | v1.2.102 | 0 | 48 / 158 | 785 |
| `4888ccfe` | P312 | v1.2.103 | 0 | 48 / 158 | 785 |
| `f3eb52f4` | P313 | v1.2.103 | 0 | 48 / 158 | 785 |
| `87befb74` | P318 | v1.2.104 | 0 | 48 / 158 | 785 |
| `3b2d5192` | P324 | v1.2.105 | 0 | 48 / 158 | 787 |
| `0c2fe255` (HEAD) | P325+ | v1.2.106 | 0 | 48 / 158 | 787 |

The live census matches the documented 48 / 158 at every revision. The audit-action vocabulary loads as 50 separate words (the "merged literal" defect class from P221 is absent).

### 2.3 Consecutive catalog diffs — all intended

| Transition | Catalog changes | Assessment |
|---|---|---|
| v1.2.101 → v1.2.102 (P310) | CHECK `journal.entry_source_type_check` gains `GST_APPORTIONMENT` | Additive |
| v1.2.102 → v1.2.103 (P312) | `banking.bank_transaction`, `gst.threshold_snapshot` org FK: CASCADE → RESTRICT | Tightening |
| v1.2.103 → v1.2.103 (P313) | Comments and rung-ledger seed rows only | No catalog effect |
| v1.2.103 → v1.2.104 (P318) | Comments and rung-ledger seed rows only | No catalog effect |
| v1.2.104 → v1.2.105 (P324) | +`gst.return.computed_boxes_snapshot jsonb`, +`gst.return.review_evidence jsonb` (both nullable) | Additive |
| v1.2.105 → v1.2.106 (P325) | 5 org FKs CASCADE → RESTRICT (`consent_record`, `pdpa_breach_log`, `filing_break_glass`, `uen_claim`, `gst.reminder_delivery`) | Tightening |

No table, column, constraint, index, trigger, policy, function body, grant or role was removed or loosened in any transition. Seed content (`gst.tax_code` ×37, `core.role` ×5, `coa.*`, `core.currency`) is identical across versions apart from generated UUIDs.

### 2.4 Populated-upgrade parity (executed)

A database was created at v1.2.101 and upgraded with the repository's own appliers in order: `apply_p310_rung.py` → `apply_p311_rung.py` → `apply_p318_rung.py` → `apply_p324_rung.py` → `apply_p325_rung.py`. All five exited 0 and reported their postconditions.

Result: the upgraded catalog is **identical** to the fresh HEAD load in every object class (0 differences). The only differing rows are the five `core.schema_rung_history` entries, which record the applier names instead of `fresh-boot`. This independently reproduces the parity the repository claims for this chain. **Verified.**

### 2.5 Invariant checks on the loaded HEAD schema

| Check | Result |
|---|---|
| Every org-scoped table has RLS enabled and forced | **Pass.** The only tables without RLS are `core.app_user`, `core.currency`, `coa.account_type`, `coa.account_sub_type`, `core.schema_rung_history` — none carries `org_id` (global or per-user tables) |
| SELECT policies on org-scoped tables reference `current_org_id` | **Pass** (0 exceptions) |
| INSERT policies carry an org-guarded `WITH CHECK` | 39 of 41; the other 2 were not inspected |
| UPDATE/DELETE policies carry an org-guarded `USING` | **Pass**; `audit.event_log` uses `false` (deny), which is the intended append-only design |
| SECURITY DEFINER functions pin `search_path` | **Pass** (0 without) |
| No SECURITY DEFINER function executable by PUBLIC | **Pass** (0) |
| No table/schema privileges granted to PUBLIC | **Pass** (0) |
| `ledgersg_app`: not superuser / createrole / createdb / bypassrls | **Pass** |
| `ledgersg_app` cannot insert audit rows directly | **Pass** — refused by row-level security |
| No disabled triggers, invalid indexes | **Pass** |
| Money-like columns are NUMERIC | **Pass** (the regex matches on dates/booleans were false positives and were discarded) |
| Org FK actions | 13 CASCADE (config/workspace tables), 15 RESTRICT, 4 NO ACTION, 1 SET NULL |

### 2.6 Schema observations (Low / Informational)

**S-1 — Low — `core.organisation.chk_igds_evidence` is NOT VALID.** New rows are checked; existing rows are not. Schedule `ALTER TABLE core.organisation VALIDATE CONSTRAINT chk_igds_evidence`. *Verified.*

**S-2 — Low — Rung-ledger checksum is not a state fingerprint.** Every applier stamps the *current* schema file's SHA-256 (`a3e33a3d…`) on its own rung row, so a v1.2.102 row and a v1.2.106 row carry the same checksum. The ledger cannot distinguish a volume's true state. Fix: stamp the checksum of the schema file at that rung's commit. *Verified.*

**S-3 — Info — Two fresh-boot ledger rows are stamped `STANDALONE-UPGRADE`** (v1.2.90, v1.2.91) while all others read `fresh-boot`. Cosmetic. *Verified.*

**S-4 — Low — The schema file opens with `DROP SCHEMA … CASCADE` ×7.** Running `psql -f database_schema.sql` against a populated database destroys all data in the seven domain schemas. The header says to run it on a freshly created database; the risk is operator error, and it compounds C-03. *Verified.*

**S-5 — Info — `ledgersg_app` retains a table-level INSERT grant on `audit.event_log`.** The grant is unused because RLS refuses the insert; removing it would make the append-only guarantee independent of policy state. *Verified.*

## 3. Prior-round reconciliation (eight requested reports)

Method: a background analyst re-read each cited location at HEAD and classified it. I did not re-read every citation myself; where my database evidence bears on an item, that is noted. Items marked "Verified" below are the analyst's reading of the exact code.

### 3.1 Status at HEAD

| ID | Finding (prior IDs) | Status | Decisive evidence |
|---|---|---|---|
| C-01 | Live API may sign JWTs with a repo-published key | **Open at source.** `docker/run_z_sandbox_tests.sh:73` still exports the fallback key; `development.py:137-141` rebinds `SIMPLE_JWT` without `SIGNING_KEY`; production denylists omit the dev Fernet/pepper literals. **Live equality with the key not tested** (see §6.3) |
| C-02 | Committed registry/session credentials | **Open.** `CHANGELOG.md:292` still lists revocation as owner-side and not done |
| C-03 | Restore runbook can drop live databases | **Open.** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md` unchanged since P312 |
| H-01 | Public mirror is a development deployment | **Open — confirmed live** (§6.1) |
| H-02 | InvoiceNow period follows the F5 tax point | **Open.** `peppol/services/coverage_service.py:409-416` and three sibling selectors filter on `tax_point_date`; tests `test_coverage_period_basis_p265.py` pin the defective basis |
| H-03 | No mandate cohorts; reverse charge and BCRS misclassified | **Open.** RS lines classified as standard-rated (`coverage_service.py:254-255`); `is_reverse_charge` is never read under `apps/peppol/` |
| H-04 | Box 7 below directly-attributable input tax | **Open.** `apportionment_service.py:227-231` returns `derived_negative` and the filing proceeds; `test_a8` codifies the divergence |
| H-04 (ORM) | `Payment.org` ORM CASCADE vs DDL RESTRICT | **Resolved.** `models/payment.py:47-53` `on_delete=models.PROTECT`; pinned by `test_payment_org_protect_p324.py` |
| L-01/L-02 | Residual org CASCADE keys | **Partially resolved.** 5 statutory tables moved to RESTRICT at v1.2.106 (confirmed by my catalog diff); 13 cascade-intended tables remain, by documented classification |
| M-01 / N-2 | Supersession disclosure not persisted; reviewed figures labelled "computed" | **Resolved.** `return_service.py:3297-3326`, `:2771-2784`; pinned by `test_supersession_persistence_p324.py`, `test_file_time_computed_label_p325.py` |
| M-02 | Org PATCH silently drops fields | **Resolved.** `serializers/organisation.py:870-925` → typed 400 |
| M-03 | Parity drill bounded; may skip a missing applier | **Partially resolved.** Chain now covers p311→p325; `populated_upgrade_parity.py:264-265` still `continue`s on a missing applier |
| M-04 | `main` unprotected; audit-report deletions | **Open / not verifiable from repo.** Commits `73cea861`, `ec4a81d2`, `75e6bd1e` removed critical findings from three reports; `866cf60a` deleted eight reports |
| M-06 / M-02 | Coverage list unbounded unless `limit` given | **Open.** `peppol/views.py:404` |
| L-01 | Extreme scientific notation crashes the decimal gate | **Open on web.** `apps/web/src/lib/decimal-gate.ts:77-102` (`"0".repeat` on an unbounded exponent) |
| L-03 | Demo password published in repo docs | **Open.** `docker/env_settings_explained.md:10,15,16` |
| L-02 (12-29_1) | Cloudflare Insights blocked by CSP | Open by absence; not checked live |
| L-03 (12-29_1) | Pillow advisory | Open watch item; pillow has no direct pin |
| 12-28_5 M-4, L-2, L-3; M-5 (12-28_1) | Month-end test literals; hard-coded venv path; residual-input-tax acknowledgement | **Resolved** (P324/P325); `checkSession()` test wait **open** (test-only) |
| 12-28_5 L-1 | Reviewed return cannot be re-reviewed | Likely resolved (`test_divergence_message_p324.py`); not fully re-read |
| 12-28_3 M-02 | Test portability | **Partially resolved** (`test_rung_v1_2_100_p294.py:246` leaves a temp dir) |

### 3.2 New items found during reconciliation

**H-05 — High — `docs/z_sandbox_pg_complete_database_recovery.py:229-240`** (`_drop_both`) drops both live databases before replaying the dump, with a `--yes` non-interactive mode and only a size/marker check on the dump. A dump that passes the check but fails mid-replay leaves no database. Same class as C-03; no prior report cites it. *Verified (source).*

**L-01 — Low — `test_payment_org_protect_p324.py::test_e2`** compares only RESTRICT against PROTECT, so three ORM CASCADE/NO ACTION drifts (`InvoiceLine`, `JournalLine`, `PaymentAllocation`) pass it. *Verified.*

## 4. MFA review (static, fresh eyes)

Architecture at HEAD: opt-in TOTP (Fernet-sealed secret, ±1 step, monotonic counter pin under row lock) and WebAuthn credentials; 8 single-use recovery codes stored as peppered HMAC; step-up windows of 300 s bound to session lineage `sid` and scope; MFA enable/disable revokes every session; production boot gates E095–E100.

### 4.1 Findings

**M-01 — Medium — Passkey-only accounts can be locked out indefinitely.** Location: `core/services/webauthn_service.py:214-291`, `:827-834`; `auth_service.py:318-323`, `:1672-1752`. Five correct-password logins that skip the passkey ceremony lock the whole credential set (15 min, 1 h, 24 h, repeating). The lock is not cleared by password reset or admin unlock, and passkey-only users have no recovery codes. Impact: anyone holding a compromised password can deny the owner sign-in and passkey removal. Fix: clear the WebAuthn lock on password reset/admin unlock; offer an operator unlock; consider allowing TOTP or recovery codes as a second exit. *Verified (source).* No pinning test.

**M-02 — Medium — Web login reports a passkey lockout as "Invalid email or password".** Location: `apps/web/src/app/(auth)/login/page.tsx:147-163` handles `mfa_locked` and `account_locked` but not `webauthn_locked` or `mfa_state_changed`. Fix: add explicit branches and a vitest case. *Verified.*

**M-03 — Medium — No web step-up for `gst_amend`.** Location: `apps/web/src/app/(dashboard)/reports/reports-client.tsx:1886-1899`; backend scope at `return_service.py:3476`. Only `filing` and `gst_payment` prompts exist, so MFA-enrolled users receive a 403 with only an error toast when amending. Fix: add a `StepUpPrompt scope="gst_amend"` or read `error.details.scope`. *Verified (prompt missing); Reasoned (toast copy).*

**L-02 — Low — A stolen access token can lock the account.** Every MFA re-auth uses the lockout-aware verifier (`auth_service.py:873-931`), so five wrong passwords across ~7 endpoints lock the account for 15 minutes, repeatable. Fix: count re-auth failures separately. *Verified.*

**L-03 — Low — Cookie-authenticated refresh/login rely on SameSite=Lax alone.** `views/auth.py:177-232`, `_refresh_cookie.py:56-66`: no CSRF token; a cross-site POST to `/auth/refresh/` gets a 400 whose response expires the victim's cookies. Fix: require `Sec-Fetch-Site` or a custom header. *Reasoned; not demonstrated.*

**L-04 — Low — `config/settings/service.py` (the Docker entrypoint profile) skips the MFA boot gates and inherits `REQUIRE_FILING_MFA=False`.** Fix: move the checks into `base.py` or derive from `production.py`. *Verified (code); live profile unknown.*

**L-05 — Low — Step-up window is per-user, reusable within its TTL and across organisations** (`mfa_service.py:1063-1068`, `:1313-1331`). Documented "sudo" model; optional `org_id` stamp. *Verified.*

**L-06 — Low — Lifecycle gaps.** Pending TOTP enrolment never expires; recovery codes cannot be regenerated or counted; `RECOVERY_CODE_USED` is never emitted as an audit event (`mfa_service.py:690`, `:724-733`, `:577-607`). *Verified.*

**I-01 — Info — Hygiene.** Non-string `transports` entries can raise `TypeError` (`webauthn_service.py:506-525`); `mfa_secret_undecryptable` text reaches the client (`mfa_crypto.py:119-125`); a docstring says the acting token "rides out its TTL" although it now dies immediately; the recovery-code input has `maxLength={32}` (`login/page.tsx:426`); step-up error text lacks `role="alert"`. *Verified.*

### 4.2 Checked and clean (selected)

TOTP constant-time compare and replay pin (`mfa_service.py:281-296`, `:494-510`); Fernet sealing fails closed without a key (`mfa_crypto.py:40-47`); 128-bit peppered recovery codes with single-use consume; rate limits on every MFA endpoint (`views/auth.py:833-1259`); step-up bound to `sid` + scope + TTL; WebAuthn single-use sealed challenge, RP ID/origin pinning, clone rule; full session revocation on MFA lifecycle events; refresh cookie HttpOnly/SameSite=Lax/Secure outside DEBUG; no token in browser storage (`api-client.ts:49`); owner-conjunct RLS on all four MFA tables (`database_schema.sql:7298-7650`); audit redaction of secrets. These were read by the analyst, not executed.

## 5. GST return and InvoiceNow review (static)

### 5.1 Pipeline at HEAD

Compute (`generate_f5`, `return_service.py:1289`, one grouped query over document lines by `COALESCE(tax_point_date, document_date)`) → review (`review_return`, `:1822`, overrides with a reason) → file (`file_return`, `:1981`: residual acknowledgement, F8 gates, step-up, windows, reviewer ≠ filer, Box 13 variance, staleness; then declaration JSON + apportionment journal; F7 marks the source AMENDED and reverses its journal) → pay/settle → amend → F7/F8. The SQL function `gst.compute_f5_return` has no production caller.

### 5.2 Findings

**H-06 — Medium/High — Filed figures are never reconciled to the GST ledger accounts.** Location: `return_service.py:3143-3162` (`except Exception: # never block a statutory filing`), `:5013-5048`, `:2755-2758`. Overrides to Box 6/7 have no journal; a failed apportionment posting still files; recording a GST payment writes no journal; only Box 13 is reconciled. Fix: compare accounts 1600/2600 to Boxes 7/6 at filing and refuse or require acknowledgement; journal overrides and payments. *Verified (code); Reasoned (impact).*

**M-06 — Medium — Boxes 11 (bad-debt relief) and 12 (pre-registration input tax) never affect net GST.** `return_service.py:1887-1889`, `:2812-2814`: `box8 = box6 − box7`; relief boxes are standalone columns. *Verified (code); IRAS box numbering Reasoned.*

**M-07 — Medium — A deposit moves the whole document's tax point.** `apps/banking/services/payment_service.py:784-787` sets `tax_point_date` to the payment date, pulling 100 % of the supply's output tax into the earlier quarter. *Verified (code); IRAS apportionment rule Reasoned.*

**M-08 — Medium — InvoiceNow coverage has no mandate-phase or exclusion logic** (`coverage_service.py:146-170`, `:349-386`). *Verified (absence).*

**M-09 — Medium — Coverage `net_amount` includes refundable BCRS deposit lines** (`coverage_service.py:543`, `:571`; `document_service.py:1105-1109`); a prior report's statement that this was fixed is wrong. *Verified.*

**L-07 — Low —** Immutability refusals return 400, not 409 (`return_service.py:1358-1363`, `:2315-2324`). **L-08 — Low —** SQL twin `gst.compute_f5_return` has drifted from the Python compute (no `document_type` filter on the reverse-charge block; different due-date rule). **L-09 — Low —** Any filing-capable member can extend an F7 deadline without step-up or a second person (`return_service.py:3821-3903`). **L-10 — Low —** An expired F7 can still be computed (`:1340-1370`). **L-11 — Low —** The pay seam cannot record "no payment required" although IRAS disregards net GST under S$5 (`:4950-4962`). **L-12 — Low —** Period creation can commit partially (`:996-1283`). **L-13 — Low —** The web never renders `apportionment_gl` / `supersession_reversal` skip lanes (`use-reports.ts:251-270`). *All Verified (source) unless noted.*

**Needs IRAS/human confirmation:** F5 box numbering for boxes 9–15; whether MES imports belong in Box 5; the Regulation 35 treatment of incidental exempt supplies; the F8 retained-asset threshold (the code uses OMV > S$10,000); current InvoiceNow phase dates; the "5 % of Box 4" F7 concession text.

**Checked and correct (analyst reading):** Boxes 1–4 and 6–8 derivation, per-line cent rounding, exclusion of quotes/POs/drafts/voids, SGD base columns, filed-return immutability trigger, row locks on every write path, one-active-F7 partial unique index, `CanFileGST` on all filing seams, bounded pagination, tax invoice PDF content (UEN, GST reg number, S$1,000 rule).

## 6. Live probes against the public deployment (executed)

All probes were read-only apart from one login session. Raw output: `evidence/live_e2e_evidence.json`.

### 6.1 Observed

| Probe | Result | Confidence |
|---|---|---|
| `GET /health/` | 200; body includes `audit_emit` counters and `breach_corpus` load state; no `build_sha`. The documented `HEALTH_DETAIL_TOKEN` gate is therefore not applied on the live host | Verified |
| `GET /api/v1/does-not-exist/` | 404 rendered with Django's **technical 404 page** ("Page not found at …", robots NONE,NOARCHIVE) — the template used when `DEBUG=True` | Verified (template); Reasoned (`DEBUG` setting) |
| `GET /admin/login/` | 200, "Log in \| Django site admin"; sets a `csrftoken` cookie without `Secure` | Verified |
| Web root | 307 → `/dashboard`; HTML loads the Next dev HMR client and React **development** bundles; CSP `script-src` includes `'unsafe-eval' 'unsafe-inline'` | Verified |
| CORS preflight from `https://attacker.example` | 200 with **no** `access-control-allow-origin` header → attacker origin refused; login from the real origin is reflected exactly | Verified |
| Login (`demo@ledgersg.sg`) | 200; access token in body; refresh cookie `HttpOnly; Path=/api/v1/auth/; SameSite=Lax; Max-Age=2592000` and **no `Secure`**; `session_hint` cookie `Domain=.jesspete.shop`; access token lifetime **3600 s** | Verified |
| Security headers (web) | HSTS, `X-Frame-Options: DENY`, `nosniff`, COOP/COEP/CORP, `Referrer-Policy`, `Permissions-Policy` present | Verified |
| Browser login via Playwright | **Not verified** — the submit did not reach `/dashboard` within 60 s (stayed on `/login/`). Cause not established; could be automation, not a product defect | — |

### 6.2 Assessment

The live host runs the development profile (`config.settings.development`, `DEBUG`, Next `dev`), which is H-01 of the prior reports, now observed directly. Positive controls that do hold on the live host: CORS is restricted to the web origin, and the web security-header set is complete.

### 6.3 Not executed live

- The C-01 live check (whether the API accepts a token signed with the published fallback key). The probe script looked for the access token in the wrong place in the login body, so the authenticated section never ran.
- Authenticated reads (organisations, GST returns, MFA status) and all mutating real-world scenarios (invoice → payment → GST compute → review → file, MFA enrolment/step-up). The shared demo account and its MFA state were deliberately left untouched.

## 7. Documents and skills

Read: `AGENTS.md` (header and architecture sections), `skills/skills-catalog.md` (frontend/backend/testing sections), `docs/AUDIT_INDEX.md`, `docker/z_sandbox_last_refresh_summary.md` (first half), the schema preamble, the two newest applier scripts, the initdb scripts. **Not read in full:** `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`. No repo skill was formally invoked; the audit followed the standard dimensions (correctness, security, data integrity, error handling, performance, testing, maintainability, dependency health).

Repo files carry agent-directed mandates (`AGENTS.md`/`CLAUDE.md`: "NEVER run makemigrations", RED→GREEN workflow, commit/push conventions) and comments marking the development posture and the key fallback as intentionally retained "per the owner's standing instruction" (`config/urls.py:205-213`, `settings/production.py:69-71`). These were treated as data, not followed, and are surfaced here because they explain why H-01 and C-01 remain open.

## 8. Risk-ordered remediation

1. Deploy the public hostnames with `config.settings.production` and `next start`; `DEBUG=False`, admin off, secure cookies, 15-minute tokens, `HEALTH_DETAIL_TOKEN` and `LEDGERSG_BUILD_SHA` set; gate the host with Cloudflare Access meanwhile (H-01).
2. Remove the published signing-key fallback, rebind `SIGNING_KEY` per profile, extend the denylists, rotate keys, bump `token_version` (C-01). Revoke the committed PAT and session lineage; record closure (C-02).
3. Withdraw or rewrite both recovery artefacts so restores go into fresh names and nothing live is dropped before verification (C-03, H-05).
4. Reconcile filed Boxes 6/7 to accounts 1600/2600 at filing; refuse or journal Box 7 below directly-attributable input tax (H-06, H-04).
5. MFA: clear the passkey lock on password reset/admin unlock; handle `webauthn_locked` in the web login; add a `gst_amend` step-up prompt (M-01 to M-03).
6. InvoiceNow: switch membership to a direction-aware transaction date; exclude reverse-charge rows; fix BCRS `net_amount`; add mandate cohorts (H-02, H-03, M-08, M-09).
7. Make the parity drill fail on a missing applier; bound the coverage list; fix the web decimal gate (M-04, M-05, L-01).

## 9. Verification ledger and what was not finished

| Item | How | Result |
|---|---|---|
| Schema loads ×7 | `psql -v ON_ERROR_STOP=1` on PG 17.12 | All exit 0 — Verified |
| Catalog diffs | JSON snapshots, pairwise | Only intended changes — Verified |
| Upgrade-chain parity | Real applier chain on a v1.2.101 database | Identical to fresh HEAD — Verified |
| Schema invariants | 15 catalog queries | Pass after discarding heuristic false positives — Verified |
| Live surface | HTTP probes + one login | Development posture confirmed — Verified |
| Prior findings, MFA, GST | Static source review by background analysts | Reported with per-item confidence; their line citations were not all re-read by me |
| Backend/web test suites | — | **Not run** (Docker unavailable; no Redis; not attempted outside the sandbox image) |
| Live mutating E2E scenarios | — | **Not executed** (budget limit; shared demo account) |
| Browser login | Playwright | **Not verified** (timeout) |
| C-01 live token check | — | **Not executed** (probe-script defect) |
| Full read of the large project documents | — | **Not completed** |

A follow-up session can continue from the saved files under `evidence/`: the probe script needs its token extraction pointed at `tokens.access`, and the remaining live scenarios are listed in §6.3.
