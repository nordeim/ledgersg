# Session 277 / P133 — the audit-coverage close (30/34) + the CI + demo-image hardening + the override surface rider

Continuing the standing sprint — **session 277 / P133** (the interrupted
session-276 continuation, finished whole), executing the P132 forward
register's first item (audit 2's M-01's third ladder rung — THE CLOSE —
+ audit 1's F-08 + F-09 + audit 2's M-03's UI half — the M-01 leg rides
the ONE schema rung **v1.2.29**; TDD RED-first). The workspace survived
the recycle (the servers were already up; the health endpoint green
against the intact canonical substrate); all baselines were reproduced
before any change (pytest 2235 · vitest 932 · tsc 0 · eslint 0/0 ·
ruff 0 · mypy 682≤823 · env sweep zero drift · mobile-nav 17/17 — the
91st verdict).

**M-01's third ladder rung (audit 2, Medium) — THE CLOSE** — the six
transient security-artifact triggers: RED first (15 failures — the
coverage rows, the redaction, the census). The GREEN:
`trg_audit_email_invitation` (org-anchored) / the org-less
`password_reset_token` + `email_verification_token` (the
name-guarded NULL anchor — only core.organisation anchors its own id)
/ `consent_record` / `pdpa_breach_log` / `peppol_transmission_log`
(the P126/P131/P132 DROP+CREATE pattern): the DB audit coverage
**24 → 30 tables — THE LADDER CLOSED at 30/34**: the four deliberate
exclusions (audit.event_log — the trail itself — + the non-UUID PK
static catalogues core.currency, coa.account_type,
coa.account_sub_type) are named and pinned as the FINAL design
posture (the P132 registered forward design call closed with the
exclusions standing). The shared writer's `token_hash` REDACTION
extension rides the same rung (to_jsonb - 'token_hash': the sha256
hex never lands in the immutable trail — the P97/P132 envelope
doctrine extended to the token artifacts; the consumption/expiry
FACTS ride changed_fields). The §17g search_path re-pin rides the
rung (the P132 live-catch lesson institutionalized — the rung
carries the ALTER inline). **THE LIVE CATCH:** the p110 fresh-boot
gate caught the rung's first placement — before the P104 end-of-file
table blocks, a forward reference under the official entrypoint's
ON_ERROR_STOP initdb load; the block moved AFTER them (a new
trap-table row in the sandbox skill documents the class). +17
tests.

**M-03's surface rider (audit 2, Medium) — the UI half** — RED first
(the component absent). The GREEN: the web `PeriodLockOverrideCard`
(the operator's GUC-pair contract surfaced — the ticket + the
override, the calm-copy posture, the dedicated card on the settings
page) + the audit-log-card's `PERIOD_LOCK_OVERRIDE` filter option
(the dedicated evidence row filterable like every other action) +
the backend filter regression (the seam pinned, 2/2). +6 web tests
+ 1 dropdown row + 2 backend tests.

**F-08 (audit 1, Low) — the CI hardening** — RED first (6 failures —
no permissions block anywhere, every action pinned to a mutable
tag). The GREEN: the workflow's top-level `permissions: contents:
read` + ALL 16 `uses:` lines SHA-pinned to the live-resolved
commits (the refs dereferenced live from the GitHub API this
session; the tags are lightweight so the refs ARE the commit SHAs)
with the Dependabot-readable `# vN` comments. +6 tests.

**F-09 (audit 1, Low) — the demo-image hardening** — RED first (6
failures — the published default password baked into the image, the
shell-interpolated SQL, the blanket trust, the missing doctrine).
The GREEN: (a) the fail-closed `DB_PASSWORD` gate — unset/empty/
historical default each refuse to start; (b) the `psql -v pw=…`
with `:'pw'` placeholder quoting (the injection surface gone);
(c) the `trust` scoping to the postgres OS user only; (d) the
demo-only doctrine stated in the HF doc. Both the Dockerfile's
inline entrypoint copy and `docker/entrypoint.sh` carry the gate.
+6 tests.

**The in-step pin updates:** the six version pins across the test
tree ride the rung (p120/p123/p131 + the three more); the p96
invitation test's audit-row count grew (the new email_invitation
trigger emits its own row — the app-emit + the DB trigger + the
app_user row).

**The Docker-stack review round (the standing ask):** the four
deployment files (`apps/backend/docker-compose.yml`,
`docker-initdb/02-test-db.sh`, `backend_api_service_docker.sh`,
`tests/check_docker_health.py`) re-reviewed against the P93–P131
posture — INTACT (58/58 static gates; the 35/117 counts hold; the
stack's version surfaces flow dynamically from the schema header,
now v1.2.29).

**The interruption + the continuation:** the sprint's tool
infrastructure died after e2e run 1 (all work saved to disk;
nothing lost). The continuation re-verified the stack (all four
services alive — the :8001 app-role instance re-minted for the
smoke, killed after), then finished: e2e run 2 (81/81 — both runs
clean, the teardown's refresh-token blacklist confirmed), rls_smoke
13/13 as `ledgersg_app`, the corpus bump, the docs batch, the env
sweep, the mobile-nav re-probe, the screenshots, the worklog, this
session log, the commit + push.

**The verification matrix (all green):** backend **2266 ×2** (2235 +
31) · vitest **939/939** (932 + 7) · tsc 0 · eslint 0/0 · ruff 0 ·
mypy ratchet **682≤823 — ZERO growth** · e2e:full **81/81 ×2** ·
rls_smoke **13/13** · corpus gate green (badge **3286**) · the
Docker static gates 58/58 · the doc-truth gates green
(claims-registry 9/9 + schema-doc 4/4 + corpus 4/4) · env sweep zero
drift (NO new key) · mobile-nav **17/17 — the NINETY-SECOND
consecutive verdict: NO TailwindCSS v4 bug** · screenshots
**1312–1319 pixel-verified** (the 8 standing surfaces on the reset
canonical state) · schema **v1.2.29** (the header + the changelog +
the §13 ladder rung; 35 domain objects / 117 policies UNCHANGED).

**The docs batch:** the P133 plan · CHANGELOG · the manifest + the
corpus surfaces · the AGENTS/CLAUDE heads (CLAUDE 2.130.0) ·
DEPLOYMENT (the P133 revision preamble + the §13 ladder rung
v1.2.28 → v1.2.29) · the API guide 3.67.0 (the six new
entity_table values — no endpoint change) · both posters (ds1's
stat + changelog comment; qw4's stat + the terminal line, 122
remediation sprints) · the sandbox skill (§8's readiness numbers +
the new p110-ordering trap row) · the worklog + this session_277
log.

**The forward register (P134 candidates):** audit 1's **F-01
option (2)** — the stronger blocking semantics · **F-05** (the
request-transaction I/O deferral) · the M-02 rider (a true metrics
seam) · the **H-01 live half** (the sandbox DELIVERED receipt —
needs a daemon/network-equipped host) · the **H-02 MFA register**
· the dev host-split cookie alignment · the live Docker build
proof · IRAS API filing.
