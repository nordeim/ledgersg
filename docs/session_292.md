# Session 292 Log — the P141 sprint (the breach-alert forced-reset escalation + the Docker census-coherence repair)

> The continuation after the context cut: the P140 sprint (the MFA
> posture completion) was complete, committed `a4a012fc`, pushed with
> the session-290/291 logs (`012093aa` + `c7f98c57`). This session
> pulled the latest, verified the FULL-SURVIVAL recycle shape (PG
> running with both databases at v1.2.33 — the honest census 39/129 on
> both — Redis PONG, the venv + node_modules + chromium-1208 intact,
> both dev servers alive with the demo substrate), reproduced the
> standing baselines EXACTLY before any change (backend **2463** ·
> vitest **997/997** · e2e:full **83/83** · tsc/eslint/ruff 0 · mypy
> 683/823 · the env sweep zero drift), re-validated the two
> 2026-12-08 audits' register at HEAD, and executed the next
> prioritized sprint from the forward register — the register's head.

**The sprint selection:** the P140 plan's §4 register row 1 — the
forced-reset escalation for breach-alert hits (the P138 breach-corpus
screening's escalation half: the security-alert email + the
`BREACH_ALERT` audit row + the `breach_alerted_at` once-stamp exist;
the forced password reset on the next login does NOT — a corpus-hit
user keeps signing in with the very password the corpus implicates,
forever). PLUS this session's own live Docker find during the
audit-validation walk: **the contained stack's fail-closed census
cluster sat TWO RUNGS STALE** — `docker-initdb/02-test-db.sh`'s
`EXPECTED_DOMAIN_OBJECTS`/`EXPECTED_POLICIES` pair (37/123) +
`tests/check_docker_health.py`'s constants + the three static pins at
p98/p104/p106, while the p110 gate's own live `ON_ERROR_STOP` load
moved to 39/129 at P139 — the two clusters share no gate, which is
exactly how the drift survived four green sprints. The proven
consequence: a fresh container first-boot of the current schema would
**ABORT** in `verify_or_die` (`exit 1` — the db container crash-loops
on a CORRECTLY-loaded database), and a stack booted past that would
read false-unhealthy from the orchestrator's `health` subcommand.

