# Session 361 — P176: the filing-due reminder flow + the beat-row auto-seed + the 409-acknowledge retry completion + the filing-reference statutory pair

**2026-12-11 · base `6e6b90f9` (the owner's session_360 raw-log over the pushed P175 `08a3d16b`) · NO schema rung — v1.2.45 HOLDS · census 39/129/34 UNCHANGED · plan: `docs/REMEDIATION_PLAN_2026-12-11_P176.md`**

## The mandate and the state at start

The owner's full cycle chain (refresh → docs → env → audit → mobile-nav →
vitest/playwright verification → the two audit reports validated → the
remediation plan → TDD execution → screenshots → .env.example → the
docs/Docker batch → worklog → commit + push). `git pull` brought the
owner's doc-only commit: `docs/session_360.md` (the raw P175 log — the
session numbering: this session's polished log is 361).

The environment survived between sessions (PG 17 rootless + Redis
source-build + the backend :8000 + the web dev server :3000 all live;
`/api/v1/health/` green; the live DBs verified at v1.2.45 with the P175
comment-only lister COMMENT applied — the three SECURITY DEFINER listers
present, the lister's comment carrying the P175 scope disclosure). The
mandated core-docs review ran as two parallel condensed-briefing passes
(AGENTS/CLAUDE + README/PAD/SKILL — the twins' P-note headers remain
~30 sprints stale, the corpus-pinned bodies carry the live numbers; the
manifest + worklog are the truth surfaces). The baseline gates re-run
green BEFORE any change: pytest 2969/2969 (×2 consecutive — 137 s and
81 s) · vitest 1092/1092 (138 files, foreground) · tsc 0 · eslint 0E ·
ruff 0 all three gates (bare + mechanical + the repo-root scripts
profile) · mypy ratchet 0/0 · rls_smoke 13/13 (the app-role server on
:8001 — the §SKILL password posture held: `ledgersg_app` /
`CHANGE_ME_IN_PRODUCTION`) · mobile-nav **17/17 — verdict #143: NO
TailwindCSS v4 bug** + translate PROBE PASS · env sweep zero drift.

## The audit re-validation — the FOURTH live-find cycle

Both 2026-12-09 reports re-validated finding-by-finding at the live tree
(a full validation pass; every claim re-verified in the code before
planning): report 1 is 24 CLOSED · 4 PARTIAL (H-03, M-04, M-06, M-08) ·
1 N-A — the P175 record's "25/29" counted H-03 as closed-with-sub-items;
this validation confirms both sub-items were genuinely absent (closed
this sprint, Leg D); report 2 is 15 CLOSED · 2 PARTIAL (H-02
ADR-deferred, I-04) · 1 OPEN registered product decision (I-05) · 2 N-A.
All seven forward-register items re-verified genuinely open (the
typing remainder re-measured by execution: `mypy tests` → 4035 errors /
273 files). **Every P175 leg verified landed** (the full-payload filing
retry, the FALSE scope restoration, the sid-less stamp pin, the toast
skips). The live find this cycle is in the P175 repair's own blast
radius:

- **F-1 (MEDIUM, the live find): the 409-acknowledge retry became a
  fully silent dead end on a mid-flow typed 403** — the THIRD banking
  retry path (`handleAcknowledge`) had a bare catch relying on the
  generic failure toast as its only feedback; the P175 Leg C toast skip
  correctly silenced that toast for the first-attempt path but left the
  acknowledge path with NOTHING: if the step-up window expires while
  the operator reads the filed-period disclosure, the acknowledged
  retry hits the allocate gate BEFORE the 409 check and the confirm
  dialog disappears with ZERO feedback — **P175 made this specific
  path worse**, the exact "silent dead end" class the sprint claimed
  to have eliminated.
- **F-2/F-3 (LOW):** the verified retry's missing typed-409 branch (a
  wasted second click to get the confirm surface back) and the inline
  `isError` Alert co-rendering with the StepUpPrompt (the
  duplicate-feedback class at the inline level).
- **F-5 (INFO):** the audit-log export swallowing non-403 errors.

## The sprint (TDD RED-first)

- **Leg A — the banking 409-acknowledge retry matrix.** RED 8 vitest
  rows (4 per form) → GREEN: `handleAcknowledge`'s catch gains the
  typed-403 branch (the factor disclosure, the prompt re-opens);
  `handleStepUpVerified`'s catch gains the typed-409 branch (the
  confirm surface renders on the retry); the inline Alert gains the
  typed-code gate (never a generic red panel alongside the prompt; a
  generic error keeps the surface — the honest guard).
