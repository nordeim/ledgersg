# Session 357 — P174: the banking sid-seam twin + the beat-sweep RLS-discovery repair

**2026-12-10 · base `d2b09625` (the owner's session_356 + z-sandbox-skill upload over the pushed P173 `c171b3da`) · schema rung v1.2.45 FUNCTION-ONLY · census 39/129/34 UNCHANGED · plan: `docs/REMEDIATION_PLAN_2026-12-10_P174.md`**

## The mandate and the state at start

The owner's full cycle chain (refresh → docs → env → audit → mobile-nav →
vitest/playwright → the two audit reports validated → the remediation
plan → TDD execution → screenshots → .env.example → the docs/Docker
batch → worklog → commit + push). `git pull` brought the owner's two
doc-only commits: `docs/session_356.md` (the raw P173 log — the session
numbering: this session's polished log is 357) and
`docker/z-sandbox-tests-execution_SKILL.md` + the
`z-dev-sandbox_containers_start_log.md` update (the owner's independent
live validation of the Docker mirror — read in full; the mirror's
one-command runner is now a first-class repo skill).

The environment survived between sessions (PG 17 rootless + Redis
source-build + the backend runserver + the Next dev server all live;
`/api/v1/health/` green). The mandated core-docs review ran as two
parallel condensed-briefing passes (AGENTS/CLAUDE + README/PAD/SKILL —
the twins' P-note headers are ~29 sprints stale, the corpus-pinned
bodies carry the live numbers; the manifest + worklog are the truth
surfaces). The baseline gates re-run green BEFORE any change:
pytest 2946/2946 · vitest 1078/1078 (138 files, foreground — the §8a
background-death lesson held) · tsc 0 · eslint 0E · ruff 0 all three
gates (bare + mechanical + the repo-root scripts profile) · mypy
ratchet 0/0 · env sweep zero drift · mobile-nav **17/17 — verdict
#140: NO TailwindCSS v4 bug** + translate PROBE PASS.

## The audit re-validation — TWO live finds, never named by any audit

Both 2026-12-09 reports re-validated finding-by-finding at the live
tree (two parallel validation passes, then every claim re-verified by
this session in the code before planning): report 1's §0 closure claims
are ACCURATE (4/4 High, 10/12 Medium — M-06/M-08 partial exactly as
declared, 10/10 Low, the five gated step-up scopes + the sid lineage +
the TTLs + the WebAuthn/TOTP ceremonies verified sound); report 2's
are accurate with M-07 PARTIAL live (the beat leg — the find below).

**NEW-A (HIGH): the banking create-with-allocations sid seam** — the
P173 defect class, on the banking twin:
`create_received_with_allocations`/`create_made_with_allocations`
(`payment_service.py:1019-1049`) call the sid-gated
`PaymentService.allocate` with NO `actor_sid` (and no parameter slot)
while the dedicated `PaymentAllocateView` threads
`actor_sid=mfa_service.actor_sid(request)`. The P149 gate requires
`sid is not None and stamp_sid == sid` — every MFA-ENABLED actor
creating a payment WITH allocations was refused 403 by construction.
The web's ONLY allocation UX (the AllocationSection riding both
create forms) sits on that path; the verified retry's bare
`catch { setIsSubmitting(false); }` closed the prompt with no seam
feedback.

