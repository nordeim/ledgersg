# Session 616 — P305 (2026-12-25): the capture-side's own doctrine + the mirror's own arithmetic

The sandbox was FULLY reset this round — the recycle's first full rebuild
(the repo, the venv, node_modules, and Redis all wiped; the PG data dir
alone survived, partially: `pg_ctl` refused to start with "could not open
directory pg_notify" — the recycle had dropped the data dir's EMPTY
subdirectories. The recovery: re-create `pg_notify pg_stat pg_stat_tmp
pg_serial pg_snapshots pg_twophase pg_commit_ts pg_dynshmem pg_replslot
pg_tblspc pg_logical/{snapshots,mappings}` (all chmod 700) → the server
started → the databases, the roles, AND the demo substrate were all
intact — login 200 with no re-bootstrap). The rebuild ran the repo
scripts' four legs (setup_pg_z's recovery shape + setup_leg_redis + the
venv + the web/npm/chromium) + the `.env` contract + `manage.py migrate`
+ both dev servers. The census re-observed **48/158 on BOTH databases**
BEFORE any change — the P304 baseline intact. git fetch answered two
commits behind: the owner's `ad1d6625` + `9c9257da` — the owner's
post-P304 landing.

The wave's inputs (the standing mandate over commit `eafca915`, the three
channels): the fresh-eyes subagent register — the P304 code change real
and behaviorally exact for its two pinned shapes (the guard rejects the
leading-zero and Nd headers, the canonical header passes, zero behavior
change for the real repo header; the mock targets verified empirically
including the teardown restoration; the family slice 7/7 real; the corpus
counts consistent at HEAD across all 17 named surfaces) — with the residue
the E111 family's own next surface: **F1 the CAPTURE-side escape** (the
header regex `Version:\s+(\d+\.\d+\.\d+)` captures a PREFIX — a
hand-edited 4-part header `'1.2.101.1'` truncates to `'1.2.101'`, passes
the P304 guard clause-for-clause, and equates a canonical ledger — the
truncation false-silent; a 2-part `'1.2'` answers the None-silent the
same way); **F2** the t6/t7 pins never assert the arm's
id/level; **F3** t7 lacks the Nd value-naming assertion; **F4** the
manifest's byte-format drift (1-space indent, no trailing newline);
**F5** the guard's `len==3` clause was tautological under the 3-group
capture (the fresh-eyes' own note — it dissolves with the F1 fix);
**F6** the dev-sandbox SKILL's ladder only LOCALLY newest-first (the
pre-convention segments); **F7** the Hostinger arithmetic row's range
label lags one wave; F8 the cross-register F-label collision
(informational). The owner's landing read in full: session_615 (the P304
continuation narrative), the consolidated register's **wave-5 §15** (the
loop protocol's third mode — the register's first PRE-COMMIT catch; the
name doctrine reaching the register's own prose, §8 row 27; the E111
family COMPLETED verdict), the consolidated-report summary, the start
log 14, and the **z-mirror rebuild log** — the mirror's own arithmetic:
the `--no-cache` rebuild validated P304 end-to-end (backend **5142/0/0**
the second consecutive run per the P51 discipline, vitest **1394/0/0**
169 files, census 48/158 both DBs, the tunnel login green, the demo
password verified, the `P304/A` marker present in the container with the
old naive parse gone) — **the z-mirror re-aim row CLOSED on the received
feedback**.

The plan (validated before writing):
`docs/REMEDIATION_PLAN_2026-12-25_P305.md` — the finding register, the
waves, the gate matrix, the open decisions (the CON-M2 residual
re-validated with the adoption-trap find, registered for P306's
doctrine-class pass).

