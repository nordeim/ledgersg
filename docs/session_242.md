# Session 242 — P109: the partial-exemption apportionment sprint

**The task:** the standing P108-task template (the third re-issue
post-P108) — refresh, review the core docs + the session logs
239/240/241 + the P108 plan + the worklog, rebuild the environment,
audit with the repo skills, the mobile-nav check, the full matrix,
review the two 2026-12-06 audit reports against the codebase, create
+ validate + execute a remediation plan (TDD), the screenshots, the
docs batch, the worklog, the commit + the push.

**The finding (the decision this session made):** sessions 239/240/241
each concluded "P108 complete, nothing remains; the P109 forward
register unchanged — tell me if you want the sprint". The user's
standing template re-arrived a THIRD time carrying
"meticulously plan to create a comprehensive remediation plan … to
fix the identified and validated codebase issues, bugs and gaps" +
"Proceed with your best decisions and judgment on any open
decisions" — read together with the three-session-old register: the
authorization to START the P109 sprint on the forward register's own
head item (the audits' biggest open statutory gap). The statutory
basis was then re-verified against the PRIMARY source (the IRAS
e-Tax Guide "GST: Partial Exemption and Input Tax Recovery", 6th
ed. — fetched + text-extracted live: the para 2.4 residual-input-tax
definition, the para 7.1 standard-method formula, the para 7.2
whole-percent rounding, the reg-28 De Minimis thresholds) before the
plan was written.

**The sprint (P109 — schema v1.2.17, TDD RED-first, 39 backend tests
+ 4 vitest + 2 e2e):**

- **A** — the attribution storage + the TX-RE residual code:
  `gst.tax_code.is_residual_input_tax` + the TX-RE SYSTEM seed (Box 5
  YES, Box 7 never by code — the claim is the ratio's job); the
  `gst.return` attribution block (residual pool, the WHOLE-percent
  rate, the apportioned claim, the reg-28 flag); 35 objects / 117
  policies UNCHANGED; the idempotent P109 block (the guarded INSERT —
  NULL org_id rows are distinct in PostgreSQL, the UNIQUE constraint
  cannot catch a duplicate; the DO-block constraint re-add —
  PostgreSQL has no ADD CONSTRAINT IF NOT EXISTS, the P104
  precedent).
- **B** — the computation, both truths one basis: the raw pool in
  `get_f5_box_amounts`; the standard method applied in `generate_f5`
  under the row lock; the SQL twin re-installed with the same seams;
  the GL invariant residual-aware; the de-minimis DISCLOSES only.
- **C** — the date-line residue (R2-M-05's last production site):
  the gst views' SGT-aligned local date + the no-bare-today standing
  gate.
- **D** — the read surfaces + the web batch: the serializer's
  `apportionment` block + the reg-28 warning + the rewritten mixing
  note; the reports-page F5 card; the e2e pair (the API round-trip +
  the card walk, month 9); vitest ×4.

**The honest recount:** (1) the first schema reload hit ONE new
syntax error — `ADD CONSTRAINT IF NOT EXISTS` is not PostgreSQL; the
DO-block exception handler closed it (the two pdpa_breach_log
"does not exist" errors were verified PRE-EXISTING at HEAD via a
git-stash reload). (2) The 35/117 schema test first asserted the LIVE
table count — order-dependent (Django's migrate adds two core-schema
infra tables at suite time, the session-30 lesson) — fixed to the
file-derived count (the P91 doctrine). (3) The standalone e2e
bootstrap needed a valid ACRA-format UEN (the probe org creation
failed twice on the format validation before the runner's own
minting form was mirrored). (4) The e2e quiet-month doctrine: month
11 is P108's, month 10 its gate period, the current month p11's —
P109 took month 9.

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **1846 ×2** (45.80s / 45.89s) |
| Web vitest | **920/920** (113 files) |
| e2e:full | **81/81** (the f5-apportionment pair included) |
| Mobile-nav probe | **17/17 — 49th consecutive verdict: NO TailwindCSS v4 bug** |
| rls_smoke (`ledgersg_app`) | **13/13** |
| Corpus / Docker static | **4/4** / **35/35** |
| DB schema | **v1.2.17** on BOTH DBs (the idempotent patch path), 35/117 unchanged |
| tsc / eslint / env sweep | 0 / 0 errors (1 pre-existing warning) / zero drift |

The P109 screenshots 1040-1045 pixel-verified (the money shot: the
F5 apportionment card — the 61% rate, the 9.00 pool, the 5.49 claim
— provisioned by the throwaway-org script
`provision_p109_screenshot.py` whose fixture contract asserts the
computed workings before the capture).

**The docs batch:** the P109 plan; the corpus manifest + the six
status surfaces (1846 · 920 · 81 = 15 + 66 · badge 2847); the
README/AGENTS/CLAUDE status heads + the Current-Status rows + the
known-limitations rewrite (the apportionment item's modelled part +
residuals; the TX-RE item SHIPPED) + the tax-codes table's TX-RE row;
the DEPLOYMENT revision preamble (the P109 re-verification) + the
§7 expected output + the 16-ladder v1.2.16 → v1.2.17 row; the API
guide 3.43.0 + the P109 Addendum (the statutory basis, the TX-RE
semantics, the compute contract with the worked example, the read
surface, the date-line note); both posters (ds1: the P109 history
line + the 1846 stat; qw4: the 2847/P109 counter + the 109-sprint
counter + the terminal's live count); the sandbox skill's §8
readiness numbers post-P109; the root .env.example's P109
re-verification entry (zero drift — the sweep re-executed live).

**The forward register (P110 candidates, unchanged unless the user
names them):** the directly-exempt input-tax attribution leg + the
annual/longer-period true-up + the reg 33 numerator rules + the fixed
input recovery rate orgs (each disclosed, each riding the override
path) · M-04's pure pre-invoice-deposit GST documents · M-08
prescribed periods / F7 / F8 / IGDS · the official PINT-SG artefact
vendoring + the live AP round-trip · the broad-except narrowing
batch (44 sites) · L-06 hermetic posture · the PAD/doc-corpus
archival refactor · the repo-wide query budget · MFA (long-term) ·
the live Docker build proof (no daemon in this sandbox).