**A — the forced-reset escalation (the schema rung v1.2.34,
column-only; the census UNCHANGED at 39/129/34; +17 backend tests +
3 web tests, RED-first).** The rung: `core.app_user.
password_reset_required_at` + its comment (the P137 column-only
precedent). The escalation: `_alert_user` writes BOTH stamps (the
once-stamp + the demand). The login gate in `login_user`: AFTER the
password verdict (never an oracle — a wrong password still answers
`invalid_credentials`; the lockout counter untouched, the password was
correct), BEFORE the `mfa_required`/`webauthn_required` gates (the
password itself is the suspect credential — the session must never
mint; a flagged user with a confirmed TOTP device sees
`password_reset_required`, not `mfa_required` — the ordering pin),
BEFORE the calm breach screen (a fresh-hit user's FIRST login
completes — the trio fires mid-login — the NEXT login is refused: the
register's own semantics). The clears: BOTH password-change paths
(`confirm_password_reset` — the mailbox-proven retirement;
`change_password` — the old-password-proven settings path); the
operator unlock NEVER clears it (the orthogonality pin — an operator
must never silently dismiss a breach-alert escalation). The web half:
the login page's `password_reset_required` branch renders the calm
escalation copy routing to the forgot-password link (the
account_locked precedent: never masked as the generic wrong-password),
pinned by its vitest pair + the plain-401 regression pin.

**B — the Docker census-coherence repair (this session's live find,
+6 backend tests, RED-first).** The constants move to the truth:
`02-test-db.sh` 37/123 → 39/129 + `check_docker_health.py` 37/123 →
39/129 (the self-test fakes' defaults in step; the orchestrator needs
no edit — its VERSION probe greps the health check's own constants).
The three stale pins move in step (p98/p104/p106). The NEW
cross-cluster coherence gate
(`tests/security/test_docker_backend_stack_p141.py`): the
health-check pair + the initdb pair must equal the p110 gate's
live-load census pair (39/129 at v1.2.34) — the next schema rung that
moves the census FAILS here unless the container cluster moves with
it. The drift class is structurally closed.

**The in-step version pins:** the 15 test files pinning the schema
header at v1.2.33 moved to v1.2.34 (the house in-step convention).

**The verification matrix (all green):** backend **2486 ×2** (2463 +
23; round 1 126s, round 2 on the live stack) · vitest **1000/1000**
(997 + 3) · e2e:full **83/83** (unchanged count — the standing specs'
logins stay single-factor; the escalation never fires without a corpus
hit and the demo pair never rides the corpus) · tsc 0 · eslint 0/0 ·
ruff 0 tree-wide (the one S105 on the new message constant — the
`noqa` with the WHY; the 4 I001s + 2 F401s + 2 E501s in the new test
files fixed) · mypy **683 = 683 — ZERO growth** · the corpus gate (the
manifest bumped FIRST: backend 2486 / web_unit 1000 / e2e 83 / badge
**3569**; the six surfaces + the badge updated) · the doc-truth gates
(46 passed across the six gate files) · the env sweep zero drift (no
new knobs — the column needs none) · rls_smoke **13/13 as
ledgersg_app** · the mobile-nav probe **17/17 — verdict #103: NO
TailwindCSS v4 bug** · the translate probe PASS (sequential — the
first run raced the concurrent backend suite, the §0-9 doctrine
re-confirmed live) · the screenshots **1440-1448, all
pixel-verified** (the canonical standing 8 + the sprint's own surface:
1448 the login forced-reset notice on the REAL dev stack, the demo
user flagged for the shot and restored after).

**The screenshot-verifier live catch (a real bug, fixed in-sprint):**
`scripts/verify-screenshots-session.py`'s pure-Python PNG decoder
never zlib-INFLATED the IDAT stream — it read DEFLATE bytes as
filter+scanline data, which either crashed (the IndexError at 1442)
or "verified" garbage numbers (a compressed stream's near-uniform
byte distribution mimics a plausible mean/variance — the numeric
coincidence that hid the bug; the pre-fix "mean=128" vs the true dark
theme mean ~13-21). The fix: `zlib.decompress` before the de-filter —
the 292 set verified with TRUE numbers; any earlier "OK" from this
script was luck, not a decode.

**The docs batch:** the P141 plan
(`docs/REMEDIATION_PLAN_2026-12-09_P141.md` — the §0 validation
ledger re-validates the register + names this session's Docker find)
+ this worklog entry + this log; the corpus surfaces (the README
badge + the intro + the Backend/Frontend rows + the expected-output
comment; the CLAUDE head 2.137.0 + the Frontend row; the PAD Test
Coverage row; the DEPLOYMENT preamble + the §7 expected-count + the
§13 ladder's v1.2.34 rung row [the p91 doc-drift gate demanded it —
its own RED was the in-step reminder]; the AGENTS head); the
CHANGELOG P141 row; the API guide **3.74.0** (the version head's
P141 observables + the P141 Addendum: the typed refusal's curl
journey + both cure paths); both posters (the P141 comment row +
2486/1000/3569; the qw4 sprint count 125 → 126); the sandbox skill
§8 numbers + the session-292 full-survival matrix note + the
two-clusters §9 lesson row; the `.env.example` re-verified (the sweep
zero drift; all three templates tracked — the standing requirement).

**The forward register (P142 candidates — the P141 plan §4):** the
passkey passwordless login (a product decision away) — now the
register's head · the H-01 live half (the sandbox `DELIVERED` receipt
— the standing no-daemon constraint) · audit 1's F-05 deeper half
(the read-only-transaction doctrine for the PDF route,
architectural) · the I-03 cash-discount half (the product decision +
the schema rung) · the forced-reset e2e journey (a dedicated pair +
a corpus-minted email + the backend restart — registered, not
executed: the shared-pair corpus would flag the demo pair and every
later spec's login would refuse) · the long-term register (the live
Docker build proof — the no-daemon constraint, standing; the IRAS API
filing).