- **Leg B — the filing-due reminder flow (audit 2's I-04, CLOSED).**
  RED 12 rows → GREEN: the service (`filing_reminder_service.py` —
  discovery via `core.list_organisation_ids(FALSE)`, the milestone
  arithmetic D-14/D-3/first-overdue as the STATELESS dedup, the
  `role__can_file_gst` recipients, the house `EmailMessage` shape) +
  the Celery task + the email template + the seeder row
  (`gst-filing-reminder-sweep`, daily — THE_TASKS now NINE). The live
  dev DB seeded (the nine rows); the live dispatch sanity-checked (the
  quiet zero on a demo book with no milestone returns — correct).
- **Leg C — the beat-row auto-seed (NEW-7, CLOSED).** RED 6 static-gate
  rows + the health self-test row → GREEN: the compose api command runs
  the seeder BEFORE runserver and the beat container BEFORE `celery
  beat` (idempotent, both via the `/repo-scripts` read-only mount —
  the P154 compactor pattern, extended to beat); the
  `check_docker_health.py` beat-row probe (≥ 9 enabled rows — a
  scheduler with nothing to schedule is UNHEALTHY) + the FakeContainer
  extension.
- **Leg D — the filing-reference statutory pair (audit 1's H-03
  residuals, CLOSED).** RED 4 backend rows (the missing/blank 400s —
  today: accepted and FILED with an empty `iras_confirmation`; the
  compliant 200; the service-seam pin) + 5 vitest rows (the
  empty/whitespace refusals, the label, the unconfirmed-chip pair) →
  GREEN: the `GSTReturnFileSerializer` boundary requires the reference
  (the service seam keeps `str | None` — the programmatic contract);
  the web dialog's label drops "(optional)" and gates a blank
  reference client-side; the `FilingDeclarationCard` renders the
  "unconfirmed" chip. The in-step repins: the P81 idempotence row and
  the P103 seed-set row (the beat-row family — the contract moved,
  the pins moved with it, enumerated by name); the P154 segregation
  rows (the compliant payload shape — the client-side gate refused
  the reference-less submit the rows relied on; they now type the
  reference first, keeping their discriminating power).
- **Leg E — the audit-log export's generic error surface (F-5).**
  RED 2 vitest rows → GREEN: the inline failure message (never a
  silent swallow, cleared at the next attempt).

## The verification matrix (all green)

pytest **2991/2991 (+22; two consecutive clean runs — 149 s and 84 s)**
· vitest **1107/1107 (+15, foreground, 260 s)** · **e2e:full 86/86
PASSED (6.1 m, the live runner)** · tsc 0 · eslint 0E (3 pre-existing
warnings) · ruff 0 all three gates · mypy ratchet **0/0** (the new
service file's 4 annotation errors caught by the ratchet LIVE — typed
with the TYPE_CHECKING import shape, the dead `_today()` seam removed)
· rls_smoke **13/13** (the app-role server on :8001) · mobile-nav
**17/17 — verdict #143/#144: NO TailwindCSS v4 bug (re-verified PRE-
and POST-change)** + translate PROBE PASS · env sweep zero drift ·
corpus + census + Docker gates green (badge 4147 → **4184**; the
manifest + the six surfaces + the AGENTS twin moved in-commit; the
census UNCHANGED at 39/129/34 — NO schema rung: the reminder flow is a
task + a template + a seeder row + compose command lines, never DDL).

The live catches this session (the honest record): the first e2e run's
8 failures were ALL the email-dependent journeys — the inherited
reloading backend's console-email output was not reaching
`/tmp/backend.log` (the log's mtime predated the session; the email
specs parse the tokens from the log — the canonical channel). The fix:
restart the backend THE daemonized way (`scripts/daemonize.py backend
/tmp/backend.log … runserver 127.0.0.1:8000 --noreload` — the §SKILL's
own documented shape, single process owning its stdout) → the full
suite passed 86/86. The mypy ratchet caught the new service's
annotation debt LIVE (4 errors, fixed in-commit). The ruff mechanical
gate caught the Yoda condition and the import sort in the new test
files. The p81/p103 count-pins needed the in-step repin (the beat-row
contract moved to nine).

## The deliverables batch

The plan · CHANGELOG 3.99.9 · DEPLOYMENT §6b's nine-row sample + the
beat auto-seed note + the §16 P176 row + the §7 expected counts · the
API guide **3.93.0 → 3.94.0** (a REAL contract change: the file
endpoint's `filing_reference` REQUIRED — the P176 addendum + the
contract-table row + the step-up examples updated to carry the
reference) · the poster P176 alignment (the 4,184 headline, the P176
figure block) · the sandbox SKILL §8 counts (2991/1107) + the
§8a-undecies lessons (five) · the session_361 screenshot set
(1999-2007, 9/9 md5-unique, pixel-verified —
`scripts/verify-screenshots-p176.py` + two VLM visual checks: the
reports page and the open mobile drawer render correctly) · the
`.env.example` trio re-verified (sweep zero drift) · the Docker batch
(the compose change + the health probe + the six new static-gate rows;
all 55 pre-existing docker gate rows still green) · the z-mirror
re-verified in step (the api command seeds the beat rows — the
mirrored sandbox posture; the Dockerfile CMD mirrors with a
missing-mount skip) · the corpus bump script
(`scripts/bump_status_corpus_p176.py`) · this log + the worklog entry.

## Forward (registered, not executed)

F-4 — the `list_organisation_ids` `p_active_only DEFAULT TRUE` footgun
(flip the default or require the argument — a schema rung; the
P174→P175 cycle is itself the proof; rides the M-08 rung candidate) ·
the tests-tree typing remainder (~4035) · M-06's seam extension (a
product ADR each) · M-08's GL sourcing + DB CHECK (a schema rung) ·
the seam-flavour enrolment-prompt rendering (the five-surface web
batch) · F-7 (the sid-less WebAuthn finish's asymmetry — a polish
row) · the reminder flow's own product increments (per-return
preferences; a digest shape) · the standing product decisions (the OVR
catalogue + myTax ADR-P154 reopen conditions).
