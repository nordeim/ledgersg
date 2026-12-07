# Session 265 — P123: the tax-code catalogue (audit 1's M-01)

**The task:** the standing template — refresh (pulled `191cd64c`: the
session_265 log + the P122 summary), review the core docs + the session
logs + the P122 plan + the worklog, confirm the stack (the workspace
SURVIVED with its processes — the twelfth consecutive session),
reproduce the baselines, re-validate the audits against the v1.2.23
tree, write + execute the P123 plan (TDD RED-first), the screenshots,
the docs batch, the commit + the push.

**The baselines (reproduced before any change):** backend 2031 (run 1,
60.95s) · tsc 0 · mobile-nav **17/17 — the SEVENTY-SECOND consecutive
verdict: NO TailwindCSS v4 bug**.

**The sprint (TDD RED-first, +28 backend tests → 2059):** audit 1's
M-01 — "Tax-code catalogue: gaps and two sources of truth." All four
fix legs, schema **v1.2.24** (seed DML only — 35/117 unchanged): (1)
the SQL seed is the **single source** — the service's module-level
IRAS_TAX_CODES constant is retired; `get_system_tax_codes()` reads the
live current-band system rows, and the reserved-code guard, the
org-creation seed and the IRAS-info accessor all read it (the guard
now covers EVERY system code — an org can no longer create a custom
RS / TX-RE that shadows the system row); (2) the seed INSERTs set
is_gst_charged + name EXPLICITLY — the audit's ES mismatch was one
symptom of a systemic blind `DEFAULT TRUE` that landed on **every**
system row (the `?is_gst_charged=false` API filter returned nothing;
name was NULL everywhere) — plus the idempotent per-code correction
UPDATE for existing hosts; (3) IM joins the system catalogue; (4) DS /
ES33 / ESN33 / ME join as **vendor-verified** additions (NetSuite's
Singapore GST implementation of the IRAS list; **NG is NOT added** — it
does not exist in the sourced catalogue, the audit's own "Assumed
pending confirmation" caveat). The parity gate pins the literal
18-code catalogue spec (flags, F5 boxes, names) against the live DB.

**The environment lessons (now in the sandbox skill):** the schema is
a full DROP-AND-RECREATE — the dev-DB re-run wiped the demo substrate
(the mobile-nav probe timed out on the demo login until the substrate
bootstrap + compactor re-ran); and never pipe a schema load through
`head` — SIGPIPE killed psql mid-file leaving a plausible partial
state.

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **2059 ×2** (49.38s / 79.92s) |
| Web vitest | **920/920** (clean first run) |
| e2e:full (the runner) | **81/81 ×2 — both first-run clean** |
| Mobile-nav probe | **17/17 — the 73rd consecutive verdict: NO TailwindCSS v4 bug** |
| rls_smoke (`ledgersg_app`) | **13/13** |
| Corpus gate / Docker static gates | 4/4 (manifest 2059 / badge **3060**) / 14/14 |
| tsc / eslint / ruff / mypy | 0 / clean / **0 tree-wide** / 684≤823 (**the sprint removed 11 findings**) |
| DB schema | **v1.2.24** (35/117 unchanged — seed DML only) |
| Screenshots | **1224-1231 pixel-verified** |

**The docs batch:** the P123 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P123.md`); CHANGELOG.md; the
manifest + the six surfaces; the README row (v0.8.8) + the badge + the
AGENTS/CLAUDE heads (CLAUDE 2.120.0); DEPLOYMENT (the P123 revision
preamble + the §13 v1.2.24 rung); the API guide 3.57.0; both posters;
the sandbox skill's §8 numbers + the two new lessons (the schema-load
wipe + the SIGPIPE trap); the .env.example P123 re-verification entry;
the worklog entry + this log.

**The forward register (P124 candidates):** the F5-panel UI note for
the fallback count · the fallback-row exclusion/gating legs · H-03
MFA/TOTP + step-up · M-02 the BDR disclosure decision · M-03 the
audit-coverage extension · M-04 the superadmin central helper · the
stamp-before-status reorder · the M-06/L-06 doc archival · H-05 the
changed_fields window disclosure · audit-2 M-04/M-05/M-07 · F-13 ·
the IRAS primary-source re-verification · the live Docker build proof
· the live InvoiceNow AP round-trip · IRAS API filing.
