# REMEDIATION PLAN 2026-12-29 P324 — the filing-evidence integrity closure (the compute-time snapshot + the override-derived GL) + the F7 supersession persistence

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (no mirror
feedback landed; act only on outcome/results feedback); Django 6.1 the
standing skip (the user's own instruction: focus on functionality/
code-quality/correctness/robustness via rigorous audit of the last
remediation waves); z_sandbox dev/demo warnings ignored BY DESIGN —
`https://ledgersg.jesspete.shop` + `https://ledgersg-api.jesspete.shop`
are the intentional dev/demo mirror (do not change the z_sandbox dev
env settings); `skills/` excluded from code checking, testing,
compilation.

**Register sources, all re-validated at source this session (2026-12-29)
against the P323 tree (`2398e012`, pushed and remote-verified):**
- `docs/session_654.md` + `docs/session_655.md` re-read — P323 fully
  closed and pushed (`2398e012` on remote main; the wave's own gates:
  pytest 5332/0/0 · vitest 1451/1451 · e2e 86/86 · badge 6869);
- the FIVE new independent audit reports
  (`Independent_Code_Review_Audit_Report_2026-12-28_1.md` … `_5.md`)
  read in full and **every register row re-validated against the
  current tree at source** this session — the N-1/N-2/M-1/M-2/M-3/
  M-4/M-5/L-01/L-1 rows below each carry their re-read seam;
- the three older reports' standing rows re-read — unchanged,
  all owner-side/deployment-side;
- the P323 plan's §3 standing rows re-read — unchanged (L-06 pillow
  watch: PyPI's latest stays 13.0.0 — the fix release STILL not
  shipped, verified this session; upgrade when 13.1.0 lands).

## §1 the validated register

