# LedgerSG — Independent Code Review, Schema/MFA/GST Regression Audit, Prior-Report Reconciliation & Live Scenario E2E (Round 5 of 2026-12-15)

| Field | Value |
|---|---|
| Audit date | 2026-12-15 (live work ≈ 12:50–13:20 UTC) |
| Mode | **C — Audit/Review** (with prior-finding validation). No LedgerSG source, schema, manifest or test was modified. |
| Repository / HEAD | `https://github.com/nordeim/ledgersg.git` @ `8005922a` (cloned to `/tmp/ledgersg`) |
| Live build (health) | `bb420eb8…` — `git diff bb420eb8..HEAD -- apps` is **empty**: the live app code equals the reviewed HEAD (**Verified**) |
| Public web / API | `https://ledgersg.jesspete.shop/` · `https://ledgersg-api.jesspete.shop/health/` |
| Prior reports reconciled | `docs/Independent_Code_Review_Audit_Report_2026-12-15_{1,2,3,4}.md` |
| Primary focus | `database_schema.sql` recent commits (no-regression), MFA, GST F5/F7/F8, deployment posture, accounting integrity |
| Release verdict | **NO-GO for real credentials, customer data, statutory books or production filing on the public tunnel** (unchanged since all four prior reports — the Critical/High posture rows are still open). The **application code and schema are materially stronger than the prior round**: 9 of 23 root issues closed and verified, no schema regression at HEAD, and a new cluster of four database-level integrity gaps found. |

> This is an engineering review — not legal advice, an IRAS certification, a penetration test, or proof that the repository's own 5,253 tests pass. Confidence labels: **Verified** (executed/observed directly, channel stated) · **Reasoned** (traced in source, not executed on that path) · **Assumed** · **Unverifiable**.

---

## 0. Honesty & verification ledger

### 0.1 What I actually did

| # | Activity | Result | Confidence |
|---|---|---|---|
| 1 | `git clone`; read `AGENTS.md` (PAD header, principles, architecture, schema, security sections), the four 2026-12-15 reports (headings + all findings sections of report 4, finding lists of 1–3), `docs/REMEDIATION_PLAN_2026-12-14_P216.md` and `…12-15_P217.md` (head), `CHANGELOG.md` top entries (P220–P222), `docker/*` (compose, runner, env notes, tunnel README), the `code-review-and-audit` skill | Done (partial reads — see §0.2) | Verified |
| 2 | Loaded `apps/backend/database_schema.sql` (v1.2.67, 9,935 lines) **fresh into PostgreSQL 16.2** and ran catalog censuses | 4 load errors — all environmental (`pg_trgm`, `btree_gist`, `pgcrypto` contrib extensions absent from the embedded build + one `gin_trgm_ops` index that depends on them). **No other error.** | Verified |
| 3 | Census: 42 domain objects · **141 RLS policies** · **39** audit-vocabulary words, 0 duplicates, 0 merged words, all five P221/P222-era words present as separate entries · FORCE RLS on every tenant table (only the 4 documented globals have none) | Matches the repo's claimed `42/141`, v1.2.67 | Verified |
| 4 | Cross-checked every `action=` literal emitted by non-test backend code (22 + the unlock constant) and a wider `MFA/IGDS/GST/…` word sweep against the live constraint's word list | **0 unmapped words** (only `MFA_ENCRYPTION_KEY`, a setting name) | Verified |
| 5 | SQL behaviour harness as role `ledgersg_app` on two seeded tenants (files in `audit_artifacts/`) | 10 invariant probes held (T1–T7b, T8, T8b, T9, T10-vocabulary); **4 probes (T8c, T11, T12, T13) exposed the gaps** in LSG8-M01 | Verified (PG 16.2) |
| 6 | Live E2E over HTTPS (§6) | See §6 | Verified |
| 7 | Offline HS256 signature check of **my own** live access token against repo-published key candidates | **Match** (LSG8-C01). No token was forged or replayed in altered form. | Verified |
| 8 | Backend `pytest`, `vitest`, `tsc`, `eslint`, `ruff`, `mypy`, `rls_smoke`, Playwright, `docker/run_z_sandbox_tests.sh` | **NOT RUN** — this sandbox has Python 3.11 (project needs 3.12 / Django 6), no Docker, no Chromium | Unverifiable here |

### 0.2 Material limitations

* The six root documents total ≈ 1.9 MB (README alone ≈ 507 KB). I read their architecture/security/status sections and used targeted `grep`; I did **not** read them end-to-end. Assertions of the form "document X says Y" are limited to what I read.
* The repository's headline numbers (pytest 3853 · vitest 1314 · e2e 86 · badge 5253) are **repo-reported and unverified by me**.
* PostgreSQL 16.2 was used; the repo targets 17 (schema header says "16+"). Behavioural results are expected to hold on 17 but were not run there.
* No hydrated-browser journey was run (no browser available). The web tier was assessed by HTTP/HTML/header inspection only.
* The shared demo account was used once successfully for read-only scenarios (plus a second login to refresh a token). **MFA is currently not enabled on it** (§6), so no step-up path could be exercised live; MFA conclusions rest on source, schema and database-level tests.
* Registration is anti-enumeration and requires an emailed link; mail goes to the container's console backend, which I cannot read. I therefore could not mint disposable verified users, and ran write scenarios in **one scratch organisation under the demo user** (residue listed in §6.3).

