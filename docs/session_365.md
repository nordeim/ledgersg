# Session 365 — P178: the lint-scripts gate-honesty repair + the z-sandbox count re-pin + the M-08 DB-CHECK rung + the F-7 WebAuthn step-up sid gate

**2026-12-11 · base `8f78e8a3` (the owner's session_364 raw-log over the pushed P177 `77e1b0b6`) · schema rung v1.2.47 CONSTRAINT-ONLY — the census UNCHANGED at 39/129/34 · plan: `docs/REMEDIATION_PLAN_2026-12-11_P178.md`**

## The mandate and the state at start

The owner's full cycle chain (refresh → docs → env → audit → mobile-nav →
vitest/playwright verification → the two audit reports validated → the
remediation plan → TDD execution → screenshots → .env.example → the
docs/Docker batch → worklog → commit + push). The sandbox was
fully-recycled between sessions: the repo was re-cloned at `8f78e8a3`
(the owner's session_364 raw-log; the polished log for this session is
365).

The environment was REBUILT (the full-wipe-minus-PG shape): the PG 17
rootless install + the data cluster SURVIVED — the classic
partial-survival shape whose FATALs (`pg_notify`, then `pg_tblspc`)
were cured by re-creating the lost empty housekeeping subdirs by hand
(never wiping the cluster — both DBs, the beat rows, and the demo
substrate landed intact at v1.2.46); Redis 7.2.5 was rebuilt from
source; the venv + node_modules + the matching chromium-1208 were
reinstalled as three parallel marker-driven legs. The baseline gates
re-ran green BEFORE any change: pytest 3000/3000 ×2 (84.9 s, 85.3 s)
· vitest 1118/1118 (138 files, foreground, 211 s) · e2e:full 86/86
(6.3 m) · tsc 0 · eslint 0E · mypy ratchet 0/0 · rls_smoke 13/13 ·
mobile-nav **17/17 — verdict #147: NO TailwindCSS v4 bug** + translate
PROBE PASS · env sweep zero drift · corpus/census/Docker gates green ·
the typing remainder re-measured (4045/275, unchanged). The mandated
core-docs review ran as two parallel condensed-briefing passes
(AGENTS/CLAUDE + README/PAD/SKILL); session_363/P177/worklog/session_364
were read in full and validated against the code (all P177 legs
landed: the tenant-window repair, the five-surface enrolment panel,
the v1.2.46 lister default — verified in BOTH live DBs).

## The audit re-validation — the SIXTH live-find cycle

Both 2026-12-09 reports re-validated finding-by-finding at the live
tree: report 1 = 25 CLOSED · 3 PARTIAL (M-04 accepted-design, M-06
scope-half, M-08 — **the DB-CHECK leg closed this cycle; the
GL-sourcing leg stays registered**) · 1 N-A; report 2 = 16 CLOSED
(I-04 re-verified closed at P177 — the tenant-window repair holds) ·
1 PARTIAL (H-02 ADR-deferred) · 1 OPEN registered product decision
(I-05) · 2 N-A.

- **F-1 (MEDIUM, the live find — CONFIRMED BY EXECUTION): the
  Makefile's own `lint-scripts` target is standing-RED — 49 E501
  violations across 11 repo scripts (the bump_status_corpus family
  P154→P177 + e2e_endpoint_freq_p113.py + p173_postfix.py), 44
  already present at the P176 and P177 bases, P177's own bump script
  contributing 5.** The divergence: the P176/P177 verification
  matrices claimed "ruff 0 all three gates" — but the sessions'
  third gate was the repo-root DEFAULT profile (`ruff check
  scripts/` — ruff's default E4/E7/E9/F rule set EXCLUDES E501, so
  it passes), not the Makefile's own target (whose closed-class
  selector INCLUDES E501 under the root pyproject's
  line-length=100). The P160 gate-honesty suite pins the bare +
  mechanical invocations but never the scripts gate — the exact
  honesty gap P160 itself was built to close. The Makefile's own
  comment ("a gate nobody runs is a rubber stamp") is the indictment.
- **F-2 (MEDIUM, verified by reading): the z-sandbox mirror's
  expected totals are three sprints stale** — `docker/
  run_z_sandbox_tests.sh` (five spots) and `docker/README.md`'s
  "Expected suite totals" row pin 2931/1075/86 (the P175-era
  counts) vs the manifest's 3000/1118/86; the README's provenance
  row even carries the older "2940 passed". The mirror's own
  purpose ("the same test results validated independently")
  requires the counts to track the manifest — the mirror runs the
  SAME suites from the SAME mounted tree.
- **F-3 (the M-08 registered residual leg): the schema has no CHECK
  pinning the statutory FILED/AMENDED record's Box 13
  non-negativity.** The P146 service gates (the negative-override
  entry refusal + the filing-boundary refusal) are the only guards;
  a future service regression could file a negative Box 13 (IRAS
  accepts none — the myTax form rejects it) with nothing at the
  schema layer to stop it. The derived-total CHECK family
  (chk_box4_total / chk_box8_net / chk_box18_net / chk_box20_total)
  was missing its statutory member. Both live DBs probed: ZERO
  negative box13 rows.
- **F-4 (the F-7 registered polish row): the WebAuthn step-up
  finish's sid-less arm answers 200 with a dead window.** The TOTP
  arm refuses a sid-less caller with the typed `step_up_sid_missing`
  BEFORE any code check; the passkey arm let the finish COMPLETE —
  it consumed the challenge, wrote `mfa_step_up_sid=None` (the P175
  clearing semantics), and returned 200 with `step_up_expires_at`:
  a window the gate can never honor (`require_step_up` demands sid
  equality). The operator saw success, retried, and hit the SAME
  403 — the loop's only exit was guessing.

