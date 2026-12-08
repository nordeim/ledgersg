# Remediation Plan — P143: the TWO REGISTERED E2E JOURNEYS (the passwordless e2e journey [the register's head] + the forced-reset e2e journey [the P141-registered dedicated-pair + corpus-minted shape]) — posture-only, NO schema change (v1.2.35 holds, the census UNCHANGED at 39/129/34)

> **Date:** 2026-12-09 · **Sprint:** P143 · **Session:** 296
> **Source register:** the P142 plan's §4 rows 1 + 5 — the two
> e2e-journey rows the P142 sprint deliberately left registered: (1)
> **the passwordless e2e journey** (the virtual-authenticator shape —
> Playwright's CDP WebAuthn machinery; a runner-level capability
> change, deliberately out of P142's scope) and (5) **the forced-reset
> e2e journey** (the dedicated-pair + corpus-minted + backend-restart
> shape, registered at P141 with the exact shape named: "a dedicated
> pair + a corpus-minted email + the backend restart — registered, not
> executed: the shared-pair corpus would flag the demo pair and every
> later spec's login would refuse; the dedicated-pair + pre-boot corpus
> shape is a runner-level change").
>
> - **This session's re-validation at HEAD `309ce06b`:** the
>   environment was the RECOVERED-DATA rebuild (the session-288/294
>   shape: the PG data directory survived the recycle with BOTH
>   databases at **v1.2.35** — the honest census **39/129** on both —
>   recovered through the §9 housekeeping-dir repair with ZERO data
>   loss; Redis 7.2.5, the backend venv, and node_modules were rebuilt
>   from source as three parallel daemon legs (~20 min); the
>   chromium-1208 re-pulled after the version resolve; both dev
>   servers re-daemonized; the demo substrate survived intact — the
>   login 200 immediately). The standing baselines reproduced EXACTLY
>   before any change: backend **2515** (92.49s) · vitest
>   **1005/1005** · tsc 0 · eslint 0 errors / 0 warnings · ruff 0
>   tree-wide · mypy ratchet **683/823 ZERO growth** · the env sweep
>   zero drift · the mobile-nav probe **17/17 (the verdict #105: NO
>   TailwindCSS v4 bug)** · the translate probe PASS (mid-flight 7,
>   sequential). The two 2026-12-08 audits' fix lists re-validated
>   CLOSED at HEAD (the spot probes: F-01's `acknowledge_filed_period`
>   + `tax_point_warnings` at payment_service.py:578/819 — P134;
>   F-03's `Decimal("1000.00")` completeness gate at
>   document_service.py:789 — P129; F-04's payments pre-check in
>   pdpa_service.py — P130; F-08's CI `permissions:` block — in place)
>   · the Docker static gates **52 green** (p93/p94/p95/p98/p110/
>   p119/p141 — the p110 set including the P142 colour byte pin; the
>   displayed `RED='\033'` in every Bash read of the orchestrator was
>   NOT re-investigated — the p110 byte pin already holds the
>   transport-safe truth, the §9 lesson's discipline).
>
> **The design doctrine:** this sprint is POSTURE-ONLY — both register
> rows are e2e journeys over ALREADY-LIVE surfaces (the P142
> passwordless backend + web legs; the P141 escalation + cure). No
> backend code changes, no web src changes, no schema rung (v1.2.35
> holds; the census UNCHANGED at 39/129/34). The deliverables are the
> two spec files and the runner-level legs that make the second
> journey POSSIBLE. The e2e count moves **83 → 85**; every other
> count is the ratchet (backend 2515 · vitest 1005 — zero change is
> the proof of posture-only).

## 0. The validation ledger (this session's re-validation at HEAD `309ce06b`)

| ID | Sev | Status | This session's re-validation |
|---|---|---|---|
| the register row 1 (the passwordless e2e journey) | posture head | OPEN — this sprint | The P142 surface is live (the service `begin_passwordless` + the view + the login page's `passwordless-use` button, all verified this session), but NO e2e spec exercises it: `ls apps/web/e2e/` carries passkey.spec.ts (the P139 two-factor journey — the typed-refusal path) and nothing touches the passwordless path. The vitest pair (login-passwordless.test.tsx) mocks the ceremony; the CDP virtual-authenticator journey against the REAL backend verifier does not exist. |
| the register row 5 (the forced-reset e2e journey) | posture | OPEN — this sprint | The P141 escalation is live (login_user's typed `password_reset_required` + the web branch + the `confirm_password_reset` cure, all verified), but NO e2e journey proves it: the P141 web tests mocked the typed refusal; the password-reset spec (P101) covers the reset flow WITHOUT the corpus-hit flagging; the e2e-full-runner has zero corpus legs (grep: no `BREACH`/`E2E_FORCED_RESET` in e2e-full-runner.mjs). The blocker the P141 register named — the shared-pair corpus would flag every later spec's login — resolves with the dedicated pair + the pre-boot corpus mint + the backend restart. |
| the runner restart mechanics (leg B's enabler) | — | VALIDATED this session | `BREACH_EMAIL_CORPUS_FILE=/tmp/x` on the process env IS read by decouple over the .env's empty line (the live probe this session: the env-override prints the path, the plain boot prints empty — screening off); the daemonize.py `O_APPEND` + `execvp` contract verified (the `env` prefix injects the knob; the pid file `/tmp/daemon-backend.pid` gives the teardown its kill); the corpus format is sha256-of-trimmed-lowercase-hex-per-line (breach_screening_service.py:81-85, the mtime cache re-reads on mtime change). |
| the register's remaining rows 2–4 + 6 | — | FORWARD (unchanged) | The H-01 live half (the no-daemon/no-credentials constraint, standing) · audit 1's F-05 deeper half (the read-only-transaction doctrine for the PDF route — architectural; P134 closed the executable timeouts half, verified in-tree this session) · the I-03 cash-discount half (the product decision + the schema rung) · the long-term register (the live Docker build proof, the IRAS API filing). |

## 1. The design (the legs, RED-first)

### A. The passwordless e2e journey (`e2e/passwordless.spec.ts`)

The CDP **virtual authenticator** (the passkey.spec.ts options verbatim
— ctap2/internal/resident-key/UV/presence-simulated) carries the whole
journey, ONE page, the per-run pair:

1. the password login (the runner's pair);
2. the settings page's passkey card — "Add passkey" (the REAL
   `navigator.credentials.create` → the finish POST → the row lands);
3. the logout;
4. **THE PASSWORDLESS CEREMONY — the register's head**: the login page
   with ONLY the email filled (the password field is NEVER touched —
   the possession proof is the only factor), the
   "Use a passkey instead" alternate submit (`passwordless-use`) →
   the begin (the email-only POST → the allow-list options) → the
   browser's assertion → the finish (the JWT pair) → the
   honored-redirect landing (the P16/FE-M1 doctrine: the
   logout-from-settings journey above carries ?redirect=/settings/ —
   the session lands BACK on the settings page, exactly as the plain
   and passkey logins behave; the passkey.spec.ts step-5 precedent —
   the sprint's live catch #1: the first draft asserted /dashboard
   and the run failed against the CORRECT code, the spec fixed);
5. the teardown (the P139 doctrine verbatim): the passkey removed
   through the card's own password-re-auth'd flow + the plain
   password login re-verified — every LATER spec's login stays
   single-factor.

The ordering rides the standing serial contract (alphabetical):
passkey.spec.ts → password-reset.spec.ts →
**passwordless.spec.ts** → pdpa.spec.ts — the teardown keeps
pdpa/quotes/reports/session/settings single-factor.

### B. The forced-reset e2e journey (the runner legs + `e2e/forced-reset.spec.ts`)

**B1 — the runner legs (`apps/web/scripts/e2e-full-runner.mjs`).** The
P141 register's named shape, verbatim:

1. **The dedicated pair** (`E2E_FORCED_RESET_EMAIL` +
   `E2E_FORCED_RESET_PASSWORD` — a SECOND per-run mint, never the
   run pair: the shared-pair corpus would flag every later spec's
   login and the suite would die mid-run — the P141 register's own
   blocker, resolved by the dedicated pair).
2. **The corpus mint** — `/tmp/ledgersg-e2e-breach-corpus.txt`
   carrying ONE line: the sha256 of the dedicated email
   (trimmed/lowercased — the service's own derivation).
3. **The corpus-equipped backend restart** — the runner stops the
   runserver daemon (the pkill pattern / the pid file), re-daemonizes
   it with `BREACH_EMAIL_CORPUS_FILE` in the env (the canonical
   `/tmp/backend.log` — the email-token channel + the §7a OOM
   doctrine: the fresh log IS the truncate-before-run), and polls the
   health endpoint before proceeding. The restart FAILS-SOFT: a host
   whose backend was not started the daemonized-runserver way exports
   the pair anyway and the spec SKIPS (the green-by-default
   `E2E_API_URL` philosophy — a skip is visible, never a crash).
4. **The teardown restore** — the backend re-daemonized WITHOUT the
   corpus knob (the plain state restored for the post-run probes and
   the screenshot captures; the main pair's standing logout rides
   first).

**B2 — the spec (`e2e/forced-reset.spec.ts`, the dedicated pair).**
The P141 escalation's full journey through the real UI + the real
corpus screen:

1. **The first login completes** (the P141 doctrine: a fresh-hit
   user's FIRST login completes — the trio fires MID-login; the
   dashboard URL asserts, the P101 org-less throwaway precedent);
2. **The logout** (the session from the first login);
3. **The second login is refused** — the typed
   `password_reset_required`: the escalation copy renders verbatim
   (the "appeared in a known data breach" notice, never masked as the
   generic wrong-password), routing to the Forgot-password link;
4. **The cure** — the forgot-password request (the always-calm copy)
   → the reset email's token read from the canonical backend log
   (the P101 `readBackendLog` + quoted-printable normalization
   convention) → the confirm POST with the new password →
   **the new-password login completes** (the flag cleared — the
   P141 semantics proven end-to-end).

The register endpoint mints the dedicated pair (the P101
registerThrowaway shape: email/password/full_name); the dedicated
user carries no org (the login-URL assertion precedent).

### C. The documentation batch

The corpus manifest bumped FIRST (backend 2515 UNCHANGED / web_unit
1005 UNCHANGED / e2e **83 → 85** / the badge **3603 → 3605**) + the
six pinned surfaces; the CHANGELOG P143 row; the API guide's P143
note (a version-head bump documenting the e2e posture — no API
change; the honest one-row addendum); both posters (the P143 row +
the numbers; the qw4 sprint count 127 → 128); the sandbox skill §8
numbers + this session's recovered-data note + the runner-corpus
convention (the §9 row for "the forced-reset spec skips when the
backend was not restarted corpus-equipped"); the AGENTS/CLAUDE heads;
the `.env.example` re-verified (the sweep zero drift — no new knobs;
the corpus knob is a STANDING one); the screenshots (the session-296
capture pair 1472-1479 + the sprint's own surface 1480); the worklog
entry + the session log.

## 2. The work items (TDD, RED-first)

- **A —** the passwordless spec (RED: the file does not exist; the
  grep proof) → the run against the live stack → GREEN ×2 (a
  first-run failure is a LIVE FIND and gets the honest root-cause
  treatment before proceeding — and one WAS caught: the honored
  redirect, a spec-shape bug, the code always correct).
- **B —** the RED proof in two halves: the spec written FIRST and
  run WITHOUT the runner legs (the skip state — the count proof:
  84 not 85), then the runner legs land (the corpus mint + the
  restart + the teardown) and the spec runs GREEN ×2. The runner
  legs' own failure modes (the restart fail-soft, the teardown
  restore) verified by the post-run backend state probe (the plain
  boot answers the health endpoint WITHOUT the corpus env).
- **C —** the docs batch (the manifest FIRST) + the screenshots +
  the worklog + the session log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2515 — UNCHANGED, the posture-only proof**) ·
vitest **1005/1005 UNCHANGED** · tsc 0 · eslint 0 errors / 0 warnings
· ruff 0 tree-wide · mypy ratchet **683/823 ZERO growth** ·
e2e:full **85/85 ×2** (both rounds first-run clean; the §7a OOM
doctrine rides the runner's fresh log) · rls_smoke **13/13 as
ledgersg_app** · the corpus gate (the manifest bumped FIRST: 2515 /
1005 / 85 / badge **3605**) · the Docker static gates (the standing
set, 52 green) · the doc-truth gates · the env sweep (zero drift —
no new knobs) · the mobile-nav probe (the verdict #105 re-run) · the
translate probe (sequential) · the screenshots **1472-1480
pixel-verified** (the canonical 8 + the sprint's own surface) ·
**schema v1.2.35 UNCHANGED** (the header/census pins — no rung this
sprint).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **Audit 1's F-05 deeper half** — the read-only-transaction
   doctrine for the PDF route (architectural; the executable
   timeouts half closed at P134, verified in-tree this session).
2. **Audit 1's I-03's cash-discount half** — the prompt-payment
   cash-discount display (the product decision + the schema rung).
3. **The H-01 live half** — the sandbox `DELIVERED` receipt (the
   standing no-daemon/no-credentials constraint).
4. **The long-term register (unchanged):** the live Docker build
   proof (the no-daemon constraint, standing) · the IRAS API filing.
