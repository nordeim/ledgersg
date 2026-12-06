# Session 231 — the P105 sprint (the DPO web console + the audit-log read + the user-session read batch)

The re-entry: `git pull` brought `docs/session_230.md` upstream
(the P104 sprint's continuation log, pushed as `b3bb094e`) — the
register it closes on names the P105 scope: the DPO web console for
the breach log, the user-session/audit read surface, MFA (long-term),
the live Docker build proof (no daemon), F-13. The baseline reproduced
first (backend **1679 ×2** · vitest **887/887** · the dev stack live at
v1.2.13 on both databases — **35 objects / 117 policies** probed
live; PG 17 rootless, Redis, both dev servers), then the register
validated against the code:

- **A (the DPO web console) read empty**: the P104-B breach-log API
  was complete with ZERO web consumers — no api-client seam, no hook,
  no card.
- **B (the audit-log read surface) read write-only**: audit.event_log
  is written everywhere and read NOWHERE — the schema's own §17
  comment states "no API endpoint reads audit.event_log — verified"
  (grep confirmed: zero read views, services, URLs).
- **C (the user-session read surface) read bulk-only**: the
  token-blacklist infrastructure was a bulk-writer's tool — no
  per-session listing, no single-session revoke.

The RED batch: two files, **21 failures exactly as designed + 1
pre-green pin** (the non-member refusal — the existing boundary).
The GREEN sequence: the audit_read_service + the AuditEventSerializer
+ the AuditLogListView + the URL, then the auth_service session pair
(list_sessions + revoke_session) + the two auth-namespace endpoints,
then the web batch (the api-client seams + the use-pdpa breach hooks +
the new use-audit-log/use-sessions + the three settings cards + the
settings-page mock patches).

**The sprint's first own finding, fixed in-sprint (the e2e proof):**
the audit card's first render read `row.changed_fields.length` — the
trigger-written audit rows carry `changed_fields` NULL (246 live
rows) — the settings page crashed through the route's error boundary
and the first e2e:full run failed 5 specs (every settings-page
walker). The defensive `(row.changed_fields ?? [])` render + the
type `string[] | null` + the null-fixture regression pin; the clean
second run passed 74/74.

**The sprint's second own finding (the account-security gap the
surface exposed):** the sessions card's `is_current` marker could
never match in the live app — traced live with the instrumented
endpoint (the cookie WAS present; its jti had NO OutstandingToken
row) to the ROOT CAUSE: `refresh_access_token`'s rotation minted a
BARE `RefreshToken()` — never registered in the outstanding list
until the lazy blacklist. TWO consequences: the sessions surface
could not see the live rotated token, AND `_blacklist_all_user_tokens`
(the password-change bulk revoke, H-05's own promise) iterates the
outstanding list — an active rotated session SURVIVED a credential
change. The simplejwt canonical rotation registers the successor with
`outstand()`; the project's custom seam now does the same, RED-first
pinned (+3 tests: tracked-from-mint, the marker-matches-after-rotation,
the bulk-revoke-covers-the-rotated-token). The corpus manifest
re-bumped mid-sprint: 1701 → 1704 (badge 2680 → 2683) with the
correction note.

The closing gate: backend **1704 ×2** (45.34s + the re-runs) ·
vitest **905/905 (113 files)** · tsc 0 · eslint 0 errors (1 warning,
pre-existing) · ruff 0 tree-wide · lint-mechanical 0 · format-check 0 ·
mypy ratchet **675/823** (measured; the tier conventions) ·
**e2e:full 74/74** (the clean run with the outstand fix) · mobile-nav
+ translate + **the agent-browser live walk** — the FORTY-THIRD
consecutive TailwindCSS-v4 verdict (the standalone `translate`
property + `transition-property: transform, translate, visibility`
probed live on the open AND closed drawer at the 375px viewport; the
nav link click auto-closes) · rls_smoke 13/13 as ledgersg_app (the
8001 server restarted with the final code) · the corpus gate 4/4
(**1704 · 905 · 74 · badge 2683**) · the env sweep zero drift (zero
new knobs — all three surfaces are permission-gated reads) · the
Docker gates 28/28 (static — no daemon) · the schema gates (v1.2.13
UNCHANGED — 35/117) · the screenshots 891-897 pixel-verified (the
money shots: the breach-log card's records + log form; the s26B
assess dialog with the KEPT-either-way copy; the audit-trail card
filtered to the breach rows; the sessions card's current-device
marker + the other-device sign-out affordances — DOM truths asserted
per surface — + the standing dashboard/banking/mobile-nav set).

The docs batch: the plan + report + this log; the README P105
milestone + the badge/test-suite/Backend-row/Frontend-row surfaces +
the Current-Status rows (the stale v1.2.11 Database row corrected to
v1.2.13/34 tables); the AGENTS/CLAUDE heads (CLAUDE 2.102.0); the
corpus manifest + the mid-sprint correction note; the API guide
3.39.0 + the P105 addendum (the three surfaces' contracts: the
audit-log's pagination + filters + the governance gate; the sessions'
current marker + the two typed refusals; the breach console's first
web consumer); both posters aligned (ds1: the P105 history line + the
1704 stat; qw4: the 2683/P105 counter + the 105-sprint counter + the
terminal's live count); the sandbox skill's §8 readiness numbers
post-P105 (pytest 1704 / vitest 905 / mypy 675/823); the root
`.env.example` gains the P105 re-verification entry (zero new knobs —
the sweep re-executed live).

The register forward: MFA (long-term), the live Docker build proof
(no daemon — re-registered), F-13 (the operator's own decisions — the
P81 doctrine), the audit-log export/digest surface (the read landed
first; the export class rides a future sprint), the breach-log e2e
spec (the web console's Playwright walk — this sprint's vitest pins
the DOM truths; the live-stack e2e class is the follow-on).
