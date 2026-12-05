# LedgerSG Remediation Plan P96 — The Historical-Rate Truth (the `resolve_rate(code, date)` Seam) + the Exact Balance (the 6990 Rounding Line + the Trigger's Tolerance Removal) + the Privilege Seam (the Actor-Hierarchy Guards + the Membership Audit Trail) + the PDF's Per-Line Rate + the Settings Hygiene Trio

**Date:** 2026-12-05 (session 211/212)
**Inputs:** the two independent audit reports (`Independent_Code_Review_Audit_Report_2026-12-05_1.md` A10/A09/A13/A16/A17/M-01, `..._2.md` H-01/L-02/L-05/M-05) + the P95 report's forward register (§5)
**Prior:** P95 (`e5856038`, pushed; the app-role serving switch + schema v1.2.6)
**Doctrine:** every finding re-verified in code BEFORE this plan was written; every fix lands RED-first (the failing test precedes the implementation); the SQL-First architecture (no migrations — the schema is `database_schema.sql`); the corpus gates move WITH the truth.

## 0. The environment + the baseline (re-verified this session)

The sandbox recycled (processes only — files survive); the runbook restart walked:
PG 17 (idempotent `docs/setup_pg_z.sh`) · Redis 7.2.5 (daemonized, the
`/home/z/redis` build) · both dev servers (the repo's `scripts/daemonize.py`)
· `git pull --ff-only` (`0859655d` = the user's `docs/session_211.md` log —
the only intervening remote change). **Baseline, all green BEFORE any
change:** pytest **1467P/0F/0S** · vitest **845/845 (101 files)** · tsc 0 ·
eslint 0 · ruff-mechanical + lint-scripts 0 · mypy ratchet **OK (597/823)**
· env sweep **zero drift** · mobile-nav **17/17** + translate PASS (the
33rd consecutive sprint, no TailwindCSS v4 bug) · rls_smoke **13/13 as
`ledgersg_app`** · e2e:full **63/63**.

## 1. The audit validation (every register item, in code, TODAY)

**CONFIRMED (fixed this sprint):**

- **A10/H-01 — the rate seam.** The create-line path IS effectivity-guarded
  (`document_service.py:425`, a prior sprint's B-3/H-04 fix — the auditor's
  "no effectivity use" claim is stale THERE). But: (a) the calculate view
  (`gst/views.py:288` + `DocumentGSTCalculationSerializer`) resolves NOTHING
  — a client-supplied `default_rate` (serializer default `0.09`) silently
  applies to every line that omits a rate, for ANY date including back-dated
  documents (the historical-rate lie the audit names); (b) the credit-note
  cap estimator (`document_service.py:846`) reads whatever rate row the
  client's `tax_code_id` carries with NO `is_effective` check (the stale-row
  estimate); (c) no single `resolve_rate(code, date)` seam exists — three
  hand-rolled lookups, three truths. **Verified** in code; the frontend never
  calls the calculate endpoint (only `api-client.ts:518` defines it) — the
  serializer extension is UI-invisible.
- **A17 — the balance tolerance.** `journal.validate_balance`
  (schema L1746-1769) sums `base_debit`/`base_credit` with a
  `v_diff > 0.0001` tolerance. `create_entry` rounds EVERY line's base at
  4 dp (`money(debit * line_rate)`, `journal_service.py:339-340`) — an
  AR-line base of `money(total_incl × rate)` vs `Σ money(line_i × rate)` +
  `money(gst × rate)` diverges by up to n×0.00005; the auditor's simulation
  max 0.0003 (> tolerance) means multi-line FX postings can FAIL AT COMMIT.
  The CoA already seeds **6990 Rounding Difference** (`seed_default_chart_of_accounts`)
  — the rounding line needs NO new account. **Verified.**
- **A09 — the privilege seam.** `membership_service.invite_member /
  change_member_role / revoke_membership` receive NO actor at all; the views
  gate on `CanManageUsers` — an Admin (can_manage_users, not Owner) can
  assign the **Owner** role to themselves (the audit's hostile-takeover
  scenario). The last-Owner guard exists (revoking the LAST Owner raises
  `last_owner`) — the hierarchy does not. **Verified** (30 membership tests
  are the living contracts).
- **A13 (the membership half) — the audit trail.** Every membership
  mutation ends in `logger.info(...)` ONLY — no `AuditEventLog.emit` call;
  privileged tenant changes (who became Owner, who was revoked) are absent
  from the immutable log. The seam exists (`AuditEventLog.emit`,
  `audit_event_log.py:81` → `audit.append_event`, SECURITY DEFINER writer). **Verified.**
- **A16 — the PDF's per-line rate.** The line table's Tax column renders
  `{{ line.tax_code.code }}` only (`invoice_pdf.html:159`) — the code, never
  the RATE; Reg 11 mixed-rate invoices cannot show which supplies carry
  which treatment. (The auditor's "no tax code either" is stale — a prior
  sprint added the code column; the rate half stands.) **Verified.**
