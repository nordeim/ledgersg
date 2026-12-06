# Session 229 — the P104 sprint (the admin-unlock + breach-log + re-send + Docker-ops batch)

The re-entry: `git pull` brought `docs/session_228.md` upstream (the
P103 closing log, pushed as `bcf48af1`) — the register it closes on
names the P104 scope: M-01, L-01 (daemon-gated), the admin unlock
console, the web re-send surface, the breach-notification surface, the
live Docker build proof, F-13. The baseline reproduced first (backend
1642 ×2 · vitest 877 · the dev stack live at v1.2.12 on both
databases — 34 objects / 113 policies probed live), then the register
validated against the code:

- **M-01 verified CLOSED** — the P103 register's entry was stale:
  base.py has carried `SECRET_KEY = config("SECRET_KEY")` with no
  default since P96, with the settings-hygiene gate pinning the
  whole contract. **L-01's digest pins likewise already landed**
  (P95). No code; the plan corrects the register.
- **A (the unlock console) read empty**: no unlock code path, no
  roster lock state — an operator watching a locked-out user waits
  out the fifteen-minute timer with no recourse.
- **B (the breach log) read empty**: zero `breach` hits — the PDPA
  s26 record surface (audit report 2's PDPA-03 remainder) unbuilt.
- **C (the re-send) read half-built**: the backend always-calm
  endpoint existed with zero web consumers — the landing page told
  users to "request one from your profile", a FALSE affordance (no
  such control exists).
- **D (the Docker ops) read the gap**: the P98 stack served the API
  path (up/seed/smoke) but had no container-side test entry and no
  shell entry — the agent-consumable VERIFICATION path this
  session's instruction names.

The RED batch: two files, **30 failures exactly as designed + 1
pre-green pin** (the non-vocabulary refusal — the existing
boundary). The GREEN sequence: the schema first (the breach-log
table + the three audit words + the whitelist entry + the header
v1.2.13 + the changelog; both databases reloaded — the end-state
probed live at **35 objects / 117 policies**), then the two services
+ the four views + the serializers + the roster fields, then the web
batch (the members card's badge/dialog/button + the verify-email
re-send form), then the Docker entries (the orchestrator's `test` +
`shell` + the health check's 35-count pin + the p104 standing gate).

The session's own finding, fixed in-sprint: the first GREEN pass of
the breach test file asserted CHECK violations inside ONE
transaction — a violation aborts the surrounding transaction and the
later probes poisoned it (`InFailedSqlTransaction`); each probe now
rides its own atomic block. The blast radius otherwise: exactly the
documented gate family (the p91/p84/p68/p98 pins + the version pin,
all updated in the same sprint).

The closing gate: backend **1679 ×2** · vitest **887/887** · tsc 0
· eslint 0 errors (1 warning, pre-existing) · ruff 0 ·
lint-mechanical 0 · format-check 0 · mypy ratchet **665/823**
(measured; the tier conventions, the P102/P103 precedent) ·
**e2e:full 74/74** · mobile-nav + translate + **the agent-browser
live walk** — the FORTY-SECOND consecutive TailwindCSS-v4 verdict
(the standalone `translate` property probed live on the open AND
closed drawer) · rls_smoke 13/13 as ledgersg_app · the corpus gate
4/4 (**1679 · 887 · 74 · badge 2640**) · the env sweep zero drift ·
the Docker gates 28/28 (static — no daemon in this sandbox) · the
screenshots 885-890 pixel-verified (the members card's Locked badge +
the Unlock dialog the A money shots; the verify-email re-send form
the C money shot; the standing set besides).

The docs batch: the plan + report + this log; the README P104
milestone + the badge/test-suite/Backend-row/Frontend-row surfaces +
the Docker-alternative note in the Test Execution section; the
AGENTS/CLAUDE heads (CLAUDE 2.101.0) + the contained-stack notes;
the corpus manifest + the note; the DEPLOYMENT §13 ladder row + the
§4/§7 counts + the §4 verify comment; the API guide 3.38.0 + the
P104 addendum (the three endpoints' contracts); the retention
matrix's §1/§2b rows + the standing-gate entry; both posters (ds1:
the P104 history line + the 1679/34 stats; qw4: the 2640/P104
counter + the 104-sprint counter + the terminal's live count); the
sandbox skill's §3/§8 numbers; the `.env.example` zero-knob
re-verification (the sweep re-executed live).

The register forward: MFA (long-term), the DPO web console for the
breach log, the user-session/audit read surface, the live Docker
build proof (no daemon — re-registered), F-13.