- Wave A (the code side — the fresh-eyes F1 row dispositioned by the
  doctrine pass): the E111 capture-side completion — the regex widens to
  the FULL dotted-digit run (`\d+(?:\.\d+)*\.?`), so the guard's
  `len(file_parts) == 3` clause carries the verdict for the first time
  on this surface: a 4-part hand-edit `'1.2.101.1'` answers the
  malformed-header warning arm naming the raw full header (both the
  leading-zero and Nd shapes unchanged); a 2-part header answers it too
  (the None-silent closed); a trailing-dot shape lands in the warning
  via its empty 4th part. The canonical capture is byte-identical —
  `'1.2.101'` over a canonical ledger still answers `[]` (the live boot
  check re-observed clean — no false fire). **Both shapes reproduced
  live on the check function BEFORE the fix** (the session's own probe:
  the 4-part header over a canonical ledger answered `[]`; the pure-regex
  evidence: the old pattern captured `'1.2.101'` from `'1.2.101.1'`).
  +1 pin t8 (RED-first observed on the pre-fix tree) + the F2/F3
  hardening riding the same file (t6/t7 gain the
  `id == "ledgersg.E111"` + `Warning`-level assertions; t7 gains the Nd
  value-naming). The E111 family slice 8/8; ruff/mypy clean on the
  touched files. Backend **5142 → 5143**.
