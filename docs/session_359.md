# Session 359 — P175: the filing step-up seam's web-half completion + the beat-sweep inactive-org scope restoration + the sid-less stamp lineage pin

**2026-12-10 · base `86e30e77` (the owner's session_358 raw-log over the pushed P174 `919e36da`) · NO schema rung — v1.2.45 HOLDS · census 39/129/34 UNCHANGED · plan: `docs/REMEDIATION_PLAN_2026-12-10_P175.md`**

## The mandate and the state at start

The owner's full cycle chain (refresh → docs → env → audit → mobile-nav →
vitest/playwright verification → the two audit reports validated → the
remediation plan → TDD execution → screenshots → .env.example → the
docs/Docker batch → worklog → commit + push). `git pull` brought the
owner's doc-only commit: `docs/session_358.md` (the raw P174 log — the
session numbering: this session's polished log is 359).

The environment survived between sessions (PG 17 rootless + Redis
source-build + the backend :8000 + the web dev server :3000 all live;
`/api/v1/health/` green). The mandated core-docs review ran as two
parallel condensed-briefing passes (AGENTS/CLAUDE + README/PAD/SKILL —
the twins' P-note headers remain ~30 sprints stale, the corpus-pinned
bodies carry the live numbers; the manifest + worklog are the truth
surfaces). The baseline gates re-run green BEFORE any change:
pytest 2963/2963 · vitest 1081/1081 (138 files, foreground — the
nohup'd background vitest died silently AGAIN, the §8a lesson held) ·
tsc 0 · eslint 0E · ruff 0 all three gates (bare + mechanical + the
repo-root scripts profile) · mypy ratchet 0/0 · rls_smoke 13/13 ·
mobile-nav **17/17 — verdict #141: NO TailwindCSS v4 bug** + translate
PROBE PASS · env sweep zero drift.

## The audit re-validation — the THIRD live-find cycle

Both 2026-12-09 reports re-validated finding-by-finding at the live
tree (two parallel validation passes, then every claim re-verified by
this session in the code before planning): report 1 is 25/29 closed
with citable code (4/4 High; the three partials exactly as declared:
M-04 the accepted-design oracle, M-06 the scope half, M-08 the
residuals); report 2 is 15/20 closed (H-02 ADR-deferred by design;
I-04's reminder flow forward). **The five gated step-up scopes are
structurally complete** — every service carries the `actor_sid` slot,
every production caller threads `mfa_service.actor_sid(request)`: the
sid-lineage family the last two cycles repaired is CLOSED. The live
finds this cycle are in the pattern's own tail:

- **NEW-A (MEDIUM): the filing step-up wiring** — the OLDEST surface
  (P137, the one that inspired the pattern) never received the P173
  treatment: the verified retry dropped `filing_reference` (statutory
  evidence loss on the MFA path), the confirmation dialog never
  yielded on the 403 (the overlay sat over the prompt's inputs), and
  the retry had no re-arm (the silent dead end). Zero vitest coverage.
- **NEW-B (LOW): the P174 lister's active-only default** had silently
  narrowed three statutory sweeps to ACTIVE orgs (mark-overdue, the
  cleanup all-orgs path, the ack-SLA) — pre-P174 they iterated ALL
  orgs; the narrowing was accidental, undocumented, untested.
- **NEW-C/D/E (LOW):** the line-wrapped "DELIVERED-log cleanup"
  docstring evading its own substring gate; the pay/role-grant retries
  without the re-arm (the role-grant's bare try/finally = an unhandled
  rejection); five hooks without the typed-403 toast skip (the
  duplicate-noise class).
- **The informationals:** the sid-less step-up stamp retaining the old
  lineage's sid with a fresh TTL; the default-details literals; the
  scope-list docstrings omitting gst_payment; the §13 role rule; the
  schema banner's "16" label.

## The sprint (TDD RED-first)

- **Leg A — the filing wiring's P173 treatment.** RED 4 vitest rows
  (the row that fails with `pointer-events: none` on the prompt's
  Cancel is the overlay-blocking defect caught live) → GREEN: the
  pending state captures the FULL payload (`filingStepUpPending` with
  `filing_reference`), the 403 branch yields the dialog, the retry
  re-fires the captured payload with the re-armed typed-403 branch.
- **Leg B — the pay/role-grant re-arms.** +2 vitest rows.
- **Leg C — the five hook skips.** The use-reports/use-members test
  factories converted to the importOriginal shape (the REAL ApiError
  rides through the mock — the P174 banking mock's doctrine) + 5 rows.
- **Leg D — the beat-sweep scope restoration.** The three call sites
  pass `list_organisation_ids(FALSE)` (the pre-P174 all-orgs semantics
  restored deliberately — a deactivation is an operational state, not a
  data freeze); the lister COMMENT gains the scope disclosure (applied
  live to both DBs — comment-only, NO schema rung); the seeder
  docstring corrected + the gate whitespace-normalised. RED 5 rows —
  the dispatch-spy shape is the honest pin under the superuser
  connection (the body queries are RLS-scoped, bypassed under
  superuser; only the ITERATION discriminates — the live lesson
  learned when the first functional rows failed for the WRONG reasons:
  `transmitted_at` is `auto_now_add` (the .update() seam, the P174
  row's own shape) and the body's unscoped filter marked the invoice
  through another org's iteration).
- **Leg E — the sid-less stamp pin + the residuals.** The step-up arm
  ALWAYS writes `mfa_step_up_sid` (None clears the lineage; the login
  arm returns before the write) + 1 RED row (a sid-less finish refuses
  the old sid's gate — the row's first shape tripped the shared
  `api_client` fixture trap: `auth_client` sets its token on the SAME
  instance, a fresh `APIClient` is the honest sid-less client; and the
  `_enroll_passkey`-returned authenticator must produce the assertions
  — a second `_authenticator()` call mints a different credential).

## The verification matrix (all green, one honest infrastructure note)

pytest **2969/2969 (+6)** · vitest **1092/1092 (+11)** · tsc 0 ·
eslint 0E (3 pre-existing warnings) · ruff 0 all three gates · mypy
ratchet **0/0** · rls_smoke **13/13** (the app-role server on :8001) ·
mobile-nav **17/17 — verdict #142: NO TailwindCSS v4 bug (re-verified
POST-change)** + translate PROBE PASS · env sweep zero drift · corpus
+ census + Docker gates green (badge 4130 → **4147**; the manifest +
the six surfaces + the AGENTS twin moved in-commit; the census
UNCHANGED at 39/129/34). **e2e:full: 84 passed + 1 documented
fail-soft skip + 1 SIGKILL** — the shared HOST's global OOM killer
(the kernel log's `global_oom` entry; the killed worker held 12 GB
virtual / 1.7 GB RSS; the container's own memory showed 2.5 GB
available — the HOST is the constraint): five runs, the SIGKILL
landed on a different password-reset test each time (and never
outside that spec), ZERO assertion failures anywhere; the code-level
baseline (the P174 record's clean 85) stands and every changed
surface is fully covered by the unit rows. Reported honestly — never
green-by-luck.

The live catches this session (the honest record): the functional
scope rows' first shape failed for the wrong reasons (auto_now_add +
the RLS-bypassed body) — rewritten as the dispatch-spy pins; the
sid-less row's first shape tripped the shared-fixture token and the
fresh-authenticator credential; the schema COMMENT edit carried a
stray `)` after the closing quote (caught by the psycopg parse, the
file fixed and both DBs re-synced); the `nohup npm run dev` web
server died between tool calls (the daemonize tool is the answer —
the §8a-decies lesson); the background vitest death struck again.

## The deliverables batch

The plan · CHANGELOG 3.99.8 · DEPLOYMENT §13 role rule + the §16 P175
row + the §7 expected counts · the API guide's P175 addendum (no
surface change; the guide stays 3.93.0) · the poster P175 alignment
(the 4,147 headline) · the sandbox SKILL §8 counts (2969/1092) + the
§8a-decies lessons (five) · the session_359 screenshot set
(1990-1998, 9/9 md5-unique, pixel-verified —
`scripts/verify-screenshots-p175.py`) · the `.env.example` trio
re-verified (sweep zero drift) · the Docker static gates re-validated
(63 rows; the scope restoration rides the callers, no compose change
warranted) · the corpus bump script (`scripts/bump_status_corpus_p175.py`)
· this log + the worklog entry.

## Forward (registered, not executed)

The tests-tree typing remainder (~4031) · M-06's seam extension (a
product ADR each) · M-08's GL sourcing + DB CHECK (a schema rung) ·
H-03's `filing_reference` + "unconfirmed" FILED display · audit 2's
I-04 reminder flow (a NEW task + UI surface) · the seam-flavour
enrolment-prompt rendering · the beat-row auto-seeding in the compose
initdb chain (an api-entrypoint hook, not a PG initdb script) · the
standing product decisions.