- **M-01 — the SECRET_KEY default.** `base.py:23`
  (`default="django-insecure-change-in-production"`). The prod/service gates
  reject it; the default itself stays. **Verified.**
- **L-02 — testing CORS.** `testing.py:138` `CORS_ALLOW_ALL_ORIGINS = True`
  (+ credentials upstream) — a mis-booted host inherits it. **Verified.**
- **L-05 — dev hosts.** `development.py:28`
  `ALLOWED_HOSTS = ["localhost", "127.0.0.1", "*"]` — the wildcard makes the
  explicit loopback entries decorative. **Verified.**
- **M-05 — the sequence proof.** `core.get_next_document_number` IS atomic
  (SELECT … FOR UPDATE + UPDATE in ONE plpgsql call — duplicates are
  structurally impossible); what is missing is the PROOF (a concurrency
  stress test). **Refuted as a defect, registered as a proof.**

**REGISTERED FORWARD (validated, deliberately not executed — see §5):**
A02's GL half (the RC self-assessment postings) · A11 (F5 Boxes 16–21 schema
+ 9–12/15 capture + whole dollars) · A14 (password reset / MFA) · A15/H-02
(AP-secret envelope encryption + the base-URL allow-list — the key-management
design deserves its own sprint; the URL is operator-env, not tenant-input) ·
A18 (number-at-approval — a lifecycle contract change) · A20 (CSP
enforcement rollout) · the H-03 dedupe remainder · M-02/M-03/M-04/M-06/M-07/M-08 ·
L-04 · the `ruff format` sweep (**213 files fail `make format-check`
PRE-EXISTING — line-length 100 confirmed in pyproject; not a P95/P96
regression; a 213-file mechanical diff would bury intent — registered as
its own batch, like the E501 register before it**).

## 2. The plan (TDD, RED-first)

### T1 — A10/H-01: the `resolve_rate` seam (the historical-rate truth)

- **The seam:** `TaxCodeService.resolve_rate(org_id, tax_code_id, on_date)
  -> Decimal` — loads the org-or-system row, `is_effective(row, on_date)`
  (raise `ValidationError` naming code+date when false), returns the row's
  rate. ONE resolver; the dated row is the only rate source.
- **The calculate view fix:** `DocumentGSTCalculationSerializer` gains
  optional `issue_date` (default: today) and per-line optional
  `tax_code_id`. A line carrying `tax_code_id` resolves its rate
  server-side; a client-sent `rate` that DISAGREES with the resolved rate
  → 400 (fail closed on mismatch); the silent-9% path dies for code-carrying
  lines. Lines without a code keep the explicit-rate/default-rate contract
  (pure-arithmetic previews — no UI callers exist).
- **The estimator fix:** the credit-note cap estimator routes its lookups
  through the SAME resolver (the dated rate, the ineffective row rejected).