- Wave B (the mirror's own arithmetic + the audit's own honesty): the
  committed rebuild log's 27 published dev-default values redacted at
  HEAD per the P301 marker pattern — the CON-C3 archive-tier doctrine's
  newest member (the register's §15.2 pre-commit catch, committed
  as-is by the owner in `9c9257da`; the equality classification the
  register's own: no new credential value, the exposure the
  pattern-growth — the redaction stops it at HEAD; history stays the
  owner's scrub decision). The manifest's byte format restored (the
  2-space indent + the trailing newline); the Hostinger arithmetic row's
  range label re-aimed (`P245→P303` → `P245→P305`); the dev-sandbox
  SKILL's two pre-convention ladder segments annotated with the era note.
- Wave C (the standing deliverables): the mobile-nav 11-point probe —
  the **72nd consecutive** no-Tailwind-v4-bug proof (live at 375×812
  through the real UI login on a freshly minted pair — the register +
  verify-email ceremony with the token extracted from the
  `core.email_outbox` body's confirm-URL scoped to the probe's own
  email; the 11 points: the hamburger aria-label flip, the 8-link
  drawer, the computed `transition-property: transform, translate,
  visibility`, the link navigation with auto-close to `/reports/`,
  Escape, the backdrop coordinate click, the X button,
  unmounted-after-close, zero console/page errors); the five-shot
  screenshot set PIL-verified 5/5 md5-unique (the login shot after
  cookies clear + reload; the reports shot via the in-app nav anchor);
  the .env.example zero-drift sweep (the 48-row backend file covering
  every code-read variable — `TEST_REDIS_URL` the documented no-row; the
  web's keys covered — the commented rows + the framework built-ins;
  the root index intact); the vitest + playwright suites re-verified
  green via the established lanes (no config churn); the corpus re-pin
  AFTER the definitive observation (backend **5143**, vitest **1394**,
  e2e **86**, badge **6623**; the manifest note re-aimed to
  P305/session_616 + the F4 byte format restored; the runner
  expect-lines 5142 → 5143 ×3 sites — the p178 parity law; the version
  cells 3.126.0 → 3.127.0; the orchestration script 2.45.0;
  ledgersg_SKILL 2.81.0; the API guide's P305 Addendum; the poster's
  count cells + the sprint label + the plan links + the meta
  description; the docker family's count rows; the Hostinger rows; the
  PAD's Test Coverage rows; the CLAUDE backend row; the dev-sandbox
  SKILL's P305 session notes at the ladder top).

The CON-M2 FROM-version residual — RE-VALIDATED this session per the
standing instruction (the outstanding row re-checked before planning):
13 scripts still lack `_rung_pre_flight` (`apply_p227_bodies.py` +
`apply_p228–p243` ×12; the register's P298-era "15 of 33" is now 13 —
P299/Wave D brought p288/p294 in); the DDL-before-census ordering
confirmed at source in `apply_p243_rung.py` (the DDL lands at
`:147-154`, the census probe at `:155-182`). The re-validation's own
find — **the adoption trap**: the shared `_rung_pre_flight` verbatim
would REFUSE genuine pre-v1.2.82 baselines (the gate reads "core schema
present + no rung-ledger table" as a DAMAGED volume → refused → exit 1)
— breaking the exact .81 upgrade path those era scripts exist to serve
(the P263-era regression class the era-aware allow-list was built to
avoid). The correct shape is a FROM-aware variant (a pre-.82 volume
PROCEEDS with its census FROM-pair pre-checked BEFORE the DDL; a
post-.82 volume answers already-ahead/refused per the shared gate's
verdicts). REGISTERED for the next doctrine-class pass — a
design-bearing change over 13 scripts, never a mechanical adoption,
never a rider on this wave's capture fix (the P304 decision-#2
principle: one doctrine row per wave).

The definitive gates (all observed first-hand): pytest **5143/5143
zero-skip** (the definitive clean run; the baseline's 4 failures
decomposed: 3 re-pin-owed poster-era pins [the p213/p228 class — the
P305 plan file existed while the poster still named P304; resolved by
the re-pin] + 1 transient lint-gate flake [the mid-edit contamination
class — the baseline overlapped this session's Wave A edits; green
standalone immediately after]) · vitest **1394/1394** (169 files) · e2e
**86/86** (the canonical `npm run test:e2e:full`
minted-credentials runner, the logout-blacklist teardown green — the
FIRST run's 29 failures were resource-contention transients: it
overlapped the concurrent pytest + vitest baselines; the isolated
re-run answered 86/86 clean in 6.7m — the contention lesson rides the
dev-sandbox SKILL's P305 notes) · tsc 0 · eslint 0 · npm audit 0 high
(both modes) · ruff ×3 0 · mypy 0/0 + tests 3428/3428 ·
warnings-ratchet 0/0 · census 48/158 both DBs · `make schema-parity`
PARITY across the 11 dimensions (the direct invocation with the PG env
contract) · mobile-nav 11/11 (the 72nd consecutive) · screenshots
PIL-verified 5/5 · the durable eyJ sweep tree-wide → zero live literals
· the archive-tier Z_SANDBOX sweep → zero surviving values (the §15.2
marker verified ×27) · badge **6623** (5143+1394+86, recomputed from
the observed trio).

The REGISTERED items after P305: the CON-M2 FROM-version residual
(re-validated — the 13-script inventory + the naive-adoption trap
documented as the design constraint; the next doctrine-class pass's
row), and the standing rows unchanged (the owner-side revocation family,
the tax-owner ruling family, FIN-01 netting, OPS-01 pagination, BCRS,
SB-I, S-L2, the step-up sid alignment, the org-FK family, the p243
family's raw env-honour, the parity gate's fixed scratch name +
hardcoded census ratchet + the D3 views-dimension latent, A2
status-blind membership, the dropped VERBOSITY belt, the CI-lane
follow-ups, D1's ledger COMMENT [rung-bound], D2's mint family boundary,
the t3 header coupling, the certification-copy phrasing note, the
pre-existing stale cells [the N-3 doctrine class: the poster's
41-vs-40 split], the loose `isdigit()` sites [no int() consumer], the
`.before` hygiene file [owner-bound to CON-C1], Django 6.1 [the
standing skip], z-mirror [the row closed on the received feedback — the
next cycle re-aims at 5143 through the manifest-driven runner]).

The suggested next step: the next authoring wave's first input is the
P305 changeset self-audit over the same three channels + the CON-M2
FROM-aware pre-flight design pass (the registered doctrine-class row —
the trap documented in this wave's plan is the constraint to honor) +
whatever the owner's next audit landing carries.
