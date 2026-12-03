# Session 194 — the P87 sprint log

**The brief:** the standard six-phase prompt (the corpus now includes
session_193 — the P86 transcript the user committed at `16dad9ae`).

**The environment:** the FULLY-WIPED host (the fifth observed recycle
shape — nothing survived: the repo, PG, Redis, the venv, node_modules,
chromium all gone). The rebuild followed the sandbox runbook's own
sequence verbatim (git clone → rootless PG 17 via `docs/setup_pg_z.sh`
→ the role + BOTH databases → the SQL-First schema [30 tables · 99
policies, zero errors] → Redis 7.2.5 built from source [PONG] → the
backend venv → npm install + the matching chromium-1208 → the .env
files → both dev servers → the canonical substrate) — so the runbook
itself is re-validated end-to-end on a fresh host. **The session's own
environment lesson**: a bare `nohup ... & disown` is reaped between
tool calls on this host class (the dev servers died; curl 000); the
repo's own double-fork daemonizer `scripts/daemonize.py` survives —
the runbook's §7 + troubleshooting table now teach it.

**The audit (the P86 deferred register + the fresh-session sweep):** the
baseline matrix reproduced BEFORE any change — pytest **1333/1333** ·
vitest **799/799** · tsc/eslint 0 · **e2e:full 56/56** · mypy 630/823
· mobile-nav 17/17 + translate PASS first-run · the p83 probe 9/9 ·
the env sweep zero-drift — no live defect. The register's first item
(the invite/revoke endpoints) re-verified live: the mutation-site
census still held — the P85 invalidation trio sat with ZERO real
consumers, the B-9 window could not be closed by construction. **Two
new finds (both Verified live):** the `UserOrganisation.is_active`
doubled `@property` (any read raised `TypeError` — executed RED; zero
consumers, dead code on exactly the sprint's target surface) and the
P86 BCRS toggle's unwired `aria-describedby` (the P86 plan's own spec;
the hint id referenced by nothing). The mechanical sweep (a parallel
agent) confirmed the property find and registered the N+1 perf notes
(the payment-void recompute, the dashboard cash-position, the
invoicing status counts) for the P88+ register.

**The execution (TDD RED-first):** (1) the 3-test `is_active` property
batch RED (`TypeError` on every shape) → the duplicate decorator
removed → GREEN; (2) the 17-test service-contract batch RED (no
module) → `apps/core/services/membership_service.py` (invite / accept /
revoke / role-change, the last-Owner guard, the typed errors, EVERY
mutation carrying the P85 invalidate seam) → GREEN (one test-side
fixture fix on the way — a missing `invitee` fixture parameter); (3)
the 14-test endpoint batch against the live API (the org-scoped
members surface + the auth-surface invitations pair, the NEW
`CanManageUsers` permission class, the `MembershipSerializer`) → GREEN
— including **the live B-9 round-trip: invite → the invitee accepts on
the auth surface → the org-scoped gate ADMITS them → revoke → the next
lookup is the DB's truth**; (4) the BCRS hint-association spec RED
(`toHaveAccessibleDescription` fails — no wiring) → the
`aria-describedby` attribute → GREEN (800/800). The quality sweep on
the new files: 14 ruff findings closed (the TC003/TC002 type-import
moves, the C420 dict-fromkeys, the E501 wraps, the F841/F401 test
cleanups) and the mypy ratchet — the new files initially grew the
count 630 → 653 → typed clean (the service signatures, the view
annotations, the QuerySet/serializer generics) → **630 exactly: the
ratchet HELD with zero net growth**.

**The gate (post-change, every number executed):** pytest **1367 ×2**
· vitest **800/800** (97 files) · tsc 0 · eslint 0 · mypy 630/823 ·
**e2e:full 56/56** (unchanged — no browser surface this sprint; the
members UI is the registered P88 item) · mobile-nav 17/17 + translate
— the TWENTY-FOURTH consecutive sprint, NO TailwindCSS v4 bug
(re-proven POST-change) · the corpus-truth gate 4/4 (the manifest +
the six surfaces moved together: **1367 · 800 · 56 = 15+41 · badge
2223**) · the p83 probe 9/9 · the runbook truth gate 5/5 (the counts
moved WITH the runbook) · the env sweep zero drift · npm audit 0 ·
pip-audit 0 · 8 screenshots (656-663) DOM-truth asserted +
pixel-verified via the canonical pair.

**The docs batch:** the four governing headers (CLAUDE 2.85.0 / SKILL
2.69.0 / PAD 3.74.0 / AGENTS P87 status block), the README (the P87
milestone entry + the corpus surfaces + the badge), the API guide
**3.21.0** + the P87 addendum (the six endpoints documented with the
CLI journey), DEPLOYMENT's §16 P87 revision (the fresh-host
re-validation note), both posters (the counts + the qw4 membership
card), the sandbox-setup runbook skill (the daemonize doctrine + the
troubleshooting row + the P87 counts), `.env.example` re-verified
(zero drift — no new env vars), worklog + this session log + the P87
report.
