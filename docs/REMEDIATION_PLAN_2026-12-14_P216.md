# REMEDIATION PLAN — P216 — 2026-12-14 (session 431)

## The operator-directive truth-corpus + payment-evidence hardening wave — the six 2026-12-14 audit reports (round 10) validated at the live tree, their four actionable code-level residuals closed TDD-first + the standing gates that pin them

The head: this session's directive (the owner's continuation
instruction) re-validated the six
`docs/Independent_Code_Review_Audit_Report_2026-12-14_{1..6}.md`
reports against the live tree `7c6fe15e` with the FULL matrix green at
the baseline (pytest 3777/3777 · vitest 1314/1314 · the mobile-nav
family 11/11 + navigation 6/6 live under per-run credentials · both
dev servers + the canonical substrate). The validation verdict:

- **Every code-level High/Medium from the round-10 family the
  P206–P215 waves claim closed is genuinely closed at this tree** (the
  closure gates green inside the 3777 baseline; the seams re-read at
  source this session: the P206 IGDS refusal, the P206 payment-date
  persistence, the P207 resolver, the P208 four-eyes knob, the P209
  envelope handlers, the P211 notifications, the P212 Django pin, the
  P215 host-adaptation seams).
- **The dev/demo posture family (the six reports' H-01/H-02/LSG-01/
  LSG-02/R10-H1 rows) is IGNORED per the owner's standing
  instruction** — the z_sandbox dev environment and the demo
  credentials are intentionally deployed as a testing/demo
  environment; no dev-env setting changes this wave.
- **Four actionable residuals remain** (each validated at source this
  session, each named by ≥3 of the six reports):

1. **The truth-corpus drift family (R10-L3/R10-L6/LSG-08/L-04/LSG-04/
   report-4 L-04)** — the CURRENT-status surfaces the P84 corpus gate
   does NOT pin: the `AGENTS.md` header's "At P201: pytest 3504 ·
   vitest 1287 … schema v1.2.58" (four waves stale, ~1.7k tests
   undercounted), the PAD's Total-Passing row (**4,110** vs the
   manifest's 5,177 — a stale-difference class the gate's own
   `_check_pad` reads only the Test-Coverage row), the PAD's
   "Django 6.0.10 Project" + "39 domain objects" rows, the CLAUDE
   status table's "1642 tests / v1.2.11" row, and the README roadmap's
   unchecked "[ ] 2FA/MFA: Two-factor authentication support" (the
   MFA/TOTP/WebAuthn stack has shipped since P136 — the roadmap row
   understates the implemented security posture by the entire MFA
   family). Fix: re-aim every surface at the manifest/schema-header/
   pyproject truth sources + the p84 gate's SURFACES list extended to
   pin the AGENTS header + the PAD stack/domain rows + the CLAUDE
   backend row + the README roadmap MFA row (the standing closure
   convention: the gate holds the surfaces, the corpus never drifts
   again).
2. **The three `{value!r}` repr-leak sites (R10-L2 — three of the six
   reports carry it)** — `return_service.py` lines 2641/2727/2887
   (`open_market_value!r`, `retained_assets_total_omv!r`,
   `payment_amount!r`): an operator sees `Decimal('5')`-style text in
   three validation messages while the sibling P206-fixed box message
   uses the plain `{value!s}` form. Fix: the same plain-number
   rendering at all three sites.
3. **The IGDS whole-dollar presentation tail (report-4 L-05)** —
   `_WHOLE_DOLLAR_BOXES` omits `box18_net_gst_copy`,
   `box19_deferred_import_gst`, `box20_total_tax` (they render 2-dp in
   `filing_amounts` while IRAS's "Completing GST returns" text reads
   "only Boxes 6 and 7 carry cents; all other boxes omit cents" —
   Box 21 the set already carries). Fix: the three keys join the set
   (Box 18 stays exact-2dp tax-box? NO — the IRAS literal text governs:
   Boxes 18/19/20 are NOT Boxes 6/7, they present whole dollars; the
   internal 4dp `boxes` values stay exact).
4. **The payment-evidence bounds tail (R10-M3 report-6's date half —
   the LOW-hanging, contract-safe half only)** —
   `GSTReturnPaymentSerializer.payment_date` is a bare `DateField()`
   (no upper bound; a future-dated settlement record is nonsense
   evidence) and `pay_return` never bounds it either. Fix: the
   serializer-side upper bound (`payment_date > today` refused — the
   P206 org-timezone convention) + the service-side parity gate; the
   deeper reconciliation redesign (partial/over-payment states) stays
   REGISTERED (a schema rung + a lifecycle change — deliberately out
   of this wave's scope per the owner's "best judgment" delegation:
   a one-shot-evidence model change touches the statutory record shape
   and belongs to a dedicated wave with its own ADR).

