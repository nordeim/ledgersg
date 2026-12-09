# Session 269 — P127: the changed_fields window disclosure (audit 2's H-05)

**The task:** the standing template — refresh (pulled `a9565f8a`: the
session_269 log + the P126 summary), review the core docs + the
session logs + the P126 plan + the worklog, confirm the stack (the
workspace SURVIVED with its processes — the sixteenth consecutive
session), reproduce the baselines, re-validate the audits against the
P126 tree, write + execute the P127 plan (TDD RED-first), the
screenshots, the docs batch, the commit + the push.

**The baselines (reproduced before any change):** backend 2085 (run 1,
61.56s) · tsc 0 · mobile-nav **17/17 — the EIGHTIETH consecutive
verdict: NO TailwindCSS v4 bug**.

**The sprint (TDD RED-first, +7 backend tests → 2092; +2 web tests →
924; NO schema change — the app-level fix, the schema stays v1.2.26):**
audit 2's H-05 — the register's last single-sprint P1: "246 historical
audit rows permanently lack field-level deltas … Fix by disclosing the
window in docs + UI banner and gating new rows" (PDPA
access/correction, IRAS 5-year records). The remedy is DISCLOSURE, not
data surgery: the host-level `AUDIT_CHANGED_FIELDS_FROM` setting (an
ISO-8601 cutoff, blank = full coverage) pins the P105/P106 deployment
boundary; `GET /api/v1/{org}/audit-log/` carries
`field_level_deltas_from` in BOTH envelope shapes (the paginated one
rides `page_envelope`'s P26 additive `extra` hook — no other endpoint
changes; the CSV export stays byte-identical); the settings
Audit-trail card renders the disclosure banner when the cutoff is
non-null; the gating pins seal P106's NOT-NULL posture ("gating new
rows"). Verified LIVE end-to-end (the banner screenshot:
"Events before 2026-12-06 do not include field-level change details —
change tracking shipped later, and the earlier rows were backfilled as
empty.").

**The live lesson (the dev host-split cookie quirk):** the banner's
one-off capture initially timed out on a full `page.goto` after login —
root-caused live: the page at `127.0.0.1:3000` calls the API at
`localhost:8000` (the web `.env.local`) — a CROSS-SITE pair, so
Chromium drops the `SameSite=Lax` refresh cookie (the backend DOES set
it; `ctx.cookies()` is empty). The SPA survives on the in-memory
access token + client-side navigation — why every existing script uses
link clicks, never a full reload. The capture now navigates
client-side; the host-split alignment is REGISTERED FORWARD (the dev
`.env.local`'s API host vs the page host; the e2e + unit suites are
unaffected).

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **2092 ×2** (2085 + 7 new) |
| Web vitest / tsc / eslint | **924/924** (+2) / 0 / clean |
| e2e:full (the runner) | **81/81 ×2 — both first-run clean** |
| Mobile-nav probe | **17/17 — the 81st consecutive verdict: NO TailwindCSS v4 bug** |
| rls_smoke (`ledgersg_app`) | **13/13** |
| Corpus gate / Docker static gates / doc-truth gates | green (badge **3097**) / 14/14 / 27/27 |
| ruff / mypy | **0 tree-wide** / 684≤823 (unchanged) |
| DB schema | **v1.2.26 (unchanged — the app-level fix)** |
| Env sweep | zero drift (the new variable in BOTH templates) |
| Screenshots | **1256-1263 + the banner shot 1264 — all pixel-verified** |

**The docs batch:** the P127 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P127.md`); CHANGELOG.md; the
manifest + the surfaces (the README badge/suites/Backend row v0.9.1 /
the architecture / DEPLOYMENT); the AGENTS/CLAUDE heads (CLAUDE
2.124.0, incl. the deep Frontend row); DEPLOYMENT (the P127 revision
preamble + the host-setting guide); the API guide 3.61.0; both
posters; the sandbox skill's §8 numbers; the root + backend
`.env.example` entries; the worklog entry + this log.

**The forward register (P128 candidates):** H-03 MFA/TOTP + step-up ·
M-02 the BDR disclosure decision · M-04 the superadmin central helper
· the dev host-split cookie alignment (the new observation) · the
stamp-before-status reorder · the M-06/L-06 doc archival · audit-2
M-01/M-04/M-05/M-07 · F-13 · the IRAS primary-source re-verification ·
the live Docker build proof · the live InvoiceNow AP round-trip · IRAS
API filing.
