# Session 196 — the P88 sprint log

**The brief:** the standard six-phase prompt (the corpus now includes
session_195 — the P87 transcript the user committed at `08e02e9d`).

**The environment (the SURVIVING-host path — the first observed recycle
where the whole stack stood):** PG 17, Redis, the backend venv + dev
server, the web node_modules + dev server, and both .env files all
survived the sandbox recycle; only the session's tool state reset. The
readiness walk (§1 of the runbook) verified each layer before use —
PG `ledgersg_dev`/`test_ledgersg_dev` (24 core tables · 99 policies),
Redis +PONG, backend 401 (the expected unauth), web 307 (the canonical
redirect). **The session's own environment lesson:** a raw bash
`/dev/tcp` port probe (a Redis connectivity check) is
reverse-shell-shaped and the host policy blocks it — the whole agent
tool session 403'd immediately after (the prior attempt to continue
died mid-sprint; a restart recovered it). Probe ports with a plain
client (`redis-cli ping`, `psql -c 'SELECT 1'`) or a tiny Python
`socket.create_connection` — never bash `/dev/tcp`. The runbook's §9
troubleshooting table now teaches it.

**The audit (the P88 register + the fresh-session sweep):** the full
P87 baseline reproduced BEFORE any change — pytest **1367/1367** ·
vitest **800/800** · tsc/eslint 0 · **e2e:full 56/56** · mypy 630/823
· **mobile-nav 17/17 + translate PASS first-run** (mobile-nav 7 +
mobile-nav-ci 4 + navigation 6 — the three specs behind the "17/17") ·
the p83 probe 9/9 · the env sweep zero-drift — no live defect. The
register's primary item (the members-management UI) re-verified live:
the P87 six endpoints had ZERO frontend consumers (the grep walk) —
the settings page had no members surface, the invited user no
invitations surface. **One new find (Verified):** no roles list
endpoint exists anywhere in the URL tree — the invite/role-change
dropdowns' missing data source.

**The execution (TDD RED-first):** (1) the 6-test roles-endpoint batch
RED (404) → the `RoleListView` (one Q filter: the org's own roles +
the system roles, the `{results, count}` envelope) + the URL wiring →
GREEN — **and the batch immediately exposed the sprint's live find**:
the second system-role test failed with an FK violation. Root-caused
live: `TenantContextMiddleware` sets `_current_org_id` and never
resets it; `TenantModel.save()` auto-fills org_id from the leaked
contextvar — a tenant row saved with org unset after any org-scoped
request inherited the PREVIOUS request's org (a cross-tenant
corruption vector). (2) the 3-test contextvar-leak batch RED (the leak
pinned: the contextvar is the request's org after the response; a Role
saved post-request inherits the stale org) → the token/finally reset in
the middleware → GREEN (45 middleware/membership tests re-run — no
regression). (3) the 9-test hooks batch RED (module missing) →
`use-members.ts` (the org-scoped quintet + the auth-surface pair) + the
api-client seams (+5 endpoint rows) → GREEN. (4) the 12-test
MembersCard batch RED → the roster table + the can_manage_users-gated
invite form / role-change dialog / revoke confirm → GREEN (the
settings-page test gained the benign hooks mock). (5) the 5-test
InvitationsCard batch RED → the dashboard card on BOTH branches +
**the auth-provider fix** (refreshOrganisations now selects the
default/first org for an org-less user — the accept journey previously
left currentOrg null) → GREEN. (6) the 4-spec e2e file: two locator
scopings on the way (the Next route announcer also carries role=alert;
the pending row's affordance reads "Withdraw") — GREEN on the live
stack.

**The gate (post-change, every number executed):** pytest **1376 ×2**
· vitest **831/831** (100 files) · tsc 0 · eslint 0 · ruff 0 on
touched files · mypy **630/823** (the ratchet HELD) · **e2e:full
60/60** · mobile-nav 17/17 + translate — the TWENTY-FIFTH consecutive
sprint, NO TailwindCSS v4 bug (re-proven POST-change) · the
corpus-truth gate 4/4 (**1376 · 831 · 60 = 15+45 · badge 2267**) · the
p83 probe 9/9 · the env sweep zero drift (the twentieth) · npm audit 0
+ pip-audit 0 · 8 screenshots (672-679) pixel-verified via the
canonical pair (the substrate compactor run first — 29 drifted
documents reset to the canonical 12).

**The docs batch:** the four governing headers (CLAUDE 2.86.0 / SKILL
2.70.0 / PAD 3.75.0 / AGENTS P88 status), the README (the P88 milestone
entry + the corpus surfaces + the Frontend row + the badge), the API
guide **3.22.0** + the P88 addendum (the roles endpoint + the UI
journeys + the contextvar note), DEPLOYMENT's §16 P88 revision, both
posters (the counts + the qw4 membership card now names the full UI),
the sandbox-setup runbook (the /dev/tcp lesson + the P88 counts), the
`.env.example` twentieth re-verification, worklog + this session log +
the P88 report.