The deliberate scope decisions (the owner's standing asks re-read):
the vitest/playwright suites are ALREADY configured and green (the
"add vitest and playwright test suites by modifying the respective
config files" directive is satisfied by the existing configs —
`vitest.config.ts` + `playwright.config.ts` — re-proven live this
session; no config changes needed); the `.env.example` already
matches the codebase (re-verified against the settings-read surface
this session — the P215 `TEST_REDIS_URL` comment row included); the
backend Docker stack + the z-sandbox mirror already implement the
owner's containerization directives (their update addenda ride Leg C).

## 0a. Source-validation ledger (every row measured at THIS tree, `7c6fe15e`)

- **The environment battery (re-proven before any change):** PG 17
  rootless :5432 (both databases at schema v1.2.65, the policy census
  141, the 42-object census), Redis :6379 PONG (built from source),
  the backend :8000 healthy
  `{"status":"healthy","database":"connected"}`, the web :3000 at
  307, the venv (Python 3.12.16 / Django 6.0.11), the canonical demo
  substrate bootstrapped (12 documents, the aged 1417.00 contract).
- **The baseline re-proven BEFORE any change:** pytest **3777/3777**
  (zero failures — the P215 matrix reproduced exactly on the fresh
  rebuild; the §15 `--set app_password` seam applied at load) ·
  vitest **1314/1314 (160 files)** · the live mobile-nav family
  **11/11** + navigation 6/6 under per-run credentials (the drawer
  toggle, the auto-close, the visibility contract, the X hit-target,
  the axe scan, the P23/FE-M1 `translate` compiled-CSS contract).
- **The six audit reports re-validated at THIS tree** (the standing
  ritual): every code-level row closed by the P206–P215 waves; the
  dev-posture family IGNORED per the owner's standing instruction;
  R9-L6 parked per the P16 doctrine; the phone/fax-masking residuals
  unactionable without live canonical data. No NEW actionable rows
  beyond the four this wave closes.
- **The mobile-nav + TailwindCSS v4 verdict re-proven:** the shell's
  P23/FE-M1 `transition-[transform,translate,visibility]` contract
  intact at source; the compiled-CSS e2e row green; the 375px drawer
  CLOSED/OPEN pair captures verify differing (the standing
  convention); **NO TailwindCSS v4 bug at this tree** (the
  eighty-ninth-plus consecutive verdict).

## 1. The legs (TDD — every RED measured against the current tree before its fix)

- **Leg A — the standing truth-corpus + payment-bounds gate
  (RED-first):** the new module
  `tests/security/test_truth_corpus_payment_bounds_p216.py`:
  1. the AGENTS.md header row — the header's status sentence carries
     the manifest's CURRENT figures (3777 · 1314 · 86 · 5177 ·
     v1.2.65) (RED: the P201-era figures);
  2. the PAD Total-Passing row — `5,177` (RED: the stale 4,110);
  3. the PAD stack rows — `Django 6.0.11` + `42 domain objects` (RED:
     6.0.10 / 39);
  4. the CLAUDE backend row — `3777 tests passing` + the v1.2.65
     schema (RED: the 1642/v1.2.11-era row);
  5. the README roadmap MFA row — checked `[x]` + the DONE-P136
     annotation (RED: the unchecked row);
  6. the repr-leak row — `return_service.py` contains NO `!r}`
     interpolation inside its three operator-message sites (RED
     today);
  7. the whole-dollar row — `box18_net_gst_copy`,
     `box19_deferred_import_gst`, `box20_total_tax` ∈
     `_WHOLE_DOLLAR_BOXES` (RED today);
  8. the payment-date bound row — the serializer's `payment_date`
     field refuses a future date (a unit-level bound test RED today);
  9. the service-parity row — `pay_return` refuses a future
     `payment_date` with the typed message (RED today);
  10. the live-socket parity control — the four p215 seams hold (the
      control that passes today and after — the standing-parity
      control).
