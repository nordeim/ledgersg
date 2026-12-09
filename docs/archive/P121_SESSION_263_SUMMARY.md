# Session 263 — P121: the period-lock DB trigger (audit 2's H-04, the registered P15 hardening item)

**The task:** the standing template — refresh (pulled `baea4fea`: the
session_263 log + the P120 summary), review the core docs + the session
logs + the P120 plan + the worklog, confirm the stack (the workspace
SURVIVED with its processes — the tenth consecutive session), reproduce
the baselines, re-validate the audits against the v1.2.21 tree, write +
execute the P121 plan (TDD RED-first), the screenshots, the docs batch,
the commit + the push.

**The baselines (reproduced before any change):** backend 2009 (run 1,
59.37s) · tsc 0 · mobile-nav **17/17 — the SIXTY-EIGHTH consecutive
verdict: NO TailwindCSS v4 bug**.

**The sprint (TDD RED-first, +10 backend tests → 2019):** audit 2's
H-04 — "The GST period lock is application code, not a database
trigger — any writer that skips the guard can back-post into a filed
period." The fix (the audit's own wording: "a BEFORE INSERT/UPDATE
trigger + privileged override and a RED-first direct-ORM back-post
test"): schema **v1.2.22** — the new §11f: `core.enforce_gst_period_lock()`
(a BEFORE trigger function with the §11e privileged-bypass GUC seam —
`ledgersg.period_lock_override='on'`, a session setting the application
layer never sets) + two trigger attachments — BEFORE INSERT OR UPDATE
on `journal.line` (every posting fact) and BEFORE INSERT OR UPDATE OF
`entry_date, org_id` on `journal.entry` (the earliest refusal, no
orphan headers, and the re-basing path). A FILED/AMENDED `gst.return`
covering the posting date refuses the write at the DB level
(`check_violation`) — the filed F5's statutory figures keep matching
its ledger basis. The direct-ORM back-post RED test failed first (the
audit's exact threat model — a shell-grade writer succeeds today);
the three guarded service paths still raise their typed 409 BEFORE any
write (the trigger is the backstop, not the replacement); the
amendment flow posts nothing inside the lock (no override needed).

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **2019 ×2** (51.18s / 79.24s) |
| Web vitest | **920/920** (zero web-source change) |
| e2e:full (the runner) | **81/81 ×2 — both first-run clean** (the trigger bites no legitimate flow) |
| Mobile-nav probe | **17/17 — the 69th consecutive verdict: NO TailwindCSS v4 bug** |
| rls_smoke (`ledgersg_app`) | **13/13** |
| Corpus gate / Docker static gates | 4/4 (manifest 2019 / badge **3020**) / 14/14 |
| tsc / eslint / ruff / mypy | 0 / 0 errors / **0 tree-wide** / 695≤823 |
| DB schema | **v1.2.22** (35/117 unchanged — one function + two triggers) |
| Screenshots | **1208-1215 pixel-verified** |

**The docs batch:** the P121 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P121.md`); CHANGELOG.md; the
manifest + the six surfaces; the README row (v0.8.6) + the badge + the
AGENTS/CLAUDE heads (CLAUDE 2.118.0); DEPLOYMENT (the P121 revision
preamble + the §13 v1.2.22 rung); the API guide 3.55.0; both posters;
the sandbox skill's §8 numbers; the .env.example P121 re-verification
entry; the worklog entry + this log.

**The forward register (P122 candidates):** the F5-panel UI note for
the fallback count · the fallback-row exclusion/gating legs (data
remediation) · H-03 MFA/TOTP + step-up · M-01 the tax-code catalogue
parity · M-03 the audit-coverage extension · M-04 the superadmin
central helper · M-05 the role-password hardening · the
stamp-before-status reorder (the §11e full-freeze enabler) · the
M-06/L-06 doc archival · H-05 the changed_fields window disclosure ·
audit-2 M-04/M-05/M-07 · F-13 · the live Docker build proof · the live
InvoiceNow AP round-trip · IRAS API filing.
