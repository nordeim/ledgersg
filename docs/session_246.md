# Session 246 — P111: the prescribed-periods + F7/F8 + IGDS batch

**The task:** the standing template — refresh (pulled `e64953af`:
P110 complete + the session-245 log), review the core docs + the
session logs 244/245 + the P110 plan + the worklog, restart the
stack (the workspace SURVIVED this recycle — PG/Redis/venv/npm all
present, only the processes down), reproduce the baselines, audit
with the repo skills, the mobile-nav check, review the two
2026-12-06 audit reports against the codebase, create + validate +
execute a remediation plan (TDD), the screenshots, the docs batch,
the worklog, the commit + the push.

**The statutory basis (re-verified against the PRIMARY IRAS sources,
fetched + text-extracted live this session):** the F7 page (the
$3,000 net-error + 5%-of-Box-4 concession; the 5-year window; the
14-day issue window; Box 12 never qualifies), the F8 page (the F8
covers the registration to one day before cancellation; due 1 month
after the period end; the $10,000 assets-on-hand rule; the 30-day
application window), the due-dates page (special periods mid-month;
changing periods needs the written IRAS request), the IGDS e-Tax
Guide's Appendix D (Boxes 18-21 = the IGDS section; the general
filer's F5 has fifteen boxes).

**The sprint (P111 — schema v1.2.19, TDD RED-first, 35 backend
tests):** A — gst_prescribed_offset_months + the offset arithmetic
(the Dec–Feb class modelled); B — request_f7 + the error_disclosure
block (fail-closed: no source-figure copying); C — create_f8_final +
the final_return_disclosure block; D — igds_approved + the IGDS gate
in generate_f5 + the IGDS-aware box18/20 CHECKs + the serializer's
igds_section flag; E — the R2-M-02 parallel-approval proof (GREEN on
the unchanged tree, as the P96 doctrine predicted); F — the pins +
the corpus surfaces (1860 → 1895, badge 2861 → 2896).

**The honest recount:** (1) my first offset draft carried dead
branches — the clean absolute-month arithmetic replaced it (offset
11 = the Dec–Feb class, offset 1 = Feb-anchored; the original
"offset 3 → April" expectation was arithmetically wrong — 3 ≡ 0 mod
3 IS the calendar anchor). (2) The IGDS suppression initially
violated chk_box18_net — the CHECK itself needed the IGDS-aware
shape (the derived identity OR the all-zero blank). (3) The e2e
runs' scratch GC had consumed the demo org (login 401, the mobile-nav
probe timing out) — the §9 bootstrap + the compactor restored the
canonical state before the captures. (4) mypy moved 680 → 682
(within the ratchet; the F7/F8 service methods' annotations).

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **1895 ×2** (45.51s / 82.82s) |
| Web vitest | **920/920** (113 files; zero web-source changes) |
| e2e:full | **81/81** (5.1m, zero flakes) |
| Mobile-nav probe | **17/17 — the 51st consecutive verdict: NO TailwindCSS v4 bug** (re-verified post-substrate-reset) |
| rls_smoke (`ledgersg_app`) | 13/13 |
| Corpus / Docker static / schema drift | 4/4 · 57/57 · green |
| DB schema | v1.2.19 header; **35 objects / 117 policies UNCHANGED**; the P110 live ON_ERROR_STOP gate still green |
| tsc / eslint / ruff / mypy / env sweep | 0 / 0 errors (1 pre-existing warning) / 0 / 682≤ratchet / zero drift |
| Screenshots | **1072-1079 pixel-verified** |

**The docs batch:** the P111 plan (`docs/REMEDIATION_PLAN_2026-12-07_P111.md`);
the manifest + the six surfaces; the README/AGENTS/CLAUDE heads +
rows; the DEPLOYMENT preamble + the §13 ladder row; the API guide
3.45.0 + the P111 addendum; both posters; the sandbox skill's §8
numbers; the .env.example P111 re-verification entry; the worklog
entry above.

**The forward register (P112 candidates):** the live Docker
build-and-boot proof · the PINT-SG official artefact vendoring + the
live AP round-trip (R1-M-06) · the broad-except narrowing batch (44
unannotated sites) · L-06 hermetic posture · the PAD/doc-corpus
archival refactor · the repo-wide query budget (R2-L-02) · the
directly-exempt attribution leg + the annual true-up + the reg-33
numerator rules (the P109 residuals) · MFA (R2-M-03) · the F7's
annual-consolidation mode · the F8's straddling-supplies computation.
