# Session 294 Log — the P142 sprint (the passkey passwordless login + the WebAuthn login-path gate repair + the colour-constant byte pin)

> The continuation after the context cut: the P141 sprint (the
> breach-alert forced-reset escalation + the Docker census-coherence
> repair) was complete, committed `09b11d09`, pushed with the
> session-292/293 logs (`c7f98c57` + `39bb5f19`). This session
> re-cloned the repo (the workspace had been reset), recovered the
> environment on the RECOVERED-DATA shape, reproduced every standing
> baseline EXACTLY before any change (backend **2486** · vitest
> **1000/1000** · tsc/eslint/ruff 0 · mypy 683/823 · the env sweep
> zero drift · mobile-nav **17/17 (verdict #104 — NO TailwindCSS v4
> bug)** · the translate probe PASS), re-validated the two
> 2026-12-08 audits' register at HEAD, and executed the register's
> head — plus two live finds of its own audit walk.

**The sprint selection:** the P141 plan's §4 register row 1 — the
passkey passwordless login (the register's product head) — PLUS this
session's live find: **the WebAuthn login-path gate bypass**
(`begin_login` re-verified the password through `authenticate()`
directly — never `login_user`'s gate family — so the P101 lockout
and the P141 forced-reset escalation were bypassable through the
direct passkey two-factor path; proven live on the dev stack: the
locked demo account's password login refuses `account_locked` while
the direct webauthn begin passes the verdict; the passkey path's
session mint also never ran the P138 breach screen).

**A — the passwordless login (the schema rung v1.2.35
CONSTRAINT-ONLY; the census UNCHANGED at 39/129/34; +19 backend
tests + 5 web tests, RED-first).** The product decision resolved:
the email-identified, password-free ceremony (the allow-list shape
serves both discoverable and non-discoverable credentials). The
constraint rung was DISCOVERED RED — the first GREEN attempt hit
`webauthn_challenge_kind_check` (the kind column's CHECK didn't
admit 'passwordless'); the rung now carries the CHECK swap (both the
CREATE and the idempotent ladder rung), applied to both live DBs.
The begin: the `login_user` gate family (the lockout gate + the
P141 forced-reset gate — a flagged account mints no session on ANY
factor path) + the no-enumeration synthesized options (unknown
emails / inactive accounts / passkey-less users all answer the SAME
200 decoy shape, no challenge row minted — the
`request_password_reset` always-calm doctrine at the ceremony
boundary). The finish: the kind dispatch extends to
`"passwordless"` — the login branch's own mint (the JWT pair + the
LOGIN audit row + the breach-screen rider). The web half: the login
page's "Use a passkey instead" alternate submit (RED-first vitest
pair; the button name deliberately avoids the existing suites'
`/sign in/i` locator — the strict-mode collision).

**B — the gate repair (+9 backend tests, RED-first).** The gates
lifted to `begin_login` (the lockout gate BEFORE the password
verdict — the `login_user` order, pinned; the P141 gate after) +
`screen_login` now fires at `finish_assertion`'s login mint (the
calm rider at EVERY login-path session mint). The 401 mapping for
the begin's typed refusals.

**C — the phantom find, honestly closed (+1 test).** The planning
walk's "P128 colour regression" (the six orchestrator constants
"still the bare-ESC shape" in every displayed probe) was itself a
DISPLAY artifact: the shell transport EATS the literal `[0;31m`
sequences in displayed output — the constants were ALWAYS the styled
CSI form (verified transport-safe — booleans only, never printing the
constants — at the working tree, HEAD, the P128 commit, and the P128
parent; the P128 session's own "repair" was a repair of a phantom —
its 3-hunk patch carried only the banner hunks because nothing was
wrong). The real gap: no gate pinned the bytes. The p110 gate's NEW
byte pin (`test_the_colour_constants_carry_styling_sequences`) closes
the trap class: the next agent who sees a mangled display checks the
gate instead of investigating a phantom — the sandbox skill's §9
lesson row rides the same batch.

**The in-step version-pin sweep:** the 17 test files pinning the
schema header at v1.2.34 moved to v1.2.35 (four caught by the
full-suite run — the sweep is never complete on the first pass; the
p91 doc-drift gate demanded the DEPLOYMENT §13 ladder row in step).

**The verification matrix (all green):** backend **2515 ×2** ·
vitest **1005/1005** · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy
**683 = 683 ZERO growth** · e2e:full **83/83 ×2** (both first-run
clean) · rls_smoke **13/13 as ledgersg_app** · the corpus gate (the
manifest bumped FIRST: 2515 / 1005 / 83 / badge **3603**) · the
Docker static gates (29 re-run green, incl. the new byte pin) · the
doc-truth gates · the env sweep zero drift · mobile-nav **17/17
(verdict #104 — NO TailwindCSS v4 bug)** · the translate probe PASS ·
the screenshots **1456-1464, all pixel-verified** (the canonical 8 +
the sprint's own surface: 1464 the login page's passwordless
alternate submit).

**The docs batch:** the P142 plan
(`docs/REMEDIATION_PLAN_2026-12-09_P142.md` — its §0 validation
ledger re-validates the register + names BOTH live finds, the phantom
honestly labelled) + this worklog entry + this log; the corpus
surfaces (the README badge + the intro + the Backend row + the
expected-output comment; the CLAUDE head 2.138.0 + the Frontend row;
the PAD Test Coverage row; the DEPLOYMENT preamble + §7 + the §13
ladder's v1.2.35 rung row; the AGENTS head); the CHANGELOG P142 row;
the API guide **3.75.0** (the version head's P142 observables + the
P142 Addendum: the passwordless begin's curl journey + the gate
repair's typed refusals); both posters (the P142 comment row +
2515/1005/3603; the qw4 sprint count 126 → 127); the sandbox skill
§8 numbers + the session-294 recovered-data note + the §9
display-mangling lesson row; the `.env.example` re-verified (the
sweep zero drift — the passwordless rode the existing WEBAUTHN
knobs; all three templates tracked).

**The forward register (P143 candidates — the P142 plan §4):** the
passwordless e2e journey (the virtual-authenticator shape — a
runner-level capability change, registered) · the H-01 live half
(the standing no-daemon constraint) · audit 1's F-05 deeper half
(the read-only-transaction doctrine for the PDF route) · the I-03
cash-discount half · the forced-reset e2e journey (the dedicated-pair
corpus shape, registered P141) · the long-term register (the live
Docker build proof, the IRAS API filing).