## The sprint (TDD RED-first)

- **Leg A — the lint-scripts gate-honesty repair.** RED 4 rows (the
  gate-running subprocess row — the P160 suite's own shape, running
  the Makefile's exact selector on `../../scripts`; the
  noqa-convention pin; the straggler-fold pin) → GREEN: the P59
  wrap-pair-data noqa headers on the nine bump scripts + the two
  wrapped regex stragglers (adjacent string-literal concatenation —
  identical string values, verified by execution) + the
  I001/SIM105/B904 residue (contextlib.suppress, `raise ... from
  None`) — `make lint-scripts` is green and pinned forever.
- **Leg B — the z-sandbox count re-pin.** RED 6 rows (the drift
  detector: the runner's expect-lines + the README's
  expected-totals row vs `scripts/status_manifest.json`) → GREEN:
  the re-pin to 3022/1119/86 + the README's manifest-tracking
  doctrine note (the provenance row stays dated history — the last
  LIVE mirror run stays 2026-12-10). No live mirror re-run this
  cycle (no Docker daemon in the sandbox — the static gates + the
  new parity gate are the verifiable surface, recorded honestly).
- **Leg C — the M-08 DB-CHECK rung (schema v1.2.47 CONSTRAINT-ONLY).**
  RED 8 rows → GREEN: `gst.return` gains `chk_box13_nonnegative
  CHECK (status NOT IN ('FILED','AMENDED') OR box13_total_revenue
  >= 0)` via the P104 DO-block idempotence (PostgreSQL has no ADD
  CONSTRAINT IF NOT EXISTS — the duplicate_object handler is the
  idempotence); DRAFT/COMPUTED/REVIEWED rows keep the honest
  negative computed position the filing boundary refuses (the
  compute path untouched). The live application walked the §0.5
  trap LIVE — the full schema file was run against the dev DB (a
  full §1 reset) and the substrate was re-bootstrapped +
  re-compacted + re-verified (login 200, rls_smoke 13/13; the beat
  rows survived in `public`); the honest lesson (apply the RUNG,
  never the whole file, against a live DB) is §8a-tredecies #5. The
  version-pin family re-pinned in-step (84 tokens).
- **Leg D — the F-7 WebAuthn step-up sid gate.** RED 4 backend rows
  + 1 vitest row → GREEN: the `step_up` arm refuses a sid-less
  caller with the typed `step_up_sid_missing` BEFORE the challenge
  consumption (no state burned; the login/passwordless arms
  untouched — they mint their own session); the P175 lineage row
  re-pinned in-step (its invariant — the sid-less finish never
  extends a sid-bound lineage — now holds BY REFUSAL, stronger than
  by clearing; the TTL owns the expiry).

## The verification matrix (all green)

pytest **3022/3022 (+22; two consecutive clean runs — 77.4 s and
76.1 s)** · vitest **1119/1119 (+1, foreground, two runs — 213 s
each)** · **e2e:full 86/86 PASSED (6.0 m, the live runner)** · tsc 0
· eslint 0E (3 pre-existing warnings) · ruff: **the Makefile's THREE
targets green — `make lint` + `make lint-mechanical` + `make
lint-scripts`** (the honest third gate, pinned by its own suite; the
bare ruff caught the new test file's unused imports LIVE — fixed
in-commit, the P177 lesson held) · mypy ratchet **0/0** · rls_smoke
**13/13** (the app-role server on :8001) · mobile-nav **17/17 —
verdict #148: NO TailwindCSS v4 bug (re-verified PRE- and
POST-change)** + translate PROBE PASS · env sweep zero drift ·
corpus + census + Docker gates green (badge 4204 → **4227**; the
manifest + the six surfaces + the AGENTS twin moved in-commit; the
census UNCHANGED at 39/129/34 — the rung is CONSTRAINT-ONLY; the
Docker static gates 56 rows + the P91 doc-drift gate + the repin
`--check` all green; check_docker_health.py exits its designed
daemonless SKIP).

## The deliverables batch

The plan · CHANGELOG 3.99.11 · DEPLOYMENT §13's v1.2.47 rung row +
the §16 P178 row + the §7 expected counts · the API guide's P178
addendum (**a REAL behavior change: the webauthn step-up finish's
sid-less arm 200 → the typed 400 `step_up_sid_missing` — the guide
moves 3.94.0 → 3.95.0**) · the poster P178 alignment (the 4,227
headline + the stat-note catch — the P177 update had missed the
stale 2,931/1,075 stat-note) · the sandbox SKILL §8 counts
(3022/1119) + the §8a-tredecies lessons (six) · the session_365
screenshot set (2017-2025, 9/9 md5-unique, pixel-verified —
`scripts/verify-screenshots-p178.py` +
`scripts/capture-screenshots-session365.js`; the P177 verifier's
latent duplicate-branch NameError fixed in-step) · the `.env.example`
trio re-verified (sweep zero drift) · the corpus bump script
(`scripts/bump_status_corpus_p178.py`) · the repin script
(`scripts/p178_repin_version_family.py`) · the z-sandbox count
re-pin + the docker README's v1.2.47 label · this log + the worklog
entry.

## Forward (registered, not executed)

The tests-tree typing remainder (**4045/275**, unchanged this cycle)
· M-06's seam extension (PDPA erasure/export, GST amend/F7,
tax-code + bank writes — a product ADR each) · M-08's GL-sourcing
leg (Box 13 from revenue GL accounts — the revenue-account flag in
the COA; the OVR/myTax decision family) · the z-sandbox LIVE re-run
(a Docker-capable host) · the reminder flow's own product increments
(per-return preferences; a digest shape if volume warrants) · the
standing product decisions (the OVR catalogue + myTax ADR-P154
reopen conditions — unchanged).
