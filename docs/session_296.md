# Session 296 Log — the P143 sprint (the two registered e2e journeys: the passkey passwordless e2e journey [the register's head] + the forced-reset e2e journey [the P141-registered dedicated-pair + corpus-minted shape])

> The continuation after the context cut: the P142 sprint (the passkey
> passwordless login + the WebAuthn login-path gate repair + the
> colour-constant byte pin) was complete, committed `2c5e341f`, pushed
> with the session-295 log (`309ce06b`). This session re-cloned the repo
> (the workspace had been reset), recovered the environment on the
> RECOVERED-DATA shape (the session-288/294 shape: the PG data
> directory survived at v1.2.35 on both databases, the §9
> housekeeping-dir repair, zero data loss; Redis + the venv +
> node_modules rebuilt as three parallel daemon legs, the
> chromium-1208 re-pulled), reproduced every standing baseline
> EXACTLY before any change (backend **2515** · vitest **1005/1000**
> — no, **1005/1005** · tsc/eslint/ruff 0 · mypy 683/823 · the env
> sweep zero drift · mobile-nav **17/17 (the verdict #105 — NO
> TailwindCSS v4 bug)** · the translate probe PASS), re-validated the
> two 2026-12-08 audits' closure register at HEAD (the spot probes +
> the 52 Docker static gates), and executed the register's two
> e2e-journey rows.

**The sprint selection:** the P142 plan's §4 register rows 1 + 5 —
the passwordless e2e journey (the register's head — the
virtual-authenticator shape, the runner-level capability change P142
deliberately left registered) + the forced-reset e2e journey (the
P141 register's named blocker: "the shared-pair corpus would flag
the demo pair and every later spec's login would refuse; the
dedicated-pair + pre-boot corpus shape is a runner-level change").

**A — the passwordless e2e journey (+1 spec, e2e 83 → 84):**
`e2e/passwordless.spec.ts` — the CDP virtual authenticator (the
passkey.spec.ts options verbatim) carries the whole ceremony against
the real backend verifier: the password login → the settings passkey
add → the logout → **the passwordless ceremony** (the email-ONLY
fill — the password field never touched, its own toHaveValue("")
invariant — the "Use a passkey instead" alternate submit → the
email-only begin → the assertion → the finish's JWT pair → the
honored-redirect landing) → the P139 teardown doctrine (the
passkey removal + the plain-login re-verify). **The sprint's live
catch #1 (a spec-shape bug, not a code bug):** the first run
asserted `/dashboard` — the passwordless login honors the same-app
redirect param exactly as the plain and passkey logins do (the
P16/FE-M1 doctrine: the logout-from-settings carries
?redirect=/settings/, the session lands BACK on the settings page —
the passkey.spec.ts step-5 precedent). Fixed in the spec; the
implementation was always correct.

**B — the forced-reset e2e journey (the runner legs + 1 spec, e2e
84 → 85):** the e2e-full-runner's forced-reset legs — the dedicated
pair + the one-line corpus mint + the corpus-equipped backend
restart (the env-verified decouple precedence) + the fail-soft
contract + the teardown's plain-backend restore (+ the §7a OOM
doctrine riding the runner's log truncation). The spec: the
corpus-hit FIRST login completes → the SECOND login's typed
`password_reset_required` refusal (the escalation copy verbatim) →
the forgot-password cure (the log-channel token) → the new-password
login completes → the old password refused — the P141 semantics
proven end-to-end through the REAL corpus screen. **The sprint's
live catch #2:** tsc rejected the first draft's `string | undefined`
env reads — fixed through the creds.ts seam (the P99 pattern's
throwing helpers `forcedResetEmail()`/`forcedResetPassword()`), the
standalone armed re-run green after the refactor.

**The verification matrix (all green):** backend **2515 ×2** —
UNCHANGED, the posture-only proof (zero production-code changes;
the corpus gate 4/4 inside both rounds) · vitest **1005/1005** ·
e2e:full **85/85 ×2** (both first-run clean; the runner's legs
armed + restored cleanly both times) · tsc 0 · eslint 0/0 · ruff 0
tree-wide · mypy **683 = 683 ZERO growth** · rls_smoke **13/13 as
ledgersg_app** · the Docker static gates (52 green) · the env sweep
zero drift (no new knobs) · mobile-nav **17/17 (the verdict #105)**
· the translate probe PASS · the screenshots **1472-1480, all
pixel-verified** (the canonical 8 + the sprint's own surface: 1480
the login page's forced-reset escalation copy, the demo user flagged
for the shot and restored after — the P141 1448 precedent).

**The docs batch:** the P143 plan + the CHANGELOG row + the corpus
surfaces (the manifest FIRST: 2515 / 1005 / 85 / badge **3605**; the
README badge + intro + E2E row; the CLAUDE Frontend row; the PAD
Test Coverage row; the DEPLOYMENT preamble + §7 + the runner's
forced-reset-legs documentation) + the API guide **3.76.0** (the
posture-only version head + the P143 Addendum's curl-level
reproduction of both journeys) + both posters (the P143 comment row
+ the numbers; the qw4 sprint count 127 → 128) + the sandbox skill
§8 numbers + the session-296 recovered-data note + the §9
forced-reset-skip row + the AGENTS/CLAUDE heads (CLAUDE 2.139.0) +
the `.env.example` re-verified (the sweep zero drift — the sprint
rode the existing corpus knob, no new env keys).

**The forward register (P144 candidates — the P143 plan §4):** audit
1's F-05 deeper half (the read-only-transaction doctrine for the PDF
route — architectural) · audit 1's I-03 cash-discount half (the
product decision + the schema rung) · the H-01 live half (the
standing no-daemon/no-credentials constraint) · the long-term
register (the live Docker build proof, the IRAS API filing).