- **RED tests (`tests/gst/test_resolve_rate_seam_p96.py`):** a back-dated
  2023 invoice preview resolves 8% from the dated row (2024+: 9%);
  an ineffective code/date pair → `ValidationError` naming both; a
  client rate ≠ resolved rate → 400; the estimator uses the dated row
  (a stale row's rate no longer mis-estimates the cap).

### T2 — A17: the exact balance + the 6990 rounding line (schema v1.2.7)

- **`journal_service.create_entry`:** after the line loop, sum the created
  lines' `base_debit`/`base_credit`; a residual ≠ 0 appends ONE rounding
  line to **6990 Rounding Difference** (`_resolve_control_account(code="6990",
  names=("Rounding Difference",))` — the seeded account, no CoA change),
  posted in the org's base currency at rate 1 (`base_debit`/`base_credit`
  = the residual's side; `debit`/`credit` = the residual), described
  `FX rounding for {entry}`. SGD entries (rate 1, exact money) get NO line.
- **Schema v1.2.7:** `validate_balance` drops the 0.0001 tolerance —
  `v_diff <> 0` RAISES (exact equality; NUMERIC sums are exact decimal).
  Banner + §13 ladder + §20 changelog rung + every version pin moves.
- **RED tests (`tests/journal/test_exact_balance_p96.py` + the schema
  gate):** an FX entry whose per-line 4 dp rounding produces a residue
  COMMITS with the rounding line (Σbase_debit == Σbase_credit EXACTLY);
  the deliberately-unbalanced entry (100.0001/100.0000 — the audit's P7)
  now RAISES at commit; a 3-line JPY document posts without the old
  tolerance; the SGD path adds no rounding line.

### T3 — A09: the actor-hierarchy guards (the privilege seam)

- **The rank model:** Owner(name=Owner, can_manage_users) = 3 ·
  can_manage_users = 2 · else 1 (derived from the seeded shapes; no schema
  column).
- **The guards (service layer — the actor param threads from every view):**
  `invite_member`/`change_member_role`/`revoke_membership` receive the
  actor's membership; assigning/revoking a role ABOVE the actor's rank →
  `ValidationError` (only an Owner touches the Owner role); the target of
  a change/revoke OUTRANKS the actor → denied. The last-Owner guard stays.
  The email-invitation dispatch path (P89) carries the same guard.
- **RED tests (`tests/core/test_role_hierarchy_p96.py`):** Admin
  self-promotes Owner → denied; Admin invites an Owner → denied; Admin
  changes/removes an Owner → denied; Owner grants/demotes Owner (with a
  second Owner) → OK; Admin manages Member/Admin → OK; the P87/P89
  endpoints still pass for the demo Owner (the e2e members journey).

### T4 — A13: the membership audit trail

- Every membership mutation (`invite` / `accept` / `revoke` / `change_role`
  / the email-invitation grant+claim) emits `AuditEventLog.emit(...)`
  (action `membership_invite|accept|revoke|role_change`, entity
  `core.user_organisation`, the org-source anchor, old/new role payloads)
  — the immutable log gains the privileged-change records the audit
  demands. The emission never fails the mutation (the helper's contract).
- **RED tests (`tests/core/test_membership_audit_trail_p96.py`):** each
  mutation leaves an `audit.event_log` row with the right action/entity
  shape (query as the audit reader); the role_change row carries
  old/new role data.

### T5 — A16: the per-line rate on the tax-invoice PDF

- `invoice_pdf.html`'s Tax cell renders `code + rate` (e.g. `SR (9%)`;
  zero-rated/exempt codes render their code at their rate — the Reg 11
  mixed-rate evidence), and the line gains its GST amount column
  (`line.gst_amount`).
- **RED tests (`tests/invoicing/test_pdf_line_rate_p96.py`):** a mixed-rate
  document's rendered HTML carries `SR (9%)` AND `ZR (0%)` per line + the
  per-line GST amounts (the P95 PDF-content test pattern).

### T6 — M-01 + L-02 + L-05: the settings hygiene trio

- `base.py`: `SECRET_KEY = config("SECRET_KEY")` — no default; the dev and
  testing settings set their own explicit, clearly-labelled throwaway keys
  (`.env.example` already carries SECRET_KEY — the sweep stays zero-drift).
- `testing.py`: `CORS_ALLOW_ALL_ORIGINS = False` +
  `CORS_ALLOWED_ORIGINS = ["http://localhost:3000", "http://127.0.0.1:3000"]`
  (the e2e origin — explicit, never allow-all).
- `development.py`: `ALLOWED_HOSTS = ["localhost", "127.0.0.1"]` (the
  wildcard dies; dev stays loopback — L-05's fix).
- **RED tests (`tests/security/test_settings_hygiene_p96.py`):** base
  raises without SECRET_KEY (env unset → ImproperlyConfigured-class);
  the testing profile's CORS origins are explicit localhost; the dev
  ALLOWED_HOSTS carry no wildcard.

### T7 — M-05: the sequence concurrency proof

- `tests/invariants/test_document_sequence_concurrency_p96.py`: 8 threads ×
  25 allocations through `core.get_next_document_number` (each thread its
  own connection) → 200 UNIQUE, contiguous numbers — the atomicity proof
  the audit asked for (the function is already correct; the test pins it).

## 3. The verification gate (POST-change, the full table)

pytest (full suite, ×2) · vitest 845 · tsc/eslint 0 · ruff-mechanical +
lint-scripts 0 · mypy ratchet (597, shrink-only) · format-check (the 213
pre-existing register stays REGISTERED — documented, not swept) · env sweep
zero-drift · mobile-nav 17/17 + translate · rls_smoke 13/13 as `ledgersg_app`
· e2e:full 63/63 · the schema-doc-truth gate (v1.2.7) · the corpus-truth
gate (backend 1467+N, badge 2375+N) · the Docker stack gates (P93/P94/P95 —
unchanged; the compose review pass documented in §4).

## 4. The Docker pass (the user brief — the backend container stack)

The P95 least-privilege stack (app-role serving, loopback-only 5432/6379,
authenticated Redis, env-driven secrets, digest-pinned images, the
`.docker.env` orchestrator v2.2.0) is RE-AUDITED against the brief; any
gap found is fixed, else the honest register entry stands (the live
build-and-boot proof needs a daemon-equipped host — this sandbox has
none; the P93/P94/P95 static gates + the health self-test remain the
ceiling here).

## 5. The deferred register (unchanged + this sprint's additions)

The P95 register (A02-GL, A11, A14, A15/H-02, A18, A20, H-03-dedupe,
M-02/03/04/06/07/08, L-04, the SECURITY DEFINER read functions, the F-13
third rail, the live Docker proof) carries forward, PLUS: the `ruff
format` sweep (213 files, pre-existing) — one mechanical batch, its own
commit, never mixed with semantic work.
