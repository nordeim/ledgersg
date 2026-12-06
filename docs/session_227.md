# Session 227 — the P103 sprint (the IRAS-ack + retention + hygiene batch)

The re-entry: `git pull` brought `docs/session_226.md` upstream (the
P102 recovery session's own log, pushed as `3e5c1d25`) — the register it
closes on names the P103 scope: M-06/M-07/M-08, F-13, the live Docker
build proof. The baseline reproduced first (backend 1611 · vitest 875 ·
the dev stack alive at v1.2.11 on both databases — 34 objects / 113
policies probed live; all 26 org_id tables guarded), then the three
findings validated against the code before any change:

- **M-06** read in the file: the §12 generator's 19-table VALUES list
  vs the hand-written blocks; two verbatim dead duplicates (§12's
  organisation special-case superseded by §17's hardened set; §18's
  byte-identical event_log repeat ahead of §19's writer).
- **M-07** read in the matrix + the service: the financial classes
  "Not in scope"; the subject-access export carrying no integrity
  anchor.
- **M-08** read at the model level: `mlr_status` / `mlr_received_at` /
  `iras_submission_id` declared, written by zero code paths.

The RED batch: 23 failures exactly as designed + 4 pre-green pins (the
today-truth structural checks) across three new files + the 4-case
doc-truth extension. The GREEN sequence: the DDL hygiene first (the
two dead blocks removed; PEPPOL_ACK in both CHECK lists; the entity
whitelist gains the transmission log; the header v1.2.12 + the
changelog row; the END banner's stale v1.2.5 fixed as found residue) —
then the reloads, then the service/views/tasks/seed, then the digest +
the web digest line, then the doc batch. The blast radius: exactly the
two documented pins (the P81 seed 4 → 5, the §13 ladder row) — zero
code regressions.

The session's own findings (each fixed + proven, reported honestly):

1. **The e2e first run went 67/74** — the dev-server restart had
   redirected stdout off `/tmp/backend.log`, the canonical path the
   P89/P101 email-token specs read the delivered evidence from (the
   troubleshooting row already documented it); the interrupted run
   also left 8 stale pending invitations that broke the re-run's
   strict-mode locators. The fix: the canonical path + the residue
   cleanup + the rate flush → **74/74 on the clean re-run**.
2. **The whole-file reload wiped the demo substrate** — the schema
   file opens with DROP SCHEMA CASCADE ×7, so the §4 "reload" is a
   full wipe by design. The e2e suite never noticed (it bootstraps its
   own per-run substrate — P99's self-sufficiency proving itself); the
   standing surfaces did. The documented one-command bootstrap
   restored them; the capture set then landed.
3. **The both-references contract** — the RED draft's "exactly one"
   became the deliberate both-may-ride design (the message id is the
   lookup, the IRAS reference the stamp; the cross-wired pair
   resolving to different logs is the true conflict).
4. **The full-suite logger orphaning** — the sweep test's capture saw
   nothing under a sibling's dictConfig; the monkeypatch on the tasks
   module's own `logger` attribute is the only stable seam.

The closing gate: backend **1642 ×2** · vitest **877/877** · tsc 0 ·
eslint 0/0 · ruff 0 · lint-mechanical 0 · format-check 0 · mypy ratchet
**651/823** · **e2e:full 74/74** · mobile-nav + translate — the
forty-first consecutive TailwindCSS-v4 verdict · rls_smoke 13/13 · the
corpus gate 4/4 (**1642 · 877 · 74 · badge 2593**) · the Docker gates
22/22 + the orchestrator's version probe reading v1.2.12 · the env
sweep zero drift · the screenshots 881-884 pixel-verified (the privacy
card's digest line the money shot, its DOM truth asserted by regex).

The docs batch: the plan + report + this log; the README P103
milestone + the badge/test-suite/Backend-row surfaces; the AGENTS/
CLAUDE heads (CLAUDE 2.100.0); the corpus manifest + the note; the
DEPLOYMENT §13 ladder row + the §7 expected output; the API guide
3.37.0 + the P103 addendum; the matrix's §2b + the extended truth gate;
both posters (ds1: the P103 history line + the 1642 stat; qw4: the
2593/P103 counter + the 103-sprint counter + the terminal's live
count); the sandbox skill's §8 readiness numbers; the .env.example
zero-knob re-verification (the sweep re-executed live: 22 backend
reads + the web pair).

The register forward: M-01, L-01 (the daemon-gated class), MFA, the
admin unlock console, the web re-send surface, the breach-notification
surface, the live Docker build proof, F-13.
