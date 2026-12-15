# REMEDIATION PLAN — P217 — 2026-12-15 (session 439)

## The invoicing-truth + settings-surface wave — the four 2026-12-15 audit reports (`docs/Independent_Code_Review_Audit_Report_2026-12-15_{1..4}.md`) validated at the live tree `cd0b02e0` with the full baseline matrix green (pytest 3791/3791 · vitest 1314/1314 · e2e:full 86/86 first-run clean · the mobile-nav family 13/13 live under per-run credentials — the Tailwind v4 `translate` compiled-contract row + axe green, NO TailwindCSS v4 bug, the fifth consecutive live proof; ruff ×1 0 · mypy product 0/0 · rls_smoke 17/17 · tsc 0 · eslint 0 · the corpus gates 31/31 · the env sweep zero drift), their five actionable code-level residuals closed TDD-first + the standing gate that pins them

The head: this session's directive (the owner's 2026-12-15 continuation
instruction) re-validated the FOUR 2026-12-15 audit reports against the
freshly-rebuilt live tree (the §1–§7 sandbox-rebuild path walked in full:
`setup_pg_z.sh`, the roles + both databases + the schema load [42/141 the
house census on BOTH], the grants + the P199 statutory REVOKEs, the
`--set app_password` seam, Redis 7.2.5 built from source, the venv [Python
3.12.16 / Django 6.0.11], `npm install` + the matching chromium-1208, the
`.env` files verbatim from `.env.example`, the framework migrate, the
canonical substrate bootstrap, both dev servers up [backend healthy,
demo login 200, web 307]). The validation verdict:

- **The dev/demo posture family (the four reports' C-01/H-01/H-02/A3-C01/
  A3-H01/A3-H02/LSG-C01/LSG-H01/LSG-H02/A-01/A-02/A-03 rows) is IGNORED
  per the owner's standing instruction** — the z_sandbox dev environment
  (`https://ledgersg.jesspete.shop` + `https://ledgersg-api.jesspete.shop`,
  the Cloudflare Tunnel maps of the z_sandbox container test environment)
  and the demo credentials are intentionally deployed as a testing and
  development/demo environment; no dev-env setting, key, credential or
  posture change this wave. The one consequence for THIS repo: the demo
  account's TOTP lockout residue (audit report 3's §0.1 incident — the
  reviewer armed a factor and lost it) is an OPERATOR remediation on the
  shared host (the documented psql UNLOCK/re-seed), not a code change —
  this repo's `mfa_unlock_totp_device` command (the clear-lockout
  recourse) already exists and is the documented path.
