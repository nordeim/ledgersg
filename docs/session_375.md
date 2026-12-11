# session_375 — the P182 sprint log (2026-12-11)

The raw record of the P182 cycle: the registration monitor's
statutory-basis redesign (audit 2's H-02, the standing register's own
head, ADR-P182-governed — the first schema rung since P178 and the
first API contract change since P178), the mandated re-validation
batch, the TDD legs, and the verification matrix.

The workspace refreshed at `a905fcf5` (the owner's session-log
update carrying `docs/session_374.md` — the raw log of the owner's own
P181 session over the pushed `801bb73d`). The mandated doc reviews:
`docs/session_373.md` (the P181 sprint log),
`docs/REMEDIATION_PLAN_2026-12-11_P181.md` (the P182 plan's model),
the worklog tail, and `docs/session_374.md`. The core docs re-read
through the prior sessions' briefings; the repo's own status surfaces
carry the live numbers.

The environment SURVIVED the session boundary (the fourth consecutive
survival): the PG 17.12 rootless cluster at 5432 (the dev DB, the
test DB, the 129-policy RLS posture), Redis at 6379, the backend at
:8000 (healthy, database connected), the app-role RLS server at :8001,
the web dev server at :3000 (paused for the coverage runs per the OOM
doctrine, restored for the captures, the verdict, and e2e). No setup
leg re-ran.

**The mandated review batch (all verified by execution or code read
at the pulled HEAD):** the two 2026-12-11 audit reports' standing
register re-read — H-02 confirmed at source (the four defects by code
read: the rolling window with `>=` triggers at
`turnover_monitor_service.py:130-135` + the level matrix at `:84-99`;
the IRAS rules re-cross-verified against the audit's own verified
citation set); the five P179 seams re-read (`auth_service.py:239` the
`webauthn_required` gate; `mfa_service.py:92,101` the
`set_config(..., true)` pair; `return_service.py:70`
`NON_NEGATIVE_BOX_FIELDS = {box13_total_revenue}`;
`filing_reminder_service.py:103` the accepted-membership conjunct;
`calculation_service.py:83` the ROUND_HALF_UP); the vitest +
playwright configs reviewed (both wired; the floors UNCHANGED — the
cycle's suites ride the existing include rules); the static gates at
base green by execution (the docs-index + count-parity + corpus
families, the Docker backend stack family, the sandbox-runbook +
root-artefact census rows, the health self-test PASS); the mobile-nav
verdict #154 by execution: 17/17 + the translate probe PASS (7
mid-flight samples) — no TailwindCSS v4 bug — re-verified POST-change
at the tail; the `.env.example` trio re-verified by the sweep gate
inside the matrix (zero drift — this cycle adds no env surface).

**THE CYCLE (the P182 plan —
`docs/REMEDIATION_PLAN_2026-12-11_P182.md`, validated against the
codebase before execution):**

**The ADR first (the P181 register's own wording):**
`docs/ADR-P182-registration-monitor-statutory-basis.md` — the product
decision: the retrospective test is the completed CALENDAR YEAR
strictly `>` S$1m (the application window closing 30 January, the
overdue state historical); the capital-asset exclusion rides the
existing COA (FIXED_ASSET-sub-typed sales lines excluded from
registration turnover, NEVER from the F5 boxes — one sale, two
statutes); the prospective test is the operator's own EVIDENCED
declaration (the refusal-to-invent doctrine — the trailing ×4
annualisation retired from the WARNING band); the rolling run-rate is
informational only; the forecast declaration rides the P157 policy
seam (`gst_registration_forecast`); the schema rung is ADDITIVE-ONLY
(two columns, the census holds); the alternatives considered are
minuted (the rolling-window widening REJECTED; the append-only
forecast table REJECTED this cycle — the §11a DB audit trigger on
`core.organisation_setting` is the evidence trail; the
auto-derived-pipeline forecast REJECTED — the refusal-to-invent
doctrine); the reverse-charge/overseas-vendor regimes OUT OF SCOPE
(registered forward).

**The RED evidence:** the new p182 module (19 rows) run at the pulled
HEAD — 16 failed / 2 passed (the two passing rows were the truths the
redesign holds by design: the F5-boxes-still-carry-the-sale row and
one boundary row that the old rolling implementation happened to
satisfy).

**The legs (TDD):**

- **Leg A — the schema rung v1.2.48:** the DDL's CREATE TABLE gains
  `statutory_cy_revenue NUMERIC(12,4) NOT NULL DEFAULT 0` +
  `forecast_amount NUMERIC(12,4)` (nullable); the table/section
  comments move to the statutory basis; the header bumps 1.2.47 →
  1.2.48; the rung block + the changelog row land at the schema's
  tail; the idempotent `ADD COLUMN IF NOT EXISTS` ALTER applied to
  BOTH live databases (dev + test — verified in
  information_schema); the version-pin family re-pinned by
  `scripts/p182_repin_version_family.py` (93 tokens across the test
  files; the P178 suite's own rung locator PRESERVED after the
  repin's one live catch — its full-text changelog-row assert is a
  suite's-own-rung-locator shape the s.split skip rule never named,
  found by that suite's own red row and reverted by hand).
- **Leg B — the model + the conformance gate:** the
  `ThresholdSnapshot` model gains the two fields; the conformance
  gate green (model ↔ DDL agree).
- **Leg C — the service redesign** (`turnover_monitor_service.py`):
  the monitor's own registration read
  `_registration_turnover(org_id, start, end)` — the sales-side Box 1
  + Box 2 basis (the same tax-point / posting-type / status / sign /
  BCRS guards the F5 compute rides) joined to the COA so
  FIXED_ASSET-sub-typed sales lines are identified; returns the
  taxable total AND the capital-asset amount (disclosed, never
  silently dropped); `compute_turnover` reads the completed calendar
  year (basis_year = as_of.year − 1, flipping at the year boundary),
  the rolling run-rate (capital-asset-excluded — a one-off equipment
  sale must not inflate the notify band), and the trailing-quarter
  annualisation (informational); `evaluate_alert_level` compares the
  AMOUNTS (never the quantized pcts — a S$1,000,000.01 crossing
  displays as 100.00%, a pct-based strict comparison would hide the
  one-cent crossing); the level mapping per the DDL's own vocabulary;
  `record_snapshot` writes the two new columns;
  `record_all_org_snapshots` UNCHANGED (the P174 definer seam).
- **Leg D — the forecast declaration key (the P157 registry's third
  key):** `gst_registration_forecast` + `_validate_forecast` — the
  amount is money (NUMERIC(12,4)-capacity-checked), the evidence
  basis is REQUIRED (8–200 chars — the refusal-to-invent gate), the
  window is ordered and ≤ 366 days, `declared_at` server-stamped; the
  PUT surface, the list view, and the unknown-key catalogue row all
  pick it up through the registry.
- **Leg E — the views:** the turnover-status GET rides the new payload
  (additive keys + the two redefined pcts + the latest-snapshot row's
  new columns); the snapshot POST's row carries the two columns.
- **Leg F — the tests:** the p182 module (19 rows — the audit's own
  H-02 regression list: exactly S$1m NOT critical; S$1.0000001 CRITICAL
  + the 2026-01-30 deadline + the overdue state; the year-boundary
  basis flip; the capital-asset-only crossing + the mixed case + the
  run-rate exclusion + the F5-boxes-still-carry-the-sale pin; the
  mid-year rolling crossing NEVER firing the statutory bands; the
  declared-forecast WARNING at zero trailing sales; the expired
  forecast; the exactly-at-threshold forecast; the validator's four
  typed refusals; the snapshot upsert; the DDL gate; the view pair) +
  the p155 module's premise rows flipped in-step (the supersession
  note — the module's own truths that hold keep their rows).
- **Leg G — the frontend leg:** the `TurnoverStatus` interface gains
  the statutory keys (additive); the reports banner's statutory copy
  (the calendar-year CRITICAL headline + the basis year + the
  capital-asset disclosure + `apply by {deadline}` + the overdue
  state; the declared-forecast WARNING copy with the operator's own
  evidence basis riding the copy; the run-rate WATCH band); the
  banner suite's 6 rows replacing 5.

**The live finds of the cycle (honest notes):** (1) the repin
script's locator-skip rule missed the P178 suite's own full-text
changelog-row assert — the suite's own red row caught it immediately
(the convention held: a suite's own rung locator keeps its rung
version); (2) the first mypy ratchet run flagged the bare `dict` +
the object-indexing seam in the new service — fixed with the typed
`dict[str, object]` + `cast` (the ratchet held at 0/0); (3) the
p91 schema-doc-drift gate demanded the §13 ladder row BEFORE the
final matrix could pass (the right order — the deliverable was the
gate's own forcing function); (4) the corpus gate caught two more
expected-output comment surfaces (README's docker-gate line + §7's
pytest line) — bumped in-step.

**The gate proof (by execution):** the full matrix — pytest **3082 /
3082 ×2** consecutive (86.6 s + 88.4 s) · vitest **1232 / 1232**
(150 files, the coverage run ×2 both exit 0) · **the coverage gate
GREEN with the floors UNCHANGED** (the hooks tier holds its P181
repair at 72.64/61.2/70/72.34 against the floors 58/51/49/57; the
lib/providers tiers hold their P180 gains; the file count 150
unchanged — the banner suite replaced in place) · tsc 0 · eslint 0E
(3 pre-existing warnings) · ruff ×3 gates green (`make lint` +
`make lint-mechanical` + `make lint-scripts` — the new repin + bump
scripts pass the scripts gate) · mypy ratchet 0/0 · rls_smoke 13/13
as `ledgersg_app` · mobile-nav **17/17 — verdict #154 POST-change:
NO TailwindCSS v4 bug** + the translate probe PASS (7 mid-flight
samples) · e2e:full **86/86** (6.1 m, the live runner with the
per-run credentials + the corpus-equipped restart + the
plain-backend teardown) · the corpus/census/Docker/docs-index/env
static gates green post-bump (the count-parity gate agrees with the
manifest at 3082/1232/86) · the health self-test PASS · the
session-375 screenshots 8/8 pixel-verified (slots 2104–2111, the
canonical standing surfaces on the reset substrate).

**The corpus batch:** backend 3063 → **3082** (+19), web 1231 →
**1232** (+1), the badge 4380 → **4400**, moved by
`scripts/bump_status_corpus_p182.py` (the manifest + the README badge
+ the Backend/Frontend rows + the two expected-output comments +
CLAUDE's row + PAD's twins + AGENTS' twins + the z-sandbox runner's
expect-lines + the docker README's expected totals + the poster's
badge/stat-note + the sandbox SKILL's §8 lines). The schema version
pins: the docker README's live first-boot row moves to v1.2.48 (the
v1.2.47-volume upgrade note added — the idempotent ALTER or a fresh
re-initdb).

**The docs batch:** the P182 plan (saved under docs/ with the P181
naming convention); the ADR; CHANGELOG 3.99.15; DEPLOYMENT's §13
ladder row + §7's expected line + the §16 P182 row; the API guide's
3.96.0 → **3.97.0** version bump + the P182 addendum (the
turnover-status payload contract + the third policy key's PUT
contract — the first REAL surface change since P178); the poster's
statutory monitor card + the v1.2.48 pins; the sandbox SKILL's §8
lines; the worklog entry + this session log.

**The wrap:** the commit + the push through the SSH wrapper (main
only, the key destroyed after). The forward register: H-03/AUD-06's
Box-13 GL sourcing (the next head), M-01 (the audit-emit criticality
decision), M-02+M-03 (the rotation/reseal runbook + the ceremony
serialization), M-05 (the reminder outbox), M-06 (the 4dp summary
rounding context), M-07 (the bounded corpus reader), M-08 (the F8
retained-asset schedule), AUD-08 (the deactivate factor requirement),
AUD-13 (the compliance-wording product copy), the mypy tests
remainder, the reverse-charge/overseas-vendor registration regimes
(the ADR's own out-of-scope note), the hooks-tier thin siblings
(use-reports 51.42%, use-policies 62.96%, use-toast 53.84%).
