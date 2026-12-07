# Session 273 / P130 — the PDPA hard-erase payments pre-check + the tax-point filed-period typed warning + the rate-limit proxy fail-closed

Continuing the standing sprint — **session 273 / P130**. The sandbox
survived the recycle (PG 17 data + the redis binary + the venv +
node_modules + chromium; the servers were already up); the git pull
brought the user's session-log commits (`7939c157`: session_273 [the
P129 conversation's transcript] + session_273_narrative + the
P129_SESSION_272_SUMMARY + prompt-to-review-4).

**The environment legs verified:** PG 17 accepting connections with
both databases (the app schema intact across its seven schemas; the
canonical substrate proven by the demo login 200), Redis on :6379,
the backend :8000, the web :3000.

**The baselines reproduced before any change:** pytest 2112 · vitest
930/930 · tsc 0 · eslint 0/0 · mobile-nav 17/17 (the 86th verdict)
· mypy 684≤823 · env sweep zero drift.

**The sprint executed the P129 forward register's first two legs plus
the audit-2 rider (TDD RED-first):**

- **F-04 (audit 1, Medium)** — the payments pre-check in the PDPA
  hard-erase gate: the unallocated-deposit row reproduced the audit's
  exact evidence live (the `RestrictedError` → the opaque 500); the
  GREEN is the typed 409 with `blocked_reason="payments"` + the
  payment count/dates + the same 5-year derivation from the earliest
  payment, BEFORE the atomic delete. The stale "journal entries
  SET_NULL" comment corrected. +5 tests.
- **F-01 (audit 1, Medium)** — the filed-period crossing's typed
  warning: the allocate response carries the additive `warnings`
  array, the audit row lands on the whitelisted payment entity, and
  the web fires the warning toast (the logging-only era closed; the
  move itself never blocked — the P108 doctrine pinned). +7 backend
  tests + 2 vitest.
- **M-04 (audit 2, Medium)** — the rate-limit proxy fail-closed: the
  `TRUSTED_PROXIES` per-request trust gate (the chain honoured ONLY
  when REMOTE_ADDR is in the list) + the production boot check
  refusing the meta key with an empty list + the spoofed-XFF rows.
  The P101 resolver tests updated to the gated contract. +10 tests.
- **The Docker review round:** the four deployment files re-reviewed
  against the P93–P129 posture — intact (the colour codes
  byte-verified; 58/58 static gates; no new defect).

**The verification matrix (all green):** backend **2134 ×2** ·
vitest **932/932** · tsc 0 · eslint 0/0 · ruff 0 · mypy ratchet
**682≤823 (SHRUNK from 684 — the typed error class retired the
untyped-call errors at the source)** · e2e:full **81/81 ×2** ·
rls_smoke **13/13 as `ledgersg_app`** · corpus gate green (badge
**3147**) · the Docker static gates 58/58 · the doc-truth gates
green (re-run after the doc batch) · env sweep zero drift (the ONE
deliberate new key: `TRUSTED_PROXIES`) · mobile-nav **17/17 — the
EIGHTY-SIXTH consecutive verdict: NO TailwindCSS v4 bug** (re-proven
POST-change) · screenshots pixel-verified.

**The docs batch:** the P130 plan · CHANGELOG · the manifest + the
corpus surfaces (incl. the README Frontend Unit row's stale 924 cell
re-bumped to 932) · the AGENTS/CLAUDE heads (CLAUDE 2.127.0) ·
DEPLOYMENT (the P130 preamble + the TRUSTED_PROXIES requirement in
the reverse-proxy section) · the API guide 3.64.0 (the erase 409's
payments reason + the allocate warnings key) · both posters · the
Docker review-round note in README/AGENTS/CLAUDE · the worklog + this
session_273 log.

**The forward register (P131 candidates):** audit 1's F-06 (the
historical rate bands, schema v1.2.27) · audit 2's M-03 · M-01's
ladder · M-06 · M-07 · M-02 · F-01's option (2) (the blocking
semantics) · F-05 · F-08 · F-09 · I-01's remainder · I-03 · the dev
host-split cookie alignment · H-01's live half · the long-term H-02
MFA register.
