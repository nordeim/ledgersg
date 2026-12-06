# LedgerSG Remediation Report P104 — The Admin-Unlock + Breach-Log + Re-Send + Docker-Ops Batch

**Date:** 2026-12-06 (session 228-follow-on)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-06_P104.md` (validated against the
codebase before execution — every finding re-verified live, the baseline
reproduced first: backend **1642 ×2** (44.58s + 79.08s) · vitest **877**
· e2e:full **74/74** · the dev stack live at v1.2.12 (34 objects / 113
policies probed live on both databases))
**Scope:** the P103 forward register's items — the admin unlock console,
the web re-send surface, the breach-notification surface (the operator
runbook), the Docker ops completion (this session's operator
instruction) + M-01/L-01 verified CLOSED as already-remediated; schema
v1.2.12 → **v1.2.13** (ONE new table + three audit words + the
whitelist entry)

## 1. The validation (RED-first, every claim re-measured)

**M-01 — verified CLOSED (P96, re-read live).** The P103 register's
"SECRET_KEY default" entry was stale: `base.py` carries
`SECRET_KEY = config("SECRET_KEY")` with NO default (P96), dev/testing
set their own labelled throwaways, production/service reject weak keys,
and `tests/security/test_settings_hygiene_p96.py` pins the whole
contract. **L-01's digest pins likewise already landed** (P95: the
Dockerfile + both compose images carry `@sha256:` digests); the LIVE
build proof needs the daemon this sandbox lacks — re-registered
forward, honestly.

**A — the admin unlock console (Confirmed, Verified by grep + read).**
The P101 lockout stamps `failed_login_attempts` + `locked_until` and
the login gate consults them; the ONLY unlock path was the 15-minute
expiry — no unlock code path anywhere in apps/core (grep), no admin
surface, no audit word, and the roster's `MembershipSerializer`
carried no lock state (the web could not even SHOW a locked member).

**B — the breach-notification surface (Confirmed, Verified by grep).**
Zero `breach` hits across the backend — no table, no service, no
endpoint. PDPA 2020 Part 6A (ss 26A–26B) requires the assessment
record (kept even when not notifiable), the PDPC notification
(significant scale ≥ 500 / significant-harm classes), and the
individuals notification (harm classes). Audit report 2's PDPA-03 row
names the gap; the P102 PDPA batch closed every M-03 item except this.

**C — the web re-send surface (half-built, Verified by read).** The
backend `POST /auth/verify-email/` (always-calm, P101) existed with
ZERO web consumers: the verify-email landing's failed state told the
user to "Sign in and request one from your profile" — **a false
affordance** (the profile surface has no re-send control; grep over
src/: zero `verifyEmail` call sites besides the confirm POST).

**D — the Docker ops gap (the operator instruction).** The P98
contained stack (5 services; frontend deliberately excluded) +
check_docker_health.py were complete for the SERVING path, but the
orchestrator had no container-side `test` entry (the 02-test-db.sh
database had no consumer entry through the orchestrator) and no
`shell` entry — the agent-consumable VERIFICATION path.

**The RED run** (two files, 31 cases): **30 RED exactly as designed +
1 pre-green pin** (the non-vocabulary action still refused — the
existing boundary). GREEN landed the schema first (the breach-log
table + the three words + the whitelist), then the two services, the
four views, the serializers, the web surfaces, and the Docker entries
— **31/31 GREEN**, the full-suite blast radius exactly the documented
gates (the p91/p84/p68/p98 family + the version pin, all updated in
the same sprint) — zero unplanned regressions.

## 2. The remediation (what landed)

1. **Schema v1.2.13** (`database_schema.sql`): `core.pdpa_breach_log`
   lands (§21-position, the consent_record precedent verbatim): the
   discovery clock, the five s26A breach classes, the
   significant-scale `affected_count` (CHECK ≥ 0), the three-outcome
   s26B `assessment_outcome`, the two duty stamps, the
   OPEN/ASSESSED/CLOSED lifecycle, the §17b-pattern RLS four policies
   — a fresh load lands **35 domain objects / 117 policies**
   (verified by reload on both databases). The audit vocabulary gains
   `ACCOUNT_UNLOCKED` (the core.app_user auth shape) +
   `PDPA_BREACH_LOGGED`/`PDPA_BREACH_UPDATED` (on the breach row) in
   BOTH the §9 fresh-load CHECK and the accumulated re-add block; the
   append_event entity whitelist admits `('core', 'pdpa_breach_log')`.
2. **The admin unlock console**: `auth_service.unlock_member_account()`
   + `POST /orgs/{org}/members/{membership}/unlock/`
   (MemberUnlockView — can_manage_users-gated; clears the lockout
   pair idempotent-calm; the `ACCOUNT_UNLOCKED` audit row; the
   SELF-unlock refused with the typed `self_unlock_refused` — the
   lockout is the credential-stuffing defense, a self-unlock through
   an authenticated session is a lower bar than the login gate);
   `MembershipSerializer` gains `user_locked`/`user_locked_until`;
   the web members card renders the Locked badge + the honest Unlock
   confirm dialog + the state-derived Unlock button (+5 vitest).
3. **The PDPA s26 breach log**: `breach_log_service.py`
   (`log_breach` mints OPEN + `PDPA_BREACH_LOGGED`; `assess_breach`
   stamps the outcome + the two duty stamps — a CHANGED outcome
   supersedes and re-audits `PDPA_BREACH_UPDATED`; `list_breaches`
   the org-scoped newest-first read) + `POST/GET /orgs/{org}/pdpa/
   breach-log/` (BreachLogListCreateView — can_manage_org-gated
   write, member read) + `PATCH .../breach-log/{id}/` (the s26B
   assessment). The honest scope: the platform records the
   operator's assessment — it does NOT detect breaches; the DPO web
   console is registered forward (the P103 ack-ingest precedent).
   The retention matrix gains the §1 inventory row + row 7b (the
   record KEPT either way — s26's own record-keeping duty) + the
   standing gate entry.
4. **The web re-send surface**: the verify-email landing's failed
   state retires the false "request one from your profile"
   affordance for the honest inline re-send form — the email input +
   the Re-send button → `POST /auth/verify-email/` → the always-calm
   200 copy rendered verbatim (no registered/unregistered
   distinction in ANY state; +5 vitest).
5. **The Docker ops completion**: the orchestrator v2.4.0 gains
   `test` (the contained pytest suite — a throw-away api container
   via `docker compose run --rm` [auto-starts db+redis], the dev
   group installed in the throw-away layer [the lean production
   image stays dev-dep-free], `DB_NAME=test_ledgersg_dev` [the P62
   doctrine] + `DB_USER=ledgersg` [the suite's own posture — the
   app role force-RLSes every write]) + `shell` (the interactive
   bash path); `check_docker_health.py`'s expected count moves
   34 → 35 (the version probe's stale-volume drift detector rides
   the same constant); the standing p104 gate pins both entries +
   the count; the README/AGENTS/CLAUDE Docker-alternative notes
   land in the same batch.
6. **The session's own finding, fixed in-sprint**: the first GREEN
   pass of the breach test file asserted the CHECK violations inside
   ONE transaction — a violation aborts the surrounding transaction
   and the later probes poisoned it with `InFailedSqlTransaction`;
   each probe now rides its own `transaction.atomic()` block (the
   documented lesson).

## 3. The gate (POST-change, all green)

backend **1679P/0F/0S ×2** (1642 + 31 the P104 batch + 6 the Docker
gate) · vitest **887/887 (110 files)** (877 + 10 the P104 web batch)
· tsc 0 · eslint 0 errors (1 warning, pre-existing) · ruff 0
tree-wide · `make lint-mechanical` 0 · `make format-check` 0 · mypy
ratchet **665/823** (measured; the new service/views follow their
tiers' existing untyped conventions — the P102/P103 precedent) ·
**e2e:full 74/74** (the clean run) · mobile-nav + translate +
**the agent-browser live walk** — the FORTY-SECOND consecutive
TailwindCSS-v4 verdict (the standalone `translate` property +
`transition-property: transform, translate, visibility` probed live
on the open AND closed drawer; the nav link click auto-closes) ·
rls_smoke 13/13 as `ledgersg_app` (the 8001 server restarted with
current code) · the corpus-truth gate 4/4 (**1679 · 887 · 74 · badge
2640**) · the env sweep zero drift (zero new knobs — the PDPC
significant-scale floor is a service constant) · the Docker gates
28/28 (the p93-p98 family re-proven + the p104 gate's 6) · the
schema gates (v1.2.13 header + changelog + the §13 ladder row + the
§4 count 35/117) · the screenshots 885-890 pixel-verified (the
money shots: the members card's Locked badge + the Unlock confirm
dialog with the credential-stuffing copy, the verify-email re-send
form with the calm copy — DOM truths asserted per surface — + the
standing dashboard/banking/mobile-nav set).

## 4. The register forward

MFA (long-term), the DPO web console for the breach log, the
user-session/audit read surface, the live Docker build proof (no
daemon in this sandbox — re-registered), F-13 (the operator's own
decisions — the P81 doctrine).