- **Leg B — the corrections (GREEN):**
  - the AGENTS.md header status sentence re-aimed at the manifest
    (the P201-era sentence retired to the P64 mark-never-rewrite
    doctrine's era-stamped convention — the header keeps the
    version/date fields, the status sentence re-reads current);
  - the PAD rows: Total-Passing `5,177`; the stack row `Django 6.0.11`;
    the domain-objects row `42` (the §4 census note already carries
    the 42/141 pair);
  - the CLAUDE backend row re-aimed (3777 tests, v1.2.65);
  - the README roadmap MFA row checked with the P136 annotation;
  - the three `!r` sites → the `{value!s}` plain form;
  - the three IGDS box keys join `_WHOLE_DOLLAR_BOXES`;
  - `GSTReturnPaymentSerializer.payment_date` gains the future-date
    refusal (the serializer-level bound, today-comparison);
  - `pay_return` gains the same refusal (the service-parity gate —
    the same message shape).
- **Leg C — the docs batch:** CHANGELOG **3.99.49**; the API guide
  **3.99.23** (the P216 register row — the payment-date bound is the
  one API-contract change [a future-dated `payment_date` now 400s];
  the whole-dollar IGDS presentation tail documented in the F5
  filing-amounts section); the corpus bump
  `scripts/bump_status_corpus_p216.py` (backend 3777 → 3777+N [N =
  the gate's own rows], badge 5177 → 5177+N); the docker-family P216
  addenda (`docker/README.md` + `docker/z-sandbox-tests-execution_SKILL.md`
  + the env-settings note) — the owner's containerization directives
  (the backend contained stack + the z-sandbox mirror) re-verified
  current, the addenda record this wave's contract changes; the
  DEPLOYMENT.md fresh-host guide re-verified (the from-clone
  step-by-step — this session's own §1–§7 walk re-proves it); the
  poster stat-tiles re-aimed if drifted (the p213 gate holds them);
  the sandbox SKILL's 8a-vicies lessons section (this session's live
  lessons); this session log `docs/session_431.md`; the worklog entry.
- **Leg D — the full matrix + the live proofs + the artifacts:** the
  whole battery (below) + the live proofs on :8000 (the health + the
  login 200 + the read-posture surfaces) + the screenshots (the
  canonical 8 + the 375px drawer pair — the P215 set's own
  convention).

## 2. The fallout forecast (the honest count, pre-registered)

- The new module adds its own rows to the backend suite (the corpus
  math: 3777 → 3777 + N; N = 14 — the shipped module measured 14 rows); ZERO existing tests were moved (the
  move (a docs + validation-message + presentation wave — the only
  behaviour change is the two future-date refusals, which no existing
  test exercises [grep-verified: no test posts a future payment_date]).
- The p213/p214 standing gates may fire on the mid-flight state (the
  poster/Hostinger/app-tier surfaces re-aimed by the corpus bump
  in-step — the standing convention).
- The whole-dollar change moves the three IGDS keys' `filing_amounts`
  rendering: the p160-era tests that pin the presentation set are
  re-aimed in-step (the identity fixture 18=8, 20=18+19 joins the
  family).
- The mypy tests pin: the module is written fully-typed (the P213
  lesson); the pin is expected to HOLD.

## 3. The verification matrix (the canonical invocations, all to run this session)

pytest 3777 + N (the full battery) · vitest **1314/1314** (160
files — no web-code change) · tsc 0 · eslint 0E/0W · ruff ×2 0 ·
mypy pins hold · rls_smoke 17/17 · e2e:full **86/86** (the canonical
runner — the mobile-nav family inside, the standing TailwindCSS v4
verdict re-proven) · the corpus-drift gate 4/4 (badge 5177 →
5177+N) · the NEW p216 gate 10/10 · the live proofs (the health +
the login 200 + the read-posture surfaces + a future-dated payment
400) · the screenshots (the canonical 8 + the drawer pair verified
differing).

## 4. What this wave deliberately does NOT do

- No schema rung — v1.2.65 holds, the census HOLDS at 42/141.
- No dev-env posture change — the dev/demo family IGNORED per the
  owner's standing instruction (no Cloudflare Access, no production
  profile on the sandbox, no demo-credential rotation).
- No payment-reconciliation redesign — the partial/over-payment
  states + the Box-8 comparison stay REGISTERED (a schema rung + an
  ADR + a dedicated wave; the audits' M-01/M-03 full form).
- No F7 supersession-chain redesign — report-4's M-01 stays
  REGISTERED (a schema rung on the UNIQUE constraint + a lifecycle
  change; the audits' full recommendation).
- No four-eyes default flip — the policy default stays the owner's
  decision (registered since P209).
- The era-stamped docs (ACCOMPLISHMENTS.md, AGENT_BRIEF.md, the
  session logs, the historical changelog lines) stay era-stamped by
  design (the P64 mark-never-rewrite doctrine).
