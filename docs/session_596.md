# Session 596 — P295: the tree's own writability — the read-only volume's fixture truth + the register's standing rows

**2026-12-23 · commit range `af5ad4ea` → this wave's commit · the plan: `docs/REMEDIATION_PLAN_2026-12-23_P295.md`**

## The recovery point

The workspace survived the session boundary intact: PG 17 rootless +
Redis + both dev servers still running, both DBs at v1.2.100 with the
158-policy census, the tree clean at `955f4023` (P294). One remote
commit landed (`af5ad4ea` — `docs/session_595.md`, the P294 recovery
narrative); the pull was a fast-forward. The baselines re-measured
green before any edit: pytest **5036/5036** (9:33), vitest
**1390/1390** (169 files), the mobile-nav standing probe **11/11** at
375×812 (the 60th consecutive no-Tailwind-v4-bug proof — the v4
`transition-[transform,translate,visibility]` contract live, the
drawer's open/close/backdrop/Escape/link-navigation behaviors all
verified through the real UI).

## The inputs (all three channels re-validated at HEAD before planning)

1. **The P294 changeset self-audit** (the standing mandate — a
   fresh-eyes subagent pass over every family + a personal source
   verification of every finding): **1 High, 1 Medium, 3 Low, 9
   Info**. The H-1 was the wave's own mirror-breaking artifact: the
   P294 whitenoise-closure session fixture's unconditional
   `mkdir(parents=True, exist_ok=True)` against the z-mirror's
   read-only `/repo` mount (`docker-compose-z-dev-sandbox.yml:167`)
   would have raised PermissionError during setup and errored EVERY
   test — the exact environment the wave was built to unblock (the
   family already works around the same mount for ruff via
   `RUFF_CACHE_DIR`). The M-1: the warnings ratchet's P294 zero-count
   repair opened a false-negative (a partial-collection summary —
   `10 passed, 1 error`, rc=2 — read as measured and answered
   `RATCHET OK (0/0)` while part of the family never ran).
2. **The P294 plan's register, re-validated at HEAD**: 3 rows
   admissible (the recovery-row unique-completes rung — no unique
   constraint exists anywhere on `audit.event_log`; the apply
   family's 17 ungated siblings — the marker scan shows
   `_pre_flight_gate` only in p288+p294; the cross-user logout RLS
   shape — the view presents the token with no ownership check, the
   fence write takes the payload's user_id while the GUC rides the
   caller, the RLS 500). 5 rows held (FIN-01, OPS-01, bounded-batch,
   BCRS, SB-I — ruling-bound or measurement-gated).
3. **No new audit-report batch** (the six 2026-12-21 reports stay
   the baseline, 66 indexed); their 4 STILL_OPEN partials verified
   CLOSED at HEAD (the live `banking.payment` org FK reads RESTRICT;
   the runner header carries 158; the provenance reads
   `mirror-initdb`; DEPLOYMENT's v1.2.90 entry names
   `apply_p274_rung.py`).

## The waves (every code change RED-first)

- **Wave A — the tree's own writability (H-1 + I-9)**: w3 RED (the
  testing profile's STATIC_ROOT resolves INSIDE the tree) → the
  `config/settings/testing.py` rebind to the host tempdir → GREEN;
  w1/w2 stay green everywhere (the fixture now ensures the temp
  path); the root `.gitignore` gains `apps/backend/staticfiles/`.