---

## 1. Executive summary

| Severity | Count | IDs |
|---|---|---|
| Critical | 1 | LSG8-C01 (carried, re-Verified live) |
| High | 2 | LSG8-H01, LSG8-H02 (carried, re-Verified live) |
| Medium | 6 | LSG8-M01 … M06 (M01, M02, M06 **new**; M03 new residue of a "closed" row; M04, M05 carried) |
| Low | 3 | LSG8-L01 … L03 |
| Informational | 4 | LSG8-I01 … I04 |

**Headline results**

1. **No regression in `database_schema.sql` at HEAD (Verified).** The recent commits (P220 `608a3638`, P221 `5a7f74ad`, owner fix `ea8dde5f`, P222 `c20f9ce8`) load cleanly, the census matches, the audit vocabulary is intact. **But the P221 commit *did* ship a regression** — a missing comma that fused `IGDS_APPROVAL_WITHDRAWN`+`MFA_DEVICE_LOCKED` into one bogus CHECK word — and it reached the field undetected by the 3,842-test suite; the owner's fix closed 1 of 7 sites and P222 found 6 more. That history is fixed at HEAD and now gated, but it exposes a design weakness (LSG8-M06): a failed audit emission can poison the whole request transaction.
2. **MFA (source + DB + live):** design is strong (sealed secrets, scoped step-up, 12/12 scopes stamped, resolver bound & REVOKEd). Live MFA lifecycle could not be exercised because the demo account is currently factor-less.
3. **GST F5/F7/F8:** the live F5 for the demo org **matches my independent oracle to the cent** (Box 1 = 1,300.00; Box 6 = 117.00, credit note netted). The state machine refuses DRAFT-filing, double-filing, F7-on-unfiled and future-dated payments. Remaining gaps are the registered lifecycle redesigns (F7 supersession, F8 route, payment reconciliation) and a **vacuous `gst_dereg_date` validation** (LSG8-M03).
4. **New database-level integrity gaps (LSG8-M01, four probes):** on a fresh load, the app role can (a) append balanced line pairs to an already-posted journal entry, (b) attach lines tagged with *another tenant's* `org_id` to an entry, (c) reference another tenant's account, and (d) create an entry pointing at another tenant's fiscal period. Each requires SQL execution as `ledgersg_app` (no public API path exposes it), so Medium — but it contradicts the "immutable ledger / DB enforces tenancy" doctrine.
5. **A live 500** on negative journal amounts (LSG8-M02) — the DB CHECK is correct; the serializer lacks a lower bound.
6. **Prior-report reconciliation:** of 23 distinct root issues across the four 2026-12-15 reports — **9 closed (verified), 3 partially closed, 11 still open** (7 of the 11 are the owner's explicit "dev/demo posture IGNORED" decision or a registered redesign wave).

---

## 2. Architecture as understood

Next.js 16 web ↔ Django 6 / DRF API ↔ PostgreSQL 17 (SQL-first, all models `managed=False`, 7 schemas, FORCE RLS via `app.current_org_id`/`app.current_user_id` GUCs set in a tenant middleware that wraps the request in `transaction.atomic()`), Redis/Celery. The public mirror is the **z-sandbox** compose stack (`docker/docker-compose-z-dev-sandbox.yml`): `config.settings.development`, `DEBUG=true`, `manage.py runserver 0.0.0.0:8000`, `npx next dev`, all ports bound to `127.0.0.1` and exposed through a Cloudflare Tunnel (two hostnames). I confirmed those commands in the compose file (**Verified**). The tunnel README itself lists "Cloudflare Access gating, demo-password rotation, edge Always-HTTPS, production settings" as *still operator-side* (**Verified**, read).

Trust boundaries that matter for this audit: (1) the JWT signing key; (2) GUC-based tenancy — any code that can run SQL as `ledgersg_app` can `set_config` its own tenant, so DB-side defences are *defence-in-depth against application defects*, not against a hostile SQL executor (see LSG8-L02); (3) the SECURITY DEFINER audit writer.

---

## 3. Findings (ordered by severity)

### LSG8-C01 — CRITICAL · Live JWTs are signed with a repository-published key *(carried: LSG7-C01 / A3-C01 / LSG-C01 / A-01)*
* **Location:** `docker/run_z_sandbox_tests.sh:59` (`Z_SANDBOX_SECRET_KEY` fallback), `docker-compose-z-dev-sandbox.yml:30`, `config/settings/base.py` (`SIMPLE_JWT.SIGNING_KEY`), `development.py`.
* **Evidence (Verified, executed):** I decoded my own live access token (HS256, 3,600 s lifetime), recomputed `HMAC-SHA256(header.payload)` with each key-like string harvested from `docker/`, `config/` and `.env.example` (4 candidates). **One matched** — the runner's published fallback (length 64, prefix `ledgersg-z-dev-san…`). No altered token was created or sent.
* **Impact (Reasoned):** anyone with the public repo and a victim's user UUID can plausibly mint accepted access tokens. UUID discovery was not attempted.
* **Status vs. owner stance:** the P216/P217 plans mark this family "IGNORED per the owner's standing instruction (demo environment)". I do **not** downgrade it: the hostname carries a real Owner login on a statutory-accounting product, and my decision hierarchy ranks security above convenience. Tradeoff stated: the owner's decision is a legitimate *scope* choice for a throwaway demo; it is only safe if **no real data or credentials ever touch the host**.
* **Fix:** inject a high-entropy secret via environment/secret store (never in compose defaults or runbooks), rotate, blacklist all refresh tokens, add a startup assertion that the effective JWT key ∉ {published defaults}, and a negative test that tokens signed by every published candidate are rejected. Alternatively put both hostnames behind Cloudflare Access now.

### LSG8-H01 — HIGH · Internet-facing development stack *(carried)*
**Verified live:** `http://` API health returns **200 with no HTTPS redirect**; web `http://…/login` 308s to *http*; unknown API path returns the Django **technical 404** page; `/admin/login/` → 200; web HTML contains `.next/dev`, `next-devtools`, `turbopack`; web CSP has `'unsafe-eval' 'unsafe-inline'`; API CSP is *report-only*; the **refresh cookie has `HttpOnly` but no `Secure`** (login `Set-Cookie`); `session_hint` is `Domain=jesspete.shop`; **12 consecutive bad logins in <1 minute produced twelve 401s and no 429** (the dev profile raises the 10/min IP budget). **Verified at source:** `runserver`, `next dev`, `DEBUG: "true"`, 30-day dev refresh lifetime.
**Fix:** Cloudflare Access in front of both hosts; production profile (gunicorn, `next build`/`start`, `DEBUG=False`), edge Always-HTTPS, `Secure` cookies, enforced CSP, production login budgets.

### LSG8-H02 — HIGH · Shared Owner credential is published and spreading *(carried)*
The demo password appears in **142 tracked files** (134 at report 4; the count *grew*). It authenticated for me; **the account currently has no MFA** (`GET /auth/mfa/` → `{"enabled":false}`), so the Owner — with filing, export and role-grant powers — is password-only for any reader. (Reports 3/4 saw it MFA-armed and locked; the operator evidently reset it.) Source still intentionally charges a no-code correct-password probe to the device-lock counter, which makes publication a griefing vector once MFA is re-armed.
**Fix:** remove the literal from docs/scripts (read it from env), rotate at the identity store, per-reviewer disposable users, and refuse known-demo credentials on non-isolated hosts.

### LSG8-M01 — MEDIUM · NEW · Ledger tenancy & immutability are not enforced at the line/entry level in the database
* **Location:** `journal.line` (`line_entry_id_fkey`, `line_org_id_fkey`, `line_account_id_fkey` are *single-column* FKs), `journal.entry` (`fiscal_period_id`/`fiscal_year_id` FKs), `journal.prevent_mutation()` / `prevent_line_mutation()`.
* **Evidence (Verified, PG 16.2, fresh load of HEAD, role `ledgersg_app`, files `audit_artifacts/t8.sql`, `t9.sql`):**
  * **T11** — inside org A's context, `INSERT` of two balanced lines (DR 7 / CR 7) into an *already-posted* entry **COMMITs**; the entry now has 4 lines. The deferred balance trigger only checks the sum; `trg_journal_line_immutable` fires on UPDATE/DELETE only.
  * **T8c** — in **org B's** context, a balanced line pair with `org_id = B` attached to **org A's** entry **COMMITs** (entry holds 2 org-B-tagged lines).
  * **T12** — an org-A line referencing **org B's account** commits (`journal.line.org_id <> coa.account.org_id` row count = 1). FK checks run as owner and bypass RLS.
  * **T13** — an org-A entry pointing at **org B's fiscal year/period** inserts (P95 closed only the *UPDATE* path of this class — see the trigger comment).
* **Held (for contrast):** unbalanced commit refused; UPDATE/DELETE of lines and entries refused; negative or two-sided amounts refused by `chk_debit_xor_credit`; `UPDATE/DELETE` on `audit.event_log` denied; RLS blocks cross-tenant reads and writes (T6/T6b/T7/T7b).
* **Impact:** none via the shipped API (the service layer never does this) — it needs SQL execution as the app role (SQLi, a service-layer defect, a compromised worker). But the PAD's "immutable GL" and "DB-enforced multi-tenancy" claims are then false for *inserts*, and an 5-year statutory ledger can be silently altered by appending balanced adjustments to a posted entry. Not previously reported (a regex search of `docs/*.md` and the schema comments found no match).
* **Fix (concrete; untested — validate on a copy first):**
  1. `ALTER TABLE journal.entry ADD CONSTRAINT uq_entry_id_org UNIQUE (id, org_id);` then `ALTER TABLE journal.line ADD CONSTRAINT fk_line_entry_org FOREIGN KEY (entry_id, org_id) REFERENCES journal.entry (id, org_id) NOT VALID;` → `VALIDATE`.
  2. Same pattern: `coa.account (id, org_id)` ← `journal.line (account_id, org_id)`; `core.fiscal_period/fiscal_year (id, org_id)` ← `journal.entry`.
  3. A `BEFORE INSERT` trigger on `journal.line` that refuses rows whose parent entry was created in an earlier transaction (e.g. compare the parent's `xmin` to the current xid, or add a deferred `sealed` flag) — pick the approach after testing xid-wraparound/freeze behaviour.
  4. Add T8c/T11/T12/T13 as permanent SQL regression rows beside the P222 gate.
* **Severity:** Medium (defence-in-depth gap against a doctrine-level claim). **Confidence:** Verified.

### LSG8-M02 — MEDIUM · NEW · Negative journal amounts return HTTP 500
* **Evidence (Verified live + source + DB):** `POST /{org}/journal-entries/entries/` with `debit:"-5"` / `credit:"-5"` → `500 {"error":{"code":"internal_error"}}`. `JournalLineCreateSerializer.validate()` (`apps/journal/serializers.py:34-52`) rejects only "both zero" and "both non-zero"; no `min_value`, so `-5/0` passes and the DB's `chk_debit_xor_credit` raises `IntegrityError` (reproduced at DB level, T8).
* **Impact:** a client-input error becomes a 500 (alerting noise, no actionable message). No data corruption — the DB held. 5-decimal input is correctly refused with 400.
* **Fix:** `min_value=Decimal("0")` on both fields (+ the sibling `DecimalField`s elsewhere — sweep them); regression test for `-5`.

### LSG8-M03 — MEDIUM · NEW residue of a "closed" row · `gst_dereg_date` is writable but unvalidated; unknown settings keys report success
* Report 4 LSG-M02 said the date was silently unwritable. P217 made it writable (**Verified live**: `updated_fields:["gst_dereg_date"]`) and added only "requires `gst_registered`" (`serializers/organisation.py:498-510`).
* **Verified live (scratch org, GST-registered 2026-01-01):** `PATCH settings/ {"gst_dereg_date":"2025-01-01"}` → **200** (date **before** registration); no check against outstanding/live returns; no F8 creation route exists (`create_f8_final` has **zero non-test callers** — Verified by grep). `PATCH settings/ {"totally_unknown_field":"x"}` → `200 "Settings updated successfully"` with `updated_fields: []` — report 4's "reject unknown keys" recommendation is **not** implemented, so the false-success class remains.
* **Impact:** an operator can record an impossible deregistration date and be told it succeeded; the final-return workflow still cannot start.
* **Fix:** validate `dereg ≥ reg_date`, no un-filed prior periods, step-up gated (it is on the gated list); reject unknown keys with 400; route `create_f8_final` behind a typed endpoint.

### LSG8-M04 — MEDIUM · Registered statutory-lifecycle redesigns remain open *(carried: LSG7-M01/M02/M03/M05, A3-M03/M04, LSG-M01/M03/M04/M05)*
Still open by the repo's own register ("each its own schema rung + ADR + dedicated wave"): **F7 supersession/expiry** (UNIQUE `(org_id, return_type, period_start, period_end)` — one F7 per period; a second `request-f7` call on my FILED scratch F5 returned the existing/next F7 object rather than a revision lineage — **Verified live**); **F8 retained-asset/Box 1–6 filing gate** (Reasoned, not re-tested); **payment evidence is one-shot** (the future-date bound *is* closed — Verified live; reconciliation/partial/over-payment is not); **UEN squat + existence oracle** (distinct "An organisation with this UEN already exists." still at `organisation_service.py:133,442` — Reasoned; not live-probed to avoid more residue). These are regulatory-fidelity gaps, not crashes. Keep them on the release gate for any real filing.

### LSG8-M05 — MEDIUM · A factor-less Owner can file a statutory return from COMPUTED with any reference *(carried: A3-M06 / LSG-M07)*
**Verified live (scratch org):** create F5 → `POST …/{id}/` (COMPUTED) → `POST …/file/ {"filing_reference":"ARBITRARY-REF-1"}` → **200 `FILED`** (status `filed_late:true`, `days_late:229`), no review step, no second approver, no step-up (account has no MFA). State-machine guards **held**: DRAFT → refused ("compute first"); re-file → `return_already_filed`; F7 on unfiled → refused. The four-eyes knob exists (P208) but defaults off — by the owner's recorded decision.
**Recommendation:** default `require_review_before_filing=true` and MFA for Owner/Admin on any org with `gst_registered=true`; validate `filing_reference` format (IRAS acknowledgement shape) or label it "operator-entered, unverified".

### LSG8-M06 — MEDIUM · NEW · "Fail-open" audit emission is not fail-open at the database layer (the mechanism behind the P221 regression)
* **Evidence:** `AuditEventLog.emit()` (`apps/core/models/audit_event_log.py`) executes `SELECT audit.append_event(...)` on a plain cursor inside `try/except Exception` with **no savepoint**. Under `ATOMIC_REQUESTS` + the tenant middleware's `transaction.atomic()`, any DB error inside the writer (CHECK violation on an unknown/merged word, whitelist `RAISE`) puts the *outer* transaction in the aborted state. **Verified at DB level (T10):** after `append_event` raised, the next statement failed with `current transaction is aborted, commands ignored until end of transaction block`. The Python `except` swallows the exception but cannot un-abort the transaction. (The Django-path consequence is **Reasoned**, not run.)
* **Real-world proof:** P221 (`5a7f74ad`) shipped the fused literal; every `MFA_DEVICE_LOCKED`/`IGDS_APPROVAL_WITHDRAWN` emit would have CHECK-failed. It passed 3,842 tests and was caught only by the owner's external fresh-load run (`ea8dde5f`), which fixed 1 of 7 sites; P222's gate found 6 more.
* **Why the P222 gate is necessary but not sufficient:** it pins the *vocabulary*; it does not protect the *transaction* from the next emitter bug.
* **Fix:** wrap the non-critical branch in `with transaction.atomic():` (a savepoint) so a failed emission rolls back only itself; add a test that a deliberately invalid action in a non-critical emit leaves the surrounding transaction usable.

### LSG8-L01 — LOW · PUBLIC keeps EXECUTE on 7 of 8 SECURITY DEFINER functions
**Verified (catalog):** P220 revoked PUBLIC on `core.resolve_enforced_mfa_bindings` only (`public=f, ledgersg_app=t`). `audit.append_event`, `audit.log_change`, `core.claim_webauthn_credential`, `core.list_organisation_ids`, `core.list_overdue_breach_org_ids`, `core.purge_expired_pdpa_tokens`, `gst.list_inflight_transmission_pairs` still hold PUBLIC EXECUTE. All eight **do** pin `search_path` (good). Three are cross-tenant enumerators (all org ids; orgs with overdue PDPC breaches; in-flight Peppol pairs) by design for workers.
**Fix:** `REVOKE EXECUTE … FROM PUBLIC; GRANT … TO ledgersg_app` for the remaining seven; add the census to the P220 gate.

### LSG8-L02 — LOW · P220's argument-binding closes the accidental class, not the hostile-SQL class
**Verified (DB):** with `app.current_user_id` = A, asking for B's bindings → **0 rows** (binding arm works); with GUC = B → 1 row; with **NULL GUC → 1 row** (trusted-caller path, by design). A caller who can run SQL as the app role can set/clear the GUC themself (`set_config`), so the resolver (like RLS) is only as strong as the app's SQL-execution boundary. This is inherent to the GUC model; document it rather than claim "an injection as the app role can no longer enumerate".

### LSG8-L03 — LOW · Assurance wording and corpus size
The status surfaces assert absolute posture ("Defense-in-Depth", "4-Layer Auth", "immutable GL") while LSG8-M01 shows INSERT-side gaps; `README.md` ≈ 507 KB, `CLAUDE.md` ≈ 224 KB, single-paragraph changelog entries of several thousand characters make independent review and drift control harder. **Fix:** state boundaries ("immutable against UPDATE/DELETE; INSERT-side sealing pending"), and split narrative history out of the current-status docs.

### Informational
* **LSG8-I01** — `chk_box18_net`/`chk_box20_total` contain an escape clause (all-zero Box 18/19/20 passes any Box 8), so on non-IGDS returns the checks are effectively vacuous — the live demo F5 has Box 8 = 117.00 and Box 18/20 = 0 and satisfies them. Intentional for `igds_section: not_applicable`, but the constraint names overstate protection.
* **LSG8-I02** — `GET /health/` publishes the full `build_sha` (useful provenance; minor fingerprinting).
* **LSG8-I03** — Demo account is currently MFA-less (see H02); re-arming it re-opens the lock-griefing vector.
* **LSG8-I04 (positive controls, Verified live)** — see §6.2.

---

## 4. MFA assessment

| Control | Evidence | Confidence |
|---|---|---|
| TOTP secrets sealed with an envelope key; dev profile pins a throwaway MFA/AP key in-repo (`development.py:34,37`) | source | Verified (read) — the live host therefore has a **repository-known envelope key** (carried LSG-M09, open) |
| Step-up registry: `STEP_UP_SCOPES` = 12; `STEP_UP_STAMPED_SCOPES` stamped for the whole registry (P218) | `mfa_service.py:941-975` | Verified (read) |
| Step-up call sites present on filing, amend, payments, role grants, deactivation, passkey removal, exports, org PATCH, bank details | grep of `require_step_up(` | Verified (read) |
| Confirm-enrolment and deactivation call `blacklist_all_user_tokens` (closes A3-L02) | `mfa_service.py:561-590, 645-655` | Reasoned |
| Policy resolver: GUC-bound, PUBLIC revoked | DB behavioural controls A/B/C (§3 L02) | **Verified** |
| Operator-unlock audit is `critical=True` (closes LSG-L03's fail-open leg) | `mfa_unlock_totp_device.py` | Reasoned (atomic enclosure not re-traced) |
| Audit words for MFA events present in the live CHECK | vocabulary census | **Verified** |
| Login: wrong-password vs unknown-user → identical 401 body and ≈1.04–1.07 s latency | live | **Verified** |
| Registration is anti-enumeration ("If this address is new…") and enforces a 12-char minimum with a common-password list | live | **Verified** |
| Live TOTP/WebAuthn/recovery lifecycle, lockout ladder, replay refusal | — | **Unverifiable here** (account factor-less; I did not arm a factor on the shared account after the prior incident in report 3 §0.1) |
| Login throttling on the live host | 12/12 bad logins → 401, no 429 | **Verified** (dev budget — H01) |

---

## 5. GST assessment

* **Independent oracle (Verified live):** demo org — 11 SALES_INVOICEs (net 1,500.00, GST 135.00, all `SR`) and 1 credit note (net 200.00, GST 18.00, linked to INV-00001), all dated 2026-01-01. Oracle: Box 1 = 1,500 − 200 = **1,300.00**, Box 6 = 135 − 18 = **117.00** (9 % × 1,300). Live F5 (Jan 2026): `box1 = 1300.0000`, `box6 = 117.0000`, `box8 = 117.0000`, `box13 = 1300.0000`. **Exact match.** `documents/summary` now reports `total_outstanding = 1417.00`, `overdue_count = 11` (credit note no longer counted) — **closes A3-M01 (Verified)**.
* **Schema controls (Verified):** `UNIQUE(org_id, return_type, period_start, period_end)`; `chk_box4_total`, `chk_box8_net`, `chk_box13_nonnegative` for FILED/AMENDED; `trg_gst_return_statutory_immutable` allows only FILED→AMENDED(+notes/declaration) and the one-shot payment columns; DELETE of FILED/AMENDED refused at trigger depth ≤ 1; `trg_gst_return_period_overlap` is org-serialised. *Note:* the DELETE refusal is intentionally bypassed for cascades (`pg_trigger_depth() > 1`), so an org-level cascade deletes statutory rows — confirm that matches the 5-year retention policy.
* **Lifecycle (Verified live, scratch org):** created F5 (12 periods generated), DRAFT-file refused, COMPUTED-file allowed (M05), double-file refused with the amendment hint, F7 on unfiled refused, F7 on filed allowed, future-dated payment refused ("cannot be in the future").
* **IGDS (Verified):** settings PATCH without a reference → 400 with the Comptroller-approval message; DB `chk_igds_evidence` refuses `igds_approved=true` with no reference; `chk_igds_requires_gst` refuses approval on a non-GST org; every read carries `igds_verification: "declared"`. **Closes A3-M05/LSG-M06/LSG7-M04.**
* **Regulatory caveat:** I did not re-derive current IRAS box semantics from primary sources this round; regulatory conclusions are carried from the four prior reports' §5 and the repo's own IRAS notes.

---

## 6. Live scenario E2E log (UTC 2026-12-15)

### 6.1 Scenarios & outcomes

| # | Scenario | Expected | Observed | Result |
|---|---|---|---|---|
| E1 | `GET /health/`, `/api/v1/health/` | 200 healthy | 200, `build_sha bb420eb8…`, DB connected | PASS |
| E2 | `http://` API/web | redirect to HTTPS | API 200 plaintext; web 308 → `http://…` | **FAIL** (H01) |
| E3 | Unknown API route | JSON 404 | Django technical 404 HTML | **FAIL** (H01) |
| E4 | `/admin/login/` | blocked in prod | 200 | **FAIL** (H01) |
| E5 | Unauth / bad-signature / foreign-org access | 401 / 401 / 403 | 401 / 401 / 403 | PASS |
| E6 | Login `demo@ledgersg.sg` with the supplied password | 200 | 200, access (3,600 s) + HttpOnly refresh cookie, **no `Secure`** | PASS (+H01) |
| E7 | Login wrong-password vs unknown user | indistinguishable | same body, 1.07 s vs 1.04 s | PASS |
| E8 | 12 rapid bad logins | throttle (prod: 10/min/IP) | 12 × 401, no 429 | **FAIL** (dev budget) |
| E9 | Offline JWT signature vs repo-published keys | no match | **match** | **FAIL** (C01) |
| E10 | Weak password / common password registration | refused | `password1234` → 400 "too common"; second probe accepted (anti-enumeration message) | PASS |
| E11 | Demo summary figures | 1,417.00 / 11 | 1,417.00 / 11 | PASS (A3-M01 closed) |
| E12 | Demo F5 vs oracle | equal | equal to the cent | PASS |
| E13 | Settings read: IGDS label | `declared` | `declared` | PASS |
| E14 | Scratch org: manual DR 6000 / CR 3000 (opening capital) | 201 | **201** | PASS (M07 closed) |
| E15 | Unbalanced / RE-3100 / 5-dp / date outside FY journal | 400 / refused / 400 / 400 | 400 / `system_control_account` / 400 / 400 | PASS |
| E16 | Negative-amount journal | 400 | **500** | **FAIL** (M02) |
| E17 | HTML in narration | stored as data, JSON-encoded | stored verbatim in JSON | PASS (output encoding is the client's duty; not browser-tested) |
| E18 | IGDS approve without evidence | 400 | 400 evidence message | PASS |
| E19 | `gst_dereg_date` earlier than registration | 400 | **200** | **FAIL** (M03) |
| E20 | Unknown settings key | 400 | 200 "updated successfully", `updated_fields: []` | **FAIL** (M03) |
| E21 | File DRAFT / re-file / F7 on unfiled / future-dated payment | refuse | refused ×4 | PASS |
| E22 | File from COMPUTED, arbitrary reference | (policy) | **200 FILED** | **FINDING** (M05) |

### 6.2 Positive controls observed
Cross-tenant guard (403), signature validation (401), enumeration-resistant login/registration, deferred double-entry balance check, 4-dp precision enforcement, RLS fail-closed on missing GUC, audit append-only, IGDS evidence, step-up scope stamping (source), schema census parity, and the P222 vocabulary gate's coverage (independently re-derived by me: 39 words, none merged).

### 6.3 Residue left on the live mirror (all labelled `zz-audit` / `ZZ-AUDIT`)
* Scratch organisation `ZZ-AUDIT-SCRATCH-1797339259 (safe to delete)` (id `97c1068c-90de-4725-a970-e6bc253f8d1c`, owned by the demo user) containing: 3 manual journal entries (one with an HTML-looking narration), a `gst_dereg_date` of 2025-01-01, 12 generated F5 periods of which **one is FILED** (reference `ARBITRARY-REF-1`) and one **F7 DRAFT**. FILED rows are by design not deletable — remove the whole organisation via the operator re-seed/psql path.
* Three **unverified** accounts: `zz-audit-weak2-…`, `zz-audit-a-…`, `zz-audit-b-…@example.test`.
* Two successful demo logins, one failed demo login, twelve failed attempts for `throttle-test-zz@example.test`. **The demo organisation itself was only read.** I did not arm MFA or attempt any no-code TOTP probe on the shared Owner.

---

## 7. Prior-report reconciliation (reports `_1` … `_4`)

The four reports overlap heavily; I reduced them to **23 distinct root issues** and re-tested each at HEAD.

| # | Root issue (IDs across reports) | Status | Evidence |
|---|---|---|---|
| 1 | JWT key published (C-01 / A3-C01 / LSG-C01 / A-01) | **OPEN** (owner: ignored) | §3 C01 — Verified |
| 2 | Dev serving on public tunnel (H-01 / A3-H01 / LSG-H01 / A-02) | **OPEN** (owner: ignored) | §3 H01 — Verified |
| 3 | Published Owner credential (H-02 / A3-H02 / LSG-H02 / A-03) | **OPEN** (worse: 142 files, account factor-less) | §3 H02 — Verified |
| 4 | F7 supersession / 14-day expiry (M-01 / LSG-M01 / B-01) | **OPEN** (registered) | M04 — Verified partly |
| 5 | F8 public route + dereg date (M-02 / LSG-M02) | **PARTIAL** — date now writable; no validation, no route, unknown-key false success | M03 — Verified |
| 6 | F8 retained-asset filing gate (M-02 / LSG-M03 / B-02) | **OPEN** | not re-tested — Reasoned |
| 7 | Payment evidence one-shot/unreconciled (M-03 / A3-M03 / LSG-M04 / B-03) | **PARTIAL** — future-date bound closed; reconciliation open | Verified live |
| 8 | IGDS evidence-free declaration (M-04 / A3-M05 / LSG-M06 / B-04) | **CLOSED** | Verified live + DB |
| 9 | UEN squatting / existence oracle (M-05 / A3-M04 / LSG-M05 / B-05) | **OPEN** (registered) | source — Reasoned |
| 10 | Maker-checker & immediate MFA optional (M-06 / A3-M06 / LSG-M07 / B-06) | **OPEN** (owner decision) | M05 — Verified |
| 11 | Manual-journal guard blocks opening equity (M-07 / A3-M02 / LSG-M08 / B-07) | **CLOSED** | Verified live (201; 3100 still refused by design) |
| 12 | Only 2/12 step-up scopes stamped (L-01 / A3-L05 / LSG-L01 / C-01) | **CLOSED** | source — Verified (read) |
| 13 | MFA resolver arg-trust + EXECUTE (L-03 / A3-L04 / LSG-L02 / C-02) | **CLOSED** (see L01/L02 caveats) | Verified (DB) |
| 14 | Blanket `IntegrityError` → "UEN exists" (L-02 / A3-L03 / LSG-L04 / C-03) | **CLOSED** | source/changelog — Reasoned |
| 15 | Operator-unlock audit non-atomic (LSG-L03) | **CLOSED** | `critical=True` — Reasoned |
| 16 | Documents summary mis-statement (A3-M01) | **CLOSED** | Verified live |
| 17 | Credit note vs DRAFT original (A3-L01) | **CLOSED** | source (`document_service.py` status allow-list) — Reasoned |
| 18 | Arming MFA keeps old sessions (A3-L02) | **CLOSED** | `blacklist_all_user_tokens` at confirm — Reasoned |
| 19 | Security notifications inert on mirror (A3-L06 / LSG-L05 / C-05) | **OPEN** (console email by posture) | source |
| 20 | MFA/AP envelope keys repository-known (LSG-M09) | **OPEN** (dev profile) | `development.py:34,37` — Verified (read) |
| 21 | Assurance wording outruns evidence (L-04 / LSG-L06 / I-03) | **PARTIAL** | L03 |
| 22 | MFA lock griefing via published password (C-04) | **OPEN** (latent; account factor-less now) | source |
| 23 | Informational: build_sha exposure, robots index, GST-number checksum, SPA client-side gating | **OPEN** | I02; others carried |

**Roll-up: 9 closed · 3 partial · 11 open.** The repo's claim that "the four reports' rows are all closed/ignored/registered" is **accurate as bookkeeping** (every open row is explicitly ignored or registered), but several "closed" rows leave residue (#5, #7, #13) and the "ignored" rows are release-blocking for anything beyond a throwaway demo.

---

## 8. Review-dimension coverage (Mode C)

| Dimension | Coverage / result |
|---|---|
| Correctness | F5 oracle exact; journal/GST state machines; M02, M03 defects |
| Security | C01, H01, H02, M01, L01, L02; cross-tenant API controls held |
| Data integrity | Schema census, constraints, triggers, RLS, **M01** |
| Error handling | M02 (500), M03 (false success), M06 (transaction poisoning) |
| Performance | Not assessed (no load test); N+1 gates claimed by repo — not verified |
| Testing | Not executed; the P221 miss shows count-based gates are blind to execution-only faults |
| Maintainability | L03 |
| Consistency | Vocabulary single-source verified across 7 CHECK sites only through the live final constraint |
| Dependency health | **Not assessed** (`npm audit`/`pip-audit` not run) |

---

## 9. Prioritised remediation

**P0 (same day, if the host stays public):** gate both hostnames with Cloudflare Access; replace the JWT/envelope keys with environment secrets, rotate, revoke refresh tokens; re-arm MFA on the Owner or retire the shared credential; delete the scratch org/accounts in §6.3.
**P1 (statutory / integrity):** composite-FK + append-seal for `journal.line` (M01) with permanent regression rows; serializer lower bound (M02); `gst_dereg_date` validation + unknown-key 400 + F8 route (M03); savepoint around non-critical audit emits (M06); default four-eyes/MFA for GST-registered orgs (M05).
**P2 (assurance):** REVOKE PUBLIC on the 7 definers (L01); document the GUC-trust boundary (L02); trim status docs (L03); execute the repo's own gates (`run_z_sandbox_tests.sh`) on a Python-3.12/PG-17 host and attach output; run `npm audit`/`pip-audit`.

**Acceptance evidence to require:** (a) the four SQL scenarios T8c/T11/T12/T13 fail with `ERROR` on a fresh load; (b) negative-amount journal → 400; (c) dereg-before-registration → 400; (d) tokens signed with each published key → 401; (e) `http://` → 301 `https://`, refresh cookie `Secure`; (f) a non-critical emit with an invalid action leaves the request transaction usable.

---

## 10. Pre-mortem

| Failure mode | Status |
|---|---|
| Real customer data placed on the mirror | **Unmitigated** (C01/H01/H02) |
| A future vocabulary edit repeats the fused-literal bug | Vocabulary gated (P222); transaction poisoning still possible (M06) |
| An application defect writes cross-tenant lines | DB will accept it (M01) |
| Operator records an impossible deregistration | Accepted silently (M03) |
| Sole Owner files a wrong return | Allowed without review (M05); amendment path exists |
| Reviewer loses the shared MFA factor again | Currently N/A (no factor); returns when re-armed (H02) |

---

## 11. Final determination

* **Schema at HEAD — no regression:** v1.2.67 loads, census and vocabulary match, resolver/IGDS/MFA words are intact, and I re-derived the P222 gate's key property independently (**Verified**). The one historical regression (P221 fused literal) is fixed and gated.
* **MFA — sound design; live lifecycle unverified** (factor-less account).
* **GST — arithmetic and state machine verified; statutory-lifecycle redesigns and governance defaults still open.**
* **Release: NO-GO** for anything beyond a throwaway demo until P0 is done. For the demo role, the fastest risk reduction is Cloudflare Access plus an environment-injected signing key.

## Appendix A — Decisive locations
`docker/run_z_sandbox_tests.sh:59` · `docker/docker-compose-z-dev-sandbox.yml:29-37,193-238` · `config/settings/development.py:34,37` · `apps/journal/serializers.py:34-52` · `apps/core/serializers/organisation.py:458,494-510` · `apps/core/models/audit_event_log.py` (`emit`) · `apps/core/services/mfa_service.py:941-975` · `apps/gst/services/return_service.py:2438` (`create_f8_final`, no non-test caller) · `database_schema.sql`: `journal.line` FKs, `journal.prevent_mutation()`, `gst.prevent_filed_return_mutation()`, `chk_event_log_action` (7 sites), `chk_igds_evidence`, `core.resolve_enforced_mfa_bindings`.

## Appendix B — Method & artefacts
Skills applied: `code-review-and-audit` (Mode/phase structure, severity matrix), `verification-and-review-protocol` (Iron Law: no claim without executed evidence), `security-and-hardening`, `webapp-testing`/`e2e-testing-lessons` (scenario design). The skill's Python orchestration scripts were **not** run (Python 3.12 stack unavailable); the native-CLI fallback (grep/catalog/SQL/HTTP) was used instead, as that skill prescribes.
Reproduction harness: `audit_artifacts/seed.sql`, `tests.sql`, `t8.sql`, `t9.sql` (load the schema with `psql --set=app_password=<pw> -f database_schema.sql` into a fresh DB, run `seed.sql`, then the test files; `SET ROLE` persists across `COMMIT`, so `RESET ROLE` between scenarios). No secrets or tokens are contained in this report or the artefacts.