- **The P216-registered redesign family (F7 supersession/expiry, the
  payment-allocation reconciliation, the F8 public-creation route, the
  IGDS evidence model, the UEN entity-claim workflow) stays REGISTERED**
  — each is a schema rung + its own ADR + a dedicated wave (the standing
  register; the audits' M-01/M-03/M-02/M-04 full forms). No schema rung
  this wave — v1.2.65 holds, the census holds at 42/141.
- **Five actionable code-level residuals remain** (each validated at
  source THIS session, each named by ≥2 of the four reports):

1. **The DocumentSummaryView mis-statement (A3-M01, verified live by
   report 3; LSG7's summary family)** —
   `invoicing/views.py:585-608`: `total_outstanding` SUMs `total_incl`
   over ALL document types in the outstanding statuses with no
   AR/AP split and no credit-note sign (a SALES_CREDIT_NOTE ADDS to
   "outstanding" instead of netting), and `overdue_count` counts credit
   notes and purchase invoices as "overdue". The demo-org evidence: 11
   invoices 1,635.00 + CN 218.00 answered `total_outstanding: "1853.00"`
   with `overdue_count: 12` — the correct net receivable is 1,417.00 and
   a credit note is not overdue. Fix: the summary's outstanding pair
   re-derived per the dashboard service's own `_netted_outstanding`
   semantics (the same family the aged report carries): the AR split
   (`SALES_INVOICE` + `SALES_DEBIT_NOTE` outstanding, netted by the
   unapplied `SALES_CREDIT_NOTE` family, per-document floor 0) + the
   mirrored AP split reported SEPARATELY (never summed into one number),
   and the overdue pair restricted to the invoice/debit-note family with
   `amount_paid < total_incl` (the `_get_invoice_counts` shape). The
   response envelope gains `total_outstanding_ar`/`total_outstanding_ap`
   (and keeps `total_outstanding` as the AR figure — the field's own
   documented semantics "outstanding receivables", the consumers'
   contract) + `overdue_count` re-keyed to the AR family.
2. **The manual-journal guard over-block (A3-M02 / LSG7-M07 / LSG-M08 /
   B-07, verified live by reports 3 + 4)** —
   `journal_service.py:234-276` refuses every MANUAL line on
   `is_system OR is_control`; the seeded equity class (3000 Share
   Capital, 3200 Current Year Earnings — `is_system=True`) is REFUSED,
   so a company cannot book its opening/issued capital by journal (DR
   Bank / CR Share Capital → `400 system_control_account`). The P208
   forgery fix (GST/AR/AP controls refused) stays; the over-reach
   narrows: the guard keys on `is_control` **plus the subledger/GST
   family by sub_type/code** (the `is_control` pair 1200/2100 + the GST
   system family 1600/2600 + the retained-earnings class 3100 — the
   year-end close family), never the plain `is_system` boolean alone.
   The seeded 3000/3200 equity class (the capital-injection family)
   becomes the sanctioned manual opening-balance path; a regression
   test pins DR 6000/CR 3000 SUCCESS and DR 6000/CR 2600 REFUSED (the
   P208 exhibits re-proven).
3. **The blanket `IntegrityError` → "UEN already exists" mapping (A3-L03
   / LSG-L04 / C-03, carried by all four reports)** —
   `organisation_service.py:92-97` (create) + `:399-404` (update) +
   the PATCH view's own twin (`views/organisations.py:467`): every
   integrity violation (CHECK/FK/any unique) is mis-reported as the
   UEN duplicate. Fix: the P201 precedent's constraint-name read — only
   `organisation_uen_key` (SQLSTATE 23505, the UEN unique constraint)
   maps to the UEN field error; every other integrity failure re-raises
   with the honest `integrity_refused` typed error carrying the
   constraint's own name (the period-creation path's own doctrine).
4. **The credit-note-against-DRAFT gap (A3-L01)** —
   `document_service.py:993` rejects only a VOID original; a CN can be
   ISSUED and APPROVED against a DRAFT (unapproved) original. Fix: the
   original must be APPROVED-or-better (`APPROVED`/`PARTIALLY_PAID`/
   `PAID`/`OVERDUE`/`SENT` → the post-approval family) — the
   cumulative-credit cap rides an approved original's figures only.
5. **The `gst_dereg_date` silent-unwritable settings surface (LSG-M02,
   verified live by report 4: a PATCH with the key answers 200 with
   `updated_fields: []`)** — the settings serializer + PATCH view +
   the settings GET envelope carry NO `gst_dereg_date` field, while
   `create_f8_final`'s own error text tells the operator to "set the
   deregistration date (the settings PATCH surface) first". Fix: the
   field joins the `OrganisationSettingsSerializer` write surface (a
   GST-consistency-gated, `gst_settings` step-up-gated DateField with
   the P207 instance-merged effective semantics — set requires
   `gst_registered`; clearing requires none outstanding) + the GET
   envelope carries it; the F8 public-creation ROUTE stays REGISTERED
   (the P216 family).

The deliberate scope decisions (the owner's standing asks re-read): the
vitest/playwright suites are ALREADY configured and green (the "add
vitest and playwright test suites" directive is satisfied by the existing
`vitest.config.ts` + `playwright.config.ts` — re-proven live this session
1314/1314 + 86/86 first-run clean; no config changes needed); the
`.env.example` already matches the codebase (the sweep re-run this
session: backend 41 config() reads ⊆ 44 template keys + the web pair —
zero drift); the backend Docker stack + the z-sandbox mirror already
implement the owner's containerization directives (verified current at
HEAD; the P217 addenda ride Leg C).

## 0a. Source-validation ledger (every row measured at THIS tree, `cd0b02e0`)

- **The environment battery (re-proven before any change):** PG 17
  rootless :5432 (both databases at schema v1.2.65, the policy census
  141, the 42-object census), Redis :6379 PONG (built from source), the
  backend :8000 healthy `{"status":"healthy","database":"connected"}`,
  the web :3000 at 307, the venv (Python 3.12.16 / Django 6.0.11), the
  canonical demo substrate bootstrapped (12 documents).
- **The baseline re-proven BEFORE any change:** pytest **3791/3791**
  (exit 0, zero flakes) · vitest **1314/1314 (160 files)** · e2e:full
  **86/86 first-run clean** · the mobile-nav family **13/13 live**
  under per-run credentials (the drawer toggle, the auto-close, the
  visibility contract, the X hit-target, the axe scan, the P23/FE-M1
  `translate` compiled-CSS contract).
- **The four 2026-12-15 audit reports re-validated at THIS tree**: every
  code-level row closed by the P206–P216 waves re-confirmed (the closure
  gates green inside the 3791 baseline; the four P216 seams re-read at
  source); the dev/demo posture family IGNORED per the owner's standing
  instruction; the five rows above are the actionable remainder.
- **The mobile-nav + TailwindCSS v4 verdict re-proven:** the shell's
  P23/FE-M1 `transition-[transform,translate,visibility]` contract
  intact at source; the compiled-CSS e2e row green; the 375px drawer
  CLOSED/OPEN pair captures verify differing (the standing convention);
  **NO TailwindCSS v4 bug at this tree** (the fifth consecutive live
  proof on this repo's own e2e row + the CI no-backend twin).

## 1. The legs (TDD — every RED measured against the current tree before its fix)

- **Leg A — the standing invoicing-truth + settings-surface gate
  (RED-first):** the new module
  `tests/invoicing/test_summary_journal_org_truth_p217.py`:
  1. the AR/AP split rows — a summary over [invoice 100.00 APPROVED +
     CN 20.00 APPROVED + purchase invoice 50.00 APPROVED] answers
     `total_outstanding_ar "80.00"` + `total_outstanding_ap "50.00"`
     (RED today: the single `total_outstanding "170.00"` shape);
  2. the overdue row — the CN with a past due_date NEVER counts in
     `overdue_count`; the past-due invoice does (RED today: both
     count);
  3. the legacy-field row — `total_outstanding` itself carries the AR
     netted figure (the consumers' contract preserved);
  4. the opening-capital row — `DR 6000 / CR 3000 (Share Capital)`
     posts with `source_type=MANUAL` (RED today:
     `system_control_account`);
  5. the GST-control re-_PIN row — `DR 6100 / CR 2600` still refuses
     `system_control_account` (the P208 exhibit, GREEN today — the
     zero-regression control);
  6. the AR-control re-PIN row — `DR 1200 / CR 4000` still refuses
     (GREEN today);
  7. the retained-earnings row — `CR 3100` still refuses (the year-end
     close family stays system-managed);
  8. the UEN-constraint row — a create colliding on
     `organisation_uen_key` surfaces the UEN field error (GREEN today);
  9. the non-UEN-constraint row — a CHECK violation (entity_type
     garbage reaching the ORM) surfaces the typed `integrity_refused`
     error naming the constraint (RED today: the UEN message);
  10. the CN-original row — a CN against a DRAFT original refuses
      (RED today: it issues and approves);
  11. the CN-approved-original row — a CN against an APPROVED original
      still issues (GREEN today);
  12. the gst_dereg_date row — the settings GET carries the field and
      a PATCH `{"gst_dereg_date": "2026-09-30"}` persists it (named in
      `updated_fields`) under the `gst_settings` step-up family's
      non-MFA dev posture (RED today: 200 + `updated_fields: []` +
      the silent no-op);
  13. the gst_dereg_date consistency row — setting it on a
      non-GST-registered org refuses the typed field error.
- **Leg B — the corrections (GREEN):**
  - `invoicing/views.py` summary: the outstanding pair re-derived
    through the dashboard service's `_netted_outstanding` semantics
    (AR: `SALES_INVOICE`+`SALES_DEBIT_NOTE` netted by
    `SALES_CREDIT_NOTE`; AP: `PURCHASE_INVOICE` netted by
    `PURCHASE_CREDIT_NOTE`), the response envelope carrying
    `total_outstanding_ar`/`total_outstanding_ap` +
    `total_outstanding` (the AR figure) + the overdue pair keyed to
    the AR invoice family with the amount-paid bound;
  - `journal_service.py` guard: the flag query narrowed —
    `is_control=True` **OR** the system subledger/GST/RE family
    resolved by the seeded sub_type/code map (1200/2100 controls,
    1600/2600 GST, 3100 retained earnings); the plain `is_system`
    equity class (3000/3200) posts;
  - `organisation_service.py` + `views/organisations.py`: the three
    `IntegrityError` catch sites read the constraint name
    (`exc.__cause__` → `diag.constraint_name` / the sqlstate pair);
    `organisation_uen_key` alone maps to the UEN field error, every
    other violation re-raises the typed `integrity_refused` with the
    constraint named in details;
  - `document_service.py` `_validate_credit_note_reference`: the
    original must be in the post-approval status family (the VOID
    refusal text generalised to the unapproved-original refusal);
  - `OrganisationSettingsSerializer` + the settings GET: the
    `gst_dereg_date` DateField (required=False, allow_null=True,
    set-requires-gst_registered consistency, the instance-merged
    effective semantics) + the GET envelope row.
- **Leg C — the docs batch:** CHANGELOG **3.99.50**; the API guide
  **3.99.24** (the summary envelope's new pair + the settings PATCH's
  new field + the CN-original contract + the journal-guard narrowing +
  the org-integrity error contract); the corpus bump
  `scripts/bump_status_corpus_p217.py` (backend 3791 → 3791+N [N = the
  gate's own rows], badge 5191 → 5191+N); the P217 addenda in
  `docker/README.md` + the sandbox SKILL's §8a-vicies-successor notes;
  the DEPLOYMENT.md fresh-host guide re-verified (this session's own
  §1–§7 walk re-proves it); this session log `docs/session_439.md`;
  the worklog entry.
- **Leg D — the full matrix + the live proofs + the artifacts:** the
  whole battery (below) + the live proofs on :8000 (the health + the
  login 200 + a summary round-trip on the canonical substrate) + the
  screenshots (the canonical 8 + the 375px drawer pair, session-439
  numbering 2600-2607).

## 2. The fallout forecast (the honest count, pre-registered)

- The new module adds its own rows to the backend suite (the corpus
  math: 3791 → 3791 + N); the existing summary suite
  (`tests/integration/test_document_summary.py`, 5 rows) re-aims its
  outstanding/overdue expectations in-step (the fixture seeds only
  invoices — the numbers it asserts change only where the defect
  itself lived: `total_outstanding` stays "150.00" [invoice-only
  fixture — the AR netted figure is the same sum], and the
  `overdue_count` stays 1 — the invoice family only);
  `test_control_account_guard_p208.py` rows stay GREEN (the 2600/1200
  refusals are the pinned zero-regression controls);
  `test_document_summary.py`'s CN-bearing rows (none exist — the
  fixture is invoice-only, verified) do not move.
- The p213/p214 standing gates may fire on the mid-flight state (the
  poster/Hostinger/app-tier surfaces re-aimed by the corpus bump
  in-step — the standing convention).
- The mypy tests pin: the module is written fully-typed (the P213
  lesson); the pin is expected to HOLD; the ruff lint-mechanical gate
  re-run in-step.

## 3. The verification matrix (the canonical invocations, all to run this session)

pytest 3791 + N (the full battery) · vitest **1314/1314** (160 files —
no web-code change) · tsc 0 · eslint 0E/0W · ruff ×1 0 · the mypy
ratchet pair holds (product 0/0 + tests 3441/3441) · rls_smoke 17/17 ·
e2e:full **86/86** (the canonical runner — the mobile-nav family
inside, the standing TailwindCSS v4 verdict re-proven) · the
corpus-drift gate 4/4 (badge 5191 → 5191+N) · the NEW p217 gate 13/13 ·
the live proofs (the health + the login 200 + the summary round-trip +
a DRAFT-CN refusal) · the screenshots (the canonical 8 + the drawer
pair verified differing).

## 4. What this wave deliberately does NOT do

- No schema rung — v1.2.65 holds, the census HOLDS at 42/141.
- No dev-env posture change — the dev/demo family IGNORED per the
  owner's standing instruction (no key rotation, no Cloudflare Access,
  no production profile on the sandbox, no demo-credential rotation,
  no tunnel gating — the z_sandbox test environment stays as deployed).
- No payment-reconciliation redesign — the partial/over-payment states
  stay REGISTERED (a schema rung + an ADR + a dedicated wave).
- No F7 supersession-chain redesign — stays REGISTERED.
- No F8 public-creation route — the `create_f8_final` routing +
  retained-asset enforcement stay REGISTERED (this wave lands the
  `gst_dereg_date` surface they depend on; the route itself is the
  P216 family's own dedicated wave).
- No four-eyes default flip — the policy default stays the owner's
  decision (registered since P209).
- No step-up scope expansion — the 2/12 stamped-scope trade-off stays
  the documented design decision (registered; the audits' L-01/L-05
  family).
- The era-stamped docs (ACCOMPLISHMENTS.md, AGENT_BRIEF.md, the
  session logs, the historical changelog lines) stay era-stamped by
  design (the P64 mark-never-rewrite doctrine).

---

## 5. The execution record (session 439 — the plan validated against the codebase, then executed)

Executed as written. The RED-first gate measured 11 failing rows against
the P216 tree (the five residuals) with the 5 pin rows green; after Leg B
the gate reads **16/16 GREEN**. The five code-seam edits landed exactly as
Leg B specifies. The fallout forecast held with one addition beyond
§2's list: the p38 transmission test's mock window (the original's
approval now queues under auto_transmit — the delay patch covers the
whole posting) and the p14 fixture's March-2024 open period (the
approval path needs the document's own month; the conftest period is
January-only). The final matrix: pytest **3807/3807** (exit 0) · vitest
1314/1314 · e2e 86/86 · ruff 0 · the corpus bump (backend 3791 → 3807,
badge 5191 → 5207, twelve surfaces) · NO schema rung — v1.2.65 holds,
the census holds at 42/141. The verification matrix of §3 executed in
full; the artifacts of Leg D (the canonical screenshot set 2600-2607)
captured and pixel-verified.
