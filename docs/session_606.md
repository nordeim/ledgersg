# Session 606 — P300 (2026-12-25): the boot gate's own arithmetic — the E111 lexical-max repair + the landed update report's archive-tier redaction

The recycle dropped the services this time (PG17 + Redis both down at session start,
the substrate intact: the data directory, the Redis binary, the venv, the
node_modules — the cheap recovery, `pg_ctl start` + the Redis re-daemonize). git pull
fast-forwarded cleanly over `08318bab` (the P299 wave, session 604) to `1c66a39b` —
the owner's two commits carrying `docs/session_605.md` (the P299 execution
narrative upload) and the NEW audit landing: `docs/
Independent_Code_Review_Audit_Report_2026-12-23_consolidated_report_update.md`
plus the wave-2 evidence log folded into the consolidation file.

The wave's inputs (the standing mandate, the three channels over commit
`08318bab` — a fresh-eyes subagent pass + a personal source verification of every
finding + the register re-validation — plus the update report's verdict table
re-validated at HEAD): **the headline pair, the INTERLOCKED defects**. (A1) the
P244 E111 rung-drift boot check executed `SELECT max(version)` — the VARCHAR
lexical max — so a fully-runged volume holding BOTH '1.2.99' and '1.2.101' rows
answered '1.2.99' and the check FALSE-FIRED "the ledger trails the schema file"
on every volume that had received all rungs since v1.2.100 landed (P294):
observed live on both dev databases first-hand (the histories contain the
1.2.100/1.2.101 rows; `manage.py check` fired the false warning). The
`_version_tuple` doctrine existed for exactly this — the P294 a2-probe fix's
own comment names it — the P244 check was the family's missed member. (A2) the
p244 a6 pin's aligned-arm filter `endswith("schema_rung_drift")` never matched
the check's real id `ledgersg.E111` — a TAUTOLOGY that masked the false warning
(the docstring also promised a trailed-ledger arm the test never had). The
interlock: a correct filter would have gone RED at v1.2.100. Plus (B1) the
update report's one actionable expansion — CON-C3's archive tier: 9 committed
JWT literals across 3 `docs/archive/` files (grep-verified); (C1) the b3 pin's
clock vacuity (the assertion loop never ran on the current clock); (D1/D2) the
parity gate's exit-precedence gap + the auth_ exclusion's unpinned premise. The
fresh-eyes pass's clean dimensions: the P299 Wave A fix verified exhaustive
(1,872 registration×offset×day combos, 0 mismatches), the exit contract driven
on every path, the injection matrix clean.

The plan (validated before writing): `docs/REMEDIATION_PLAN_2026-12-25_P300.md`
— the finding register, the waves, the gate matrix, the open decisions.