**N-1 (CRITICAL — report _5's own headline find, re-validated at
source): a review-stage Box 7 override still posts the COMPUTED
apportionment to the ledger.** `review_return` writes
`box7_input_tax_claimable` (the override lane, P319/A) but never
re-derives `apportioned_input_tax`; `file_return`'s posting seam then
calls `post_apportionment_adjustment`, which reads THAT stale field —
`apportioned = getattr(gst_return, "apportioned_input_tax", None)` —
and debits 1600 by the COMPUTED figure while the statutory row files
the reviewer's Box 7. r5's exhibit: computed Box 7 = 135.00, reviewer
certified 0.00, filed Box 7 = 0 — **account 1600 was debited 135.00**
(the GL claims input tax IRAS was never asked for; expense understated).
The API's own apportionment note TELLS reg-34 businesses to override
Box 7 this way — the intended path, broken at the posting seam.
**Fix (Wave A):** the posting derives the journal amount from the
figure ACTUALLY FILED — `filed Box 7 − directly-attributable input tax`
(directly-attributable = `computed_box7 − apportioned_input_tax` at the
compute stage, i.e. the override's delta flows 1:1 into the posted
figure), quantized to cents (the GL's own granularity, HALF_UP); a
negative derived figure is a typed skip (`derived_negative` — the
never-block-the-filing doctrine; disclosed in `filing_declaration`),
never a silent posting of the stale computed figure.

**N-2 (HIGH — report _5, re-validated at source): the filing
declaration records REVIEWED figures as "computed".** `file_return`
builds `computed_snapshot`/`declaration_snapshot` from the ROW's
current values — the row `review_return` already overwrote — so the
statutory evidence says `computed_snapshot.box7 = 0` with
`overrides = []` (no override ever happened), and `snapshot_sha256`
hashes the WRONG baseline. Only the free-text `notes` line keeps the
true computed figure. **Fix (Wave A): schema rung v1.2.105 adds the
immutable compute-time snapshot columns `gst.return
.computed_boxes_snapshot JSONB` + `gst.return.review_evidence JSONB`;
`generate_f5` (all lanes — F5/F7/F8) persists the full 21-box snapshot
+ the apportionment block AT THE COMPUTE; `review_return` writes the
per-box evidence records (box, computed, reviewed, reviewer, reason,
at — the r5 audit's own demanded shape); `file_return` builds the
declaration's `computed_snapshot` from the PERSISTED snapshot and the
`overrides`/`override_divergence` arrays from the persisted review
evidence — the hash pins the true compute baseline. A pre-rung row
(NULL snapshot) falls back to the current row-read with the honest
`snapshot_source: "row_at_filing"` disclosure (the legacy tolerance
the P151 NULL-declaration doctrine set).**

**M-1 (MEDIUM — report _5 + _1, re-validated at source): the F7
`supersession_reversal` is never persisted.** The supersession block
mutates the in-memory `declaration` dict AFTER `gst_return.save()`
(the last save of the FILED row) — the POST response shows the
reversal entry id, a later GET returns none; the audit trail loses
the linkage. The FILED-row immutability trigger forbids a second save
of the statutory row — the fix is ordering, not a second save.
**Fix (Wave B): relocate the supersession stamp + reversal block ABOVE
the filing's own `save()` (before the FILED row lands), keeping it
inside the same transaction.**

**M-2 (MEDIUM — report _5, re-validated at source): a REFUSED
reversal reports as `no_apportionment_entry`.** With no open period
for the filing day both reversal candidates refuse (the F7 row itself
locks `period_end` once FILED); the block maps `None` →
`"no_apportionment_entry"` — indistinguishable from nothing-to-reverse.
The amend lane carries the same label. **Fix (Wave B):
`reverse_apportionment_adjustment` returns a TYPED result
(`{"reversed": entry, "skipped": reason}` —
`"no_entry_to_reverse"` vs `"reversal_refused: <verbatim cause>"`);
the F7 supersession block (relocated above the save — the refusal
cause dissolves: the F7 is not yet FILED in the DB when the reversal
walks its candidates) and the amend-lane caller both switch to the
typed shape and disclose the distinction in the declaration.**

**M-3 (MEDIUM — report _5, re-validated at source): the org PATCH
silently drops unknown fields.** `PATCH /api/v1/{org}/` with
`gst_filing_frequency`/`gst_dereg_date` returns 200 — the fields are
absent from `OrganisationUpdateSerializer`, DRF drops them, the user
believes the recording landed. **Fix (Wave C): `validate()` rejects
unknown top-level keys with a typed 400 naming the unsupported fields
(the P226 create-lane doctrine extended to the PATCH lane; the
serializer pins the honest contract — the org model carries no
filing-frequency/dereg-date write surface through this endpoint).**

**M-4 (MEDIUM — report _5, re-validated: the 3 files' fixtures end
fiscal periods on day 28): the date-fixture class fails on the 29th to
31st of a month.** `test_filed_period_ack_p134` +
`test_tax_point_warning_p130` + `test_f7_supersession_reversal_p318`
construct `_today.replace(day=28)` / `date(y, m, 28)` period ends —
run on the 29th-31st, "today" falls OUTSIDE the fiscal period and 10
rows fail (the r5 audit's own gate run showed exactly 10). **Fix
(Wave D): `calendar.monthrange`-derived month-end for the fiscal
period end (month-end is always inside the period); no behavior code
changes.**

**M-5 (MEDIUM — report _5 + _1, re-validated at source + DDL): the
ORM retention residual — `Payment.org` inherits `on_delete=CASCADE`
from `TenantModel` while the DDL says RESTRICT.**
`banking_payment_org_id_fkey` → `confdeltype='r'` (verified in the
live catalog this session); the model never overrides the FK. The
P318 statutory family closed `threshold_snapshot`/`bank_transaction`/
`journal_entry` with PROTECT mirrors — Payment is the last member.
**Fix (Wave E): the explicit `org` PROTECT override on the model + an
ORM-vs-DDL sweep row (every PROTECT org-FK ORM override matches a
RESTRICT `pg_constraint` action — the drift detector the audit's own
"add an ORM-versus-pg_constraint test" fix asked for).**

**L-01 (LOW — report _5's decimal-gate row, re-validated in node this
session): the web decimal-gate's exponent-branch leading-zero
undercount.** `expandDecimal`'s exponent branch strips leading zeros
from `digits` BEFORE computing the point — `"0.0000001e0"` counts as
1 decimal place instead of 7 (the plain branch is correct; the bug is
exponent-form-only; `integerDigitsOf`'s own docstring example
"0.5 → 0" pins the intended leading-zero semantics). **Fix (Wave F):
the arithmetic rewrite — the point computes from the UNSTRIPPED
integer-part length; the strip moves to the integer-digits OUTPUT only
(the fraction keeps its magnitude-carrying zeros). The RED rows ride
the existing unit family (the module gates five dialogs).**

**L-1 (LOW — report _5's UX row, re-validated at source): the
`reviewed_boxes_divergent` refusal tells the user to route corrections
through the review seam — but a REVIEWED row can never be re-reviewed
(`review_return` refuses non-COMPUTED), so the named remedy is a dead
path for the very state the gate fires in.** **Fix (Wave G): the
message states the honest remedies — a confirming tender (file the
reviewed figures as-is), or force-recompute the corrected books and
review them again; the review seam is named only for the row that can
actually take it (COMPUTED).**

**L-2 (LOW — report _5's lint-gate row, re-validated at source): the
ruff-path hardcodes in the lint-gate tests.** The three lint-gate test
rows hard-code `apps/backend/.venv/bin/ruff`; a venv at any other path
(the r5 audit's own run) fails the row. **Fix (Wave D rider): the
tests resolve the interpreter's own `sys.executable` sibling ruff
(the venv-portable shape), keeping the repo-venv path as the fallback.**

**Rejected as not-reproducing (this session's re-validation):**
r5's L-5 demo-password claim — every doc surface re-read this session
says `demo1234pass` (README, AGENTS, CLAUDE, the dev-sandbox skill,
DEPLOYMENT); no divergent literal found. Registered as a
documentation no-op, not a wave row.

## §2 Execution order

- **Wave A** — the filing-evidence integrity closure (N-1 + N-2 +
  the schema rung v1.2.105): the schema rung (two nullable JSONB
  columns, census holds 48/158) + the model mirror fields +
  `generate_f5`'s snapshot write (all three lanes) + `review_return`
  's evidence write + `file_return`'s declaration re-sourcing +
  `post_apportionment_adjustment`'s filed-figure derivation. RED
  family first (the snapshot/existence/shape rows + the N-1 GL row:
  after a review override of Box 7, account 1600 equals the FILED
  Box 7).
- **Wave B** — M-1 + M-2: the supersession relocation + the typed
  reversal result (both callers). RED rows: the supersession
  reversal entry_id PERSISTS on a later re-read; the refusal cause
  is distinguishable from nothing-to-reverse.
- **Wave C** — M-3: the PATCH gate. RED rows: unknown field → 400;
  known fields untouched.
- **Wave D** — M-4 + L-2 rider: the month-end fixtures + the
  ruff-path portability.
- **Wave E** — M-5: the Payment PROTECT override + the ORM-vs-DDL
  sweep row.
- **Wave F** — L-01: the decimal-gate arithmetic rewrite (RED rows
  on the existing unit family).
- **Wave G** — the message rows (L-1's divergence remedy + M-2's
  skip-reason distinction surfaced to the user).
- **Gates** — full pytest (the canonical bare invocation), vitest
  full suite, mypy/ruff/tsc/eslint, e2e, the coverage pair
  (hooks-tier pin not lowered), the corpus re-pin (manifest/
  CHANGELOG/README/AGENTS/PAD/CLAUDE/SKILL/poster/docker family/
  hostinger/dev-sandbox skill + TESTING) to the new counts.
- **Deliverables** — screenshots (PIL-verified) under
  `docs/screenshots/`; the `.env.example` zero-drift re-verify;
  `docs/DEPLOYMENT.md` as the full fresh-host step-by-step (from
  `git clone`); `API_CLI_Usage_Guide.md` re-validated against the
  remediated codebase; `docs/ledgersg_poster.html` aligned;
  `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md` updated
  with this session's own environment lessons; the backend-Docker
  4-file improvement (`apps/backend/docker-compose.yml` +
  `docker-initdb/02-test-db.sh` + `backend_api_service_docker.sh` +
  `tests/check_docker_health.py` — the fully-contained backend-API
  cloud posture) + the alternative-deployment notes in README/
  AGENTS/CLAUDE; the `docker/` second config family refreshed to the
  remediated tree (`docker-compose-z-dev-sandbox.yml`, `README.md`,
  `z-sandbox-tests-execution_SKILL.md`, `run_z_sandbox_tests.sh`,
  `env_settings_explained.md`, `z_sandbox_last_refresh_summary.md`);
  `worklog.md` + this plan's own closure; the commit + the SSH-wrapper
  push to main.

## §3 Standing rows (unchanged)

- z-mirror 镜像重建 — owner-side; act only on feedback.
- Django 6.1 — the standing skip (the user's instruction).
- C-01/C-02/C-03/H-01 — owner-side/deployment-side (the intentionally
  dev/demo mirror posture per the user's instruction; the git-history
  credential incident + the restore runbook rehearsal are owner-side
  containment actions).
- H-02/H-03 (InvoiceNow transaction-date seam + the mandate cohort/
  exclusion taxonomy) — registered for their own waves (tax-advice
  dependent); the M-7 populated-upgrade drill extension (now to the
  v1.2.105 chain) rides the next schema-parity wave.
- M-6 (branch protection) — owner-side (GitHub settings).
- L-3 (residual-input-tax acknowledgment), L-4 (the 18 CASCADE FKs'
  retention classification) — registered, next waves.
- L-06 pillow (CVE-2026-137940) — the fix release still not shipped
  (PyPI latest stays 13.0.0, re-verified this session); upgrade when
  13.1.0 ships.
- The hooks-tier coverage pin — never lowered.