**NEW-B (HIGH): the beat-sweep RLS blindness** — six of the eight
seeded beat tasks' DISCOVERY queries run outside any
`tenant_context`, and every tenant-table SELECT policy is
`USING (org_id = core.current_org_id())` with the GUC NULL on a
celery worker (the P17 doctrine's own text). Under the contained
stack's `DB_USER=ledgersg_app` (the RLS-proving environment): the
statutory s26D breach-clock alert, the IRAS-ack SLA alert, the
OVERDUE marking, the Peppol status-poll backstop, the M-07 turnover
snapshots and the transmission-cleanup row (a guaranteed daily no-op
— the unscoped call refuses loudly by its own doctrine, and the seed
description inverted the retention doctrine: "DELIVERED-log cleanup")
all silently never ran. The pytest suite's own superuser connection
was the blind spot. Plus one Medium (the cleanup row) and four Lows
(the ADR-P172 citation (b), the §6b 3-of-8 beat sample, the master
plan's email-reminders promise, the MfaEnrolmentRequired docstring
overpromise + the unprompted allocate hook).

## The sprint (TDD RED-first)

- **Leg A — the banking sid-seam twin.** RED 7 rows → GREEN: both
  create services gain `actor_sid: str | None = None` and thread it
  into the internal allocate call; both views source
  `mfa_service.actor_sid(request)`; the forms' verified retry re-arms
  the typed-403 branch (a SECOND refusal re-opens the StepUpPrompt —
  never the silent dead end) + 2 vitest rows. The P173 dialog-yield
  lesson applied from the start (no overlay-over-prompt live catch
  this time).
- **Leg B — the beat-sweep RLS-discovery repair (schema rung
  v1.2.45, FUNCTION-ONLY).** The §19 purge precedent: three SECURITY
  DEFINER discovery listers (`core.list_organisation_ids(BOOLEAN,
  BOOLEAN)` · `gst.list_inflight_transmission_pairs()` ·
  `core.list_overdue_breach_org_ids()` — search_path pinned, EXECUTE
  granted to `ledgersg_app`); the five dead tasks re-wired (the
  bodies keep their per-org tenant_context batches); the wrong worker
  comment retired; the cleanup task's unscoped call becomes the
  all-orgs sweep (the p18 test re-pinned to the new contract). RED 10
  rows — the honest proof is the P160 two-connection shape: a fresh
  `ledgersg_app` psycopg connection with raw-SQL OWNER-connection
  seeding asserts the direct queries return ZERO rows (the exact
  production failure) while the listers return the seeded rows (the
  seam). The version-pin family re-pinned in-step (76 tokens; the
  rung-locator-skip rule added after the --check caught the p160
  suite's own census locator being wrongly moved). The rung applied
  live to both DBs (dev + test) via the §13 ladder.
- **Leg C — the pointer residuals.** The ADR-P172 citation corrected;
  §6b refreshed to the 8-row sample; the master plan's reminders line
  registered forward; the MfaEnrolmentRequired docstring amended to
  the honest contract; the useAllocatePayment hook's typed-403 skip
  + 1 vitest row.

## The verification matrix (all green)

pytest **2963/2963 (+17)** · vitest **1081/1081 (+3)** · e2e:full
**86 (85 + 1 documented fail-soft skip)** · tsc 0 · eslint 0E (3
pre-existing warnings) · ruff 0 all three gates · mypy ratchet
**0/0** (the core-tasks UUID-row typing caught by the ratchet LIVE)
· rls_smoke **13/13** (the app-role server on :8001) · mobile-nav
**17/17 — verdict #140: NO TailwindCSS v4 bug (re-verified
POST-change)** + translate PROBE PASS · env sweep zero drift ·
corpus + census + Docker gates green (badge 4110 → **4130**; the
manifest + the six surfaces + the AGENTS twin moved in-commit; the
census UNCHANGED at 39/129/34).

The live catches this session (the honest record): the SETOF
no-column-name trap (`SELECT id FROM list_organisation_ids()` is
UndefinedColumn — `SELECT *` for every SETOF lister; two debugging
rounds before the pattern was pinned); the mypy ratchet's catch on
the str-typed org_id lookup (the UUID rows kept); the repin script's
locator move caught by its own --check; the B007/F401/I001 lint
catches on the new test file; the DEPLOYMENT §13 drift gate + the
lint-honesty gate catching the rung's doc obligations; the p18
contract re-pin.

## The deliverables batch

The plan · CHANGELOG 3.99.7 · DEPLOYMENT §13 ladder step + §16 P174
row + §6b refresh + §7 counts · the API guide's P174 addendum note
(a behavior REPAIR with no surface change — the create-with-
allocations 403 contract became ACTUALLY deliverable for MFA
callers; the guide stays 3.93.0) · the poster P174 alignment (the
banking shot swapped into the set) · the sandbox SKILL §8 counts +
the §8a-quinquies lessons · the session_357 screenshot set
(1890–1898, 9/9 md5-unique, pixel-verified —
`scripts/verify-screenshots-p174.py`) · the `.env.example` trio
re-verified (sweep zero drift) · the Docker static gates re-validated
in the full suite (both stacks load the schema file — the rung rides
at build; the owner's live mirror validation stands, a rebuild would
pick up v1.2.45) · this log + the worklog entry.

## Forward (registered, not executed)

The tests-tree typing remainder (~4031) · M-06's seam extension ·
M-08's GL sourcing + DB CHECK · H-03's deferred sub-items · I-04's
reminder flow (a NEW task + UI surface) · the seam-flavour
enrolment-prompt rendering · the standing product decisions.
