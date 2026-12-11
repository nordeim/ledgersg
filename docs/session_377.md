# session_377 — the P183 sprint log (2026-12-11)

The raw record of the P183 cycle: the F5 Box-13 P&L sourcing (audit
2's H-03 + audit 1's AUD-06, the standing register's own head,
ADR-P183-governed — the second schema rung since P178 and the second
API contract change since P178), the mandated re-validation batch, the
TDD legs, and the verification matrix.

The workspace refreshed at `7f09fe1b` (the owner's session-log update
carrying `docs/session_376.md` — the raw log of the owner's own P182
session over the pushed `df976c63`). The mandated doc reviews:
`docs/session_375.md` (the P182 sprint log),
`docs/REMEDIATION_PLAN_2026-12-11_P182.md` (the P183 plan's model),
the worklog tail, and `docs/session_376.md`. The core docs re-read
through the prior sessions' briefings; the repo's own status surfaces
carry the live numbers.

The environment SURVIVED the session boundary (the fifth consecutive
survival): the PG 17.12 rootless cluster at 5432 (the dev DB at
v1.2.48 with the P182 columns verified in information_schema, the
test DB, the 129-policy RLS posture), Redis at 6379, the backend at
:8000 (healthy, database connected), the app-role RLS server at :8001,
the web dev server at :3000 (paused for the coverage runs per the OOM
doctrine, restored through the session's setsid restart for the
verdict, e2e, and the captures). No setup leg re-ran.

**The mandated review batch (all verified by execution or code read
at the pulled HEAD):** the two 2026-12-11 audit reports' standing
register re-read — H-03/AUD-06 confirmed at source (the document-basis
Box 13 by code read: the supply-box branch at
`calculation_service.py:378-387` feeds box13 from the sales-side
aggregation; the SQL twin computes the same basis at the SALES
DOCUMENTS block; the IRAS rules re-cross-verified against the primary
sources — the "Completing GST returns" page's exclusion list and the
GST Reporting FAQ's estimated-revenue note); the five P179 seams
re-read (`auth_service.py:239` the `webauthn_required` gate;
`mfa_service.py:92,101` the `set_config(..., true)` pair;
`return_service.py:70` `NON_NEGATIVE_BOX_FIELDS = {box13_total_revenue}`;
`filing_reminder_service.py:103` the accepted-membership conjunct;
`calculation_service.py:83` the ROUND_HALF_UP) + the P182 seams re-read
(the statutory CY basis + the forecast key); the vitest + playwright
configs reviewed (both wired; the floors UNCHANGED — the cycle's
suites ride the existing include rules); the static gates at base
green by execution (the docs-index + count-parity + corpus + census +
runbook families 28 rows, the Docker backend stack family 61 rows,
the health self-test PASS); the mobile-nav verdict #155 by execution:
17/17 + the translate probe PASS — no TailwindCSS v4 bug; the
`.env.example` trio re-verified by the sweep gate inside the matrix
(zero drift — this cycle adds no env surface).

**THE CYCLE (the P183 plan —
`docs/REMEDIATION_PLAN_2026-12-11_P183.md`, validated against the
codebase before execution):**

**The ADR first:** `docs/ADR-P183-box13-pl-sourcing.md` — the product
decision: Box 13 = the period's P&L operating revenue (the GL journal
read on REVENUE-typed accounts — the seeded 4000/4100/4200/4300
family via the FK with the account_type VARCHAR fallback, netted
base_credit − base_debit on the SGD base columns, entry_date within
the F5 window); the IRAS exclusions ride the COA (the type-7
OTHER_INCOME family and the asset/liability families never feed it);
the document-sum survives as the disclosed reconciliation basis + the
variance WARNed (the P120 pattern); the supply-side boxes unchanged
(one return, two statutes); the entity rules registered out-of-scope;
the alternatives minuted (the disclosure-only variant, the
sub-type-only variant, the fiscal-period join variant — all REJECTED).

**The RED evidence:** the new p183 module (12 rows) run at the pulled
HEAD — 11 failed / 1 passed (the DDL gate alone passed: Leg A's
idempotent ALTER had landed before the module ran).

**The legs (TDD):**

- **Leg A — the schema rung v1.2.49:** the DDL's CREATE TABLE gains
  `box13_document_basis NUMERIC(19,4) NOT NULL DEFAULT 0` +
  `box13_gl_variance NUMERIC(19,4) NOT NULL DEFAULT 0` + the column
  comments; the header bumps 1.2.48 → 1.2.49; the rung block + the
  changelog row land at the schema's tail; the idempotent `ADD COLUMN
  IF NOT EXISTS` ALTER applied to BOTH live databases; the SQL twin
  `gst.compute_f5_return` re-created in-step (the GL read for v_box13
  + the two columns in the INSERT); the version-pin family re-pinned
  by `scripts/p183_repin_version_family.py` (96 tokens; the
  live-pin family moved, the arrow-annotation historical rows
  preserved, the p148 suite's locator rides in-step per its own
  P158 precedent).
- **Leg B — the model + the conformance gate:** the GSTReturn model
  gains the two fields; the conformance gate green (model ↔ DDL
  agree).
- **Leg C — the service redesign** (`calculation_service.py`):
  `_gl_revenue(org_id, start, end)` — ONE query over journal.line
  JOIN journal.entry JOIN coa.account LEFT JOIN coa.account_type,
  `COALESCE(at.code, a.account_type) = 'REVENUE'`, the base_credit −
  base_debit net, the entry-date window; the row loop's box13
  accumulator renamed to box13_document_basis (the document-sum rides
  the supply-box branch UNCHANGED — the supply boxes and the RC/P106
  branches untouched); the post-loop GL read sets box13 + the
  variance.
- **Leg D — the return-service persistence:** `compute_return` writes
  the two columns alongside box13_total_revenue (the GL figure) + the
  non-zero-variance warning log (the P120 pattern's shape).
- **Leg E — the serializer:** the detail payload gains the two keys
  (always sent; "0.00" variance is the normal tied case) + the
  warnings array's variance row (the reconciliation disclosure + the
  REVIEWED attestation remedy).
- **Leg F — the tests:** the p183 module (12 rows — the audit's own
  H-03 regression list: the posted operating-revenue tie; the
  journal-only revenue inclusion; the grant exclusion; the
  agency-receipt exclusion; the fixed-asset-disposal exclusion; the
  capital-asset document line's GL-basis exclusion + the
  document-basis carry + the variance; the credit-note netting through
  the GL; the posted USD sale's SGD base; the mixed-book payload; the
  supply-boxes-unchanged pin [Box 1/6 still carry the capital-asset
  sale — GST is due]; the SQL-twin agreement; the DDL gate) + the
  premise updates in-step (the p160 characterization rows → the
  document-basis key; the f5_tieout fixture posts through the
  production path; the twin-alignment p148's `_sale` posts + the
  out-of-scope row flips to the honest P&L premise [the out-of-scope
  sale IS revenue in the books — 150.00 GL vs 100.00 document, the
  variance 50.00 disclosed]; the p95 FX row → the document-basis
  key).
- **Leg G — the frontend leg:** the `TurnoverStatus`-style additive
  keys on GSTReturnDetail (`box13_document_basis`,
  `box13_gl_variance`); the F5 panel's Box-13 reconciliation note
  (the P124 fallback-note's shape — both figures + the divergence
  class + the REVIEWED attestation remedy, quiet at zero variance,
  the `?? 0` guard for the pre-rung API); the Box-13 label repair
  ("Total value of supplies" → "Total value of revenue" — the IRAS
  form's own noun); 2 vitest rows appended to the reports-page suite.

**The live finds of the cycle (honest notes):** (1) the fixture
wiring — the ORM-direct fixtures never post journals, so the posting
tests needed the `test_fiscal_period` + `test_user` fixtures wired
through the posting calls (the p183 module's own RED rows found the
`No open fiscal period` + the `posted_by NOT NULL` refusals);
(2) the p148 out-of-scope premise — the out-of-scope sale DOES enter
the P&L Box 13 (it posts to 4000; Box 13 is not gated by the
supply-box mapping) — the premise row flipped to the honest split
(150.00 GL / 100.00 document / 50.00 variance disclosed), the
genuine design insight the RED run surfaced; (3) the repin script's
collateral — the p148 suite's locator comment was written by hand
before the repin ran and the repin moved its token in-step (the
suite's own P158 precedent: its locator rides in-step) — the comment
was re-anchored to the truth; (4) the p91 schema-doc-drift gate
demanded the §13 ladder row BEFORE the final matrix could pass (the
right order — the deliverable was the gate's own forcing function,
the P182 lesson repeating); (5) the corpus gate caught the README's
two expected-output comment surfaces (the docker-gate line + §7's
pytest line) — bumped in-step.

**The gate proof (by execution):** the full matrix — pytest **3094 /
3094 ×2** consecutive (86.4 s + 91.1 s) · vitest **1234 / 1234**
(150 files, the coverage run exit 0) · **the coverage gate GREEN with
the floors UNCHANGED** · tsc 0 · eslint 0E (3 pre-existing warnings)
· ruff ×3 gates green (`make lint` + `make lint-mechanical` + `make
lint-scripts` — the new repin + bump scripts pass the scripts gate)
· mypy ratchet 0/0 · rls_smoke 13/13 as `ledgersg_app` · mobile-nav
**17/17 — verdict #155 POST-change: NO TailwindCSS v4 bug** + the
translate probe PASS · e2e:full **86/86** (6.2 m, the canonical
runner with the per-run credentials + the corpus-equipped restart +
the plain-backend teardown) · the corpus/census/Docker/docs-index/env
static gates green post-bump (the count-parity gate agrees with the
manifest at 3094/1234/86) · the health self-test PASS · the
session-377 screenshots 8/8 pixel-verified (slots 2120–2127, the
canonical standing surfaces on the reset substrate).

**The corpus batch:** backend 3082 → **3094** (+12), web 1232 →
**1234** (+2), the badge 4400 → **4414**, moved by
`scripts/bump_status_corpus_p183.py` (the manifest + the README
badge/intro/rows + the two expected-output comments + CLAUDE/PAD/AGENTS
twins + the Backend-pytest rows + the z-sandbox runner's expect-lines
+ the docker README's expected totals + the docker README's live
first-boot schema pin v1.2.48 → v1.2.49 with the v1.2.48-volume
upgrade note [the idempotent ALTER pair] + the poster + the sandbox
SKILL's §8 lines + the DEPLOYMENT §7 expected line).

**The docs batch:** the P183 plan (saved under docs/ with the P182
naming convention); the ADR; CHANGELOG 3.99.16; DEPLOYMENT's §13
ladder row + §7's expected line + the §16 P183 row; the API guide's
3.97.0 → **3.98.0** version bump + the P183 addendum (the F5 detail
payload's Box-13 basis redefinition + the two disclosed keys + the
warnings row — the second REAL surface change since P178); the
poster's schema pin + the P183 comment row + the F5 card's P&L copy;
the AGENTS F5 Box Model's Box-13 row moved to the P&L basis; the
sandbox SKILL's §8 lines; the worklog entry + this session log.

**The wrap:** the commit + the push through the SSH wrapper (main
only, the key destroyed after). The forward register: M-01 (the
audit-emit criticality decision), M-02+M-03 (the rotation/reseal
runbook + the ceremony serialization), M-05 (the reminder outbox),
M-06 (the 4dp summary rounding context), M-07 (the bounded corpus
reader), M-08 (the F8 retained-asset schedule + the Box-13 entity
rules [the ADR-P183 out-of-scope note]), AUD-08 (the deactivate
factor requirement), AUD-13 (the compliance-wording product copy),
the mypy tests remainder, the reverse-charge/overseas-vendor
registration regimes (the P182 ADR's own out-of-scope note), the
hooks-tier thin siblings (use-reports 51.42%, use-policies 62.96%,
use-toast 53.84%).