- **Wave B — the ratchet's own error arm (M-1 + L-3)**: the summary
  classifier extracted (`summary_warning_count`) with the
  summary-scoped errors arm — b1a–b1g (7 pins: the partial-collection
  refusal, the plural twin, the clean-zero/counted/p209-filename/
  empty-set/no-tests controls); the two stale correction-surface
  numbers fixed (the z-sandbox summary's badge 6510→6512, +15→+17;
  the manifest note's 4292→5019 → 4292→5036).
- **Wave C — the applier's own conventions (L-1 + L-2 + L-1b)**:
  d2c RED (the missing-psql shape answered FileNotFoundError) → the
  p286/p288 `_psql` shape → GREEN; the a2 cleanup fixture's
  setup-side arm (the crash-residue survival proven live: the volume
  pre-poisoned, the test green, the residue swept); the C1 live
  re-check then CRASHED the stamper (rc=1 mid-stamp) — the L-1b
  convention clash (the stamper's directory-convention PG_BIN vs the
  appliers' binary-path runbook), closed dual-tolerant at the
  stamper (d2d: the refused-earlier stamp under the binary-path
  convention, exit 3, no write) and later at the p244-family's
  `_resolve` + the p253-family's `_psql`.
- **Wave D — the v1.2.101 recovery-completion rung**: the rung test
  file RED (6 of 7) → the schema edits (the inline §3 partial unique
  index, the §13 DO-block with the count-duplicates-first
  dirty-volume doctrine, the §14 changelog NEWEST-FIRST, the seed
  row, both banners) + `scripts/apply_p295_rung.py` (born on the
  shared pre-flight module; the extraction guard pins its DDL to the
  schema's own block) → applied to both DBs (rc=0, stamped) → 7/7
  GREEN. The emit-side catch (the resumable arm's `ok` + the
  compensating arm's inner savepoint); the b5g blind-guard
  interleave pin (the TRUE window: the guard monkeypatched blind,
  the emit fires, the DB refuses, one row lands). The 41
  version-family pins re-pinned (the repin script + the 4
  changelog-head sites); the p286-tail future-row probe → 1.2.102.
  The test volume's 21-orphan residue (the baseline runs' payment
  rows orphaned by the replica-mode cleanup fixtures) cleaned + the
  payment FK VALIDATED — the rung's own doctrine.
- **Wave E — the logout identity gate**: e1–e1e RED (4 of 5 — the
  missing kwarg) → the `logout_user(refresh_token, *, caller_id)`
  gate (both sides through `_canonical_uuid`; the typed
  `refresh_not_owned` before the blacklist and the fence write; no
  side effects on a foreign presentation) + the view's 401 mapping →
  5/5 GREEN; the logout family regression 56/56.
- **Wave F — the apply family's alignment**: the RED source pins
  (24 failed) → `scripts/_rung_pre_flight.py` (the p294 gate
  verbatim + the `gated_databases` loop idiom) + the 17-sibling
  adoption driver (each gains `RUNG_VERSION` + the gate-wrapped loop
  + the stamp reads the constant) → the probe-failure split
  (p278/p280/p281/p282 + the p264/p265 finals) + p253's new
  postcondition probe → 30/30 GREEN. Live verification: all 17
  siblings answer the typed exit 3 against the v1.2.101 volumes (the
  DDL never runs); the apply-family suites re-aimed honestly (the
  p263 f5a/f5b, the p286-tail c2b, the p287 b1/b1b — the scratch
  ledgers wind back to the rung's era; the f6 pin re-aims at the
  constant) → 33/33.

## The in-flight finds (all TDD-first, see the plan's §4)

- **L-1b** — the SHARED stamper's PG_BIN convention clash (found by
  C1's own live re-check; closed dual-tolerant at three seams).
- **The 21-orphan residue** on the test volume (cleaned + the FK
  validated).
- **The four test re-aims** — the stronger contract's honest cost
  (the scratch volumes seeded at the head now gate every old rung to
  the no-op; the true held-volume shape winds the ledger back).

## The final-phase verification (the honest record)

The session boundary cut the previous session's final verification
mid-flight — the first 5089 claim had been recorded as an inference,
not an observation. The post-recycle definitive re-run (every gate
re-observed first-hand) answered **5081 passed / 8 failed**: the
Wave-G corpus re-pin had been written after the last full suite run,
so its green was never observed. The 8: (a) **three p216-family
version literals** still asserting v1.2.100 (the tests carried the
P295 in-step comments but the literals were never flipped — and the
P295 comment copy itself described the v1.2.100 payment-FK change,
not v1.2.101's recovery index; both corrected at the assertions);
(b) **five correction-surface pins** — the AGENTS version cell
(still 3.116.0) + its stale Total row, the PAD backend/version
cells, the z-sandbox summary pointer rows, the dev-sandbox
setup-skill header. The triage also caught a truth drift no pin
guards: the vitest file count reads **169** (measured in both
runs) while six living docs claimed 170 (README, AGENTS, PAD,
DEPLOYMENT §7, docker/README, the hostinger skill — the P294-era
records stay history). All repaired in-step; the corpus families
re-verified green; the definitive gates below re-OBSERVED. The
lesson folds into the plan's own §3 decision 5: a corpus re-pin is
green only when the definitive run observes it — the same race the
P294 lesson names.

## The definitive gates

pytest **5089/5089** (5036 + 53, ZERO skip — the observed
post-repair definitive run; the interim history lives in the
final-phase record above) ·
vitest **1390/1390** · e2e **86/86** · tsc 0 · eslint 0 (whole tree)
· ruff ×3 0 (backend `.` + the scripts select-set + the scripts
default profile) · mypy 0/0 + **3428/3428** (tests) ·
warnings-ratchet **0/0** (the errors arm live) · census **48/158**
both DBs at **v1.2.101** · the corpus drift gates green (48/48 —
the manifest, README's badge/rows/expected-lines, AGENTS, CLAUDE,
PAD, the poster, both docker lines, DEPLOYMENT's §7/§13, the
z-sandbox skill/summary, TESTING.md, the hostinger skill, the
backend README) · the `.env.example` sweep zero drift · the
screenshots PIL-verified 5/5 (p295-login/dashboard/reports/
mobile-dashboard/mobile-nav-open + the drawer contract probe inside
the capture: `visibility=visible`, `transition-property=transform,
translate, visibility`, 8 links — the 60th consecutive proof) ·
badge **6565**.

## The corpus re-pin (Wave G)

`scripts/status_manifest.json` (P295, 5089/1390/86, badge 6565) ·
README (the badge, the Backend row, the Test Suites intro, the
expected-output line, the standing gate, the docker posture line,
the database row v1.2.101) · AGENTS (the status line, the test
coverage + backend rows, the expected-output blocks, the docker
orchestrator P295 probe) · CLAUDE (the status surfaces, the Backend
row, the database row v1.2.101, the P295 milestone + the P294
demoted to prior, the docker line) · PAD (the status line, the test
coverage rows) · ledgersg_SKILL (the P295 project_state headline) ·
the poster (the schema/sprint/badge/figures/stat-note/meta surfaces
+ the P295 plan links) · both docker lines (the runner header +
expect-lines; the z-sandbox skill's P295 upstream brief; the refresh
summary's P295 line) · DEPLOYMENT (the §7 expected output + the
§13 v1.2.101 ladder entry) · TESTING.md · the hostinger skill ·
API_CLI_Usage_Guide (the logout seam's identity half: the typed
`refresh_not_owned` 401) · `.env.example` (the P295 re-sweep note) ·
worklog + this session log + CHANGELOG 3.117.0.

## The register after this wave

Closed: the recovery-row unique-completes rung (R1, v1.2.101), the
apply family's 17 ungated siblings (R2), the cross-user logout
identity gate (R3), the P294 self-audit's H-1/M-1/L-1/L-2/L-3/I-9,
the L-1b in-flight find. Held (the standing rows): FIN-01 netting
(the settlement owner's ruling), OPS-01 pagination + the
bounded-batch row (measurement-gated), BCRS disclosure (the tax
owner's ruling), SB-I invariants (info), S-L2 advisory-lock (the
owner's design wave), the step-up sid alignment (owner-callable
doctrinal), the org-FK family beyond banking.payment (the owner's
retention ruling), the tax-owner ruling family, the GitHub
branch-protection rows, z-mirror rebuild (the owner's), Django 6.1
(skipped — django-celery-beat 2.9.0 pins `<6.1`), the dev-mirror
posture family (ignored by design).

**The suggested next step**: the owner's z-mirror rebuild is now
doubly unblocked — the P294 isolation fixes AND the P295
writability fix (H-1) both target it; the mirror's first run at
this tree applies `scripts/apply_p295_rung.py` (v1.2.100 → v1.2.101,
both databases) if the volumes still sit below.