- Wave A (RED-first: the corrected aligned arm FAILED on the current tree — the
  live test DB's ledger holds the trap shape): the E111 numeric truth — the
  check fetches the version ROWS and computes the numeric-tuple max (the
  `_version_tuple` doctrine; malformed rows skipped boot-safely; the empty
  ledger keeps the warning posture); the warning renders the TRUE newest rung;
  the a6 pin re-aimed in place (the real-id filter + the promised drifted arm);
  +2 pins (`tests/security/test_e111_rung_drift_p300.py`): the stubbed trap pair
  + the t2 auth_-premise guard (the schema file owns no auth_-prefixed table
  in the seven app schemas — the P299 exclusion's premise pinned). GREEN:
  12/12 in the family slice; the live `manage.py check` answers no E111 (the
  standing ratelimit W001 alone remains).
- Wave B: the CON-C3 archive-tier redaction — 9 literals across 3 files to the
  `[REDACTED-SESSION-CREDENTIAL-P300 — revoke the lineage; see the register]`
  marker (the full HS256 access tokens in `docs_updated.md` + the truncated
  mock shapes including the `eyJ0eXAiOi…` header variants); the tree-wide QA
  gate: `docs/archive/` answers ZERO eyJ residue; the revocation + history
  scrub stay owner-side (the register's standing row, joined by the archive
  lineage family).
- Wave C: the b3 clock re-anchor — the clock-relative registration lands on
  the CURRENT month's own residue class mod 3, ~7+ months back (the pre-fix
  walk's cursor grid then necessarily contains the current month — the 4-of-12
  discrimination widened to 12-of-12) + the `assert missing` non-vacuity
  guard; the removal drill verified RED on the reverted pre-P298 walk (the
  still-open quarter 2026-12-01→2026-12-31 caught), restored byte-exact →
  GREEN 9/9.
- Wave D: the parity gate's doc-truth tail — the exit-contract docstring names
  the both-fail precedence (a failed scratch-drop answers exit 2 even over a
  drift verdict — the drift message still prints) + the `_psql()` /
  `_validated_user()` refusal prints join stderr; the 7 contract pins + the
  gate itself re-ran PARITY across the 11 dimensions.
- Wave E (the standing deliverables): the mobile-nav 11-point probe — the 67th
  consecutive no-Tailwind-v4-bug proof (live at 375×812 through the real UI
  login on a freshly minted pair — the register + verify-email ceremony, the
  console backend's quoted-printable `=3D` normalization); the five-shot
  screenshot set PIL-verified 5/5 (all md5-unique; the login shot needs
  `cookies clear` + reload — the HttpOnly refresh cookie silently restores the
  session across a full reload, amending the P299 note); the .env.example
  sweep zero drift; the corpus re-pin after the definitive observation (the
  manifest 5137/1394/86/6617/session_606, the poster, AGENTS/PAD/CLAUDE/README/
  TESTING/DEPLOYMENT, the Hostinger skill, both docker lines, the dev-sandbox
  skill's session notes, the API guide's P300 Addendum, CHANGELOG 3.122.0, the
  orchestration script 2.40.0).

The in-wave empirical find (the definitive run's own flake, fixed
family-wide): the first full run's single failure — a `uq_account_org_code`
UniqueViolation inside the p274 l3 test — reproduced the P294
run-unique-mint doctrine's class: the settlement-family fixtures minted
account codes from `uuid4().hex[:3]` (12 bits — 4096 values), so
within-org collisions ride the birthday bound across the suite's
back-to-back mints. The family repair: 15 mint sites across 9 test files
widened to `hex[:7]` (28 bits) formatted `:08d` — inside the schema's own
code constraint; the 9 family slices re-run green.

The definitive gates (all observed first-hand): pytest 5137 collected — 5134 +
3 re-pin-owed (the expected poster-era class: the sprint-surface pins) → the
corpus re-pin → the corpus gates re-verified green (p213 13/13, p228 4/4, p84
4/4, p178 6/6) · vitest 1394/1394 (169 files, ZERO warnings — no web surface
change, the baseline is the final-tree observation) · e2e 86/86 (the canonical
`npm run test:e2e:full` minted-credentials runner) · tsc 0 · eslint 0 · npm
audit 0 high (both modes) · ruff ×3 0 · mypy 0/0 + 3428/3428 (the new file
typed at birth — zero new findings) · warnings-ratchet 0/0 (re-run after the
big suite — the concurrent-DB interference answered a partial-collection
refusal the first time) · census 48/158 dev / 158 policies both (the test DB's
auth-residue is the P299-documented posture) · `make schema-parity` PARITY ·
badge 6615 → 6617.

The REGISTERED items after P300: the standing owner rows (the PAT + lineage
revocations — joined by the archive JWT lineage family, the git-history scrub
decision, branch protection, the dev-mirror posture family, Django 6.1,
z-mirror — the owner's, independent), the tax-owner ruling family (the
staggered-cycle ASSIGNMENT row — a data-entry fact), FIN-01 netting, OPS-01
pagination, BCRS, SB-I, S-L2, the step-up sid alignment, the org-FK family,
the p243 family's raw env-honour, the parity gate's fixed scratch name +
hardcoded census ratchet, A2 status-blind membership, the dropped VERBOSITY
belt, the CI-lane follow-ups, and the fresh-eyes I-class rows (the clock-gated
pins, the raw PGUSER argv re-read, the legit-$ refusal nuance, the
source-text c-pins).

The suggested next step: the owner's z-mirror re-run at this tree (NO rung to
apply — v1.2.101 holds; the E111 numeric fix, the pin re-aims, and the archive
redaction re-validate there); the next authoring wave's first input is the P300
changeset self-audit over the same three channels.
