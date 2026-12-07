# P111 — Session 246 Final Report (pushed to main @ ab0aee54)

## What was delivered

**P111: The Prescribed-Periods + F7/F8 + IGDS Batch** (R1-M-08 — the audits' open statutory register), executed TDD RED-first (35 backend tests), pushed as 2 commits (`6586104d` feat + `ab0aee54` docs) via the SSH wrapper to `git@github.com:nordeim/ledgersg.git` (remote verified @ ab0aee54 == HEAD, working tree clean, operator key shredded).

### Statutory basis — verified from PRIMARY IRAS sources this session (fetched + text-extracted live)
- **F7** (iras.gov.sg "Correcting Errors Made in GST Return"): concession = net GST error ≤ **$3,000** AND other-box error ≤ **5% of Box 4**; Box 12 errors never qualify; **5-year** correction window; F7 due **14 days** after request.
- **F8** ("Cancelling GST Registration"): covers the registration to one day before cancellation; due **1 month** after the period end; output tax on retained assets whose input tax was claimed when OMV > **$10,000**; **30-day** application window.
- **Prescribed periods** ("GST Filing Due Dates"): special periods can start mid-month; changing periods requires a written IRAS request.
- **IGDS** (e-Tax Guide Appendix D): Boxes 18–21 are the IGDS section; the general filer's F5 "has fifteen boxes that you must fill".

### The sprint (schema v1.2.19 — 35 objects / 117 policies UNCHANGED)
1. **A** — `core.organisation.gst_prescribed_offset_months` (CHECK 0–11) + the offset arithmetic in `create_return_periods` (offset 11 = the Dec–Feb registrant class; MONTHLY stays calendar; due = month-end after period end).
2. **B** — `request_f7`: a FILED period gains a DRAFT F7 (due +14 days, idempotent); source figures NOT copied (fail-closed); `error_disclosure` block (thresholds, 5-year window, verdict) — disclosure only.
3. **C** — `create_f8_final`: the last-registration segment → gst_dereg_date, due +1 month, empty-segment reuse; `final_return_disclosure` ($10,000 assets rule) — disclosure only.
4. **D** — `igds_approved` (CHECK → gst_registered) + generate_f5's IGDS gate (non-IGDS orgs leave Boxes 18–21 blank) + IGDS-aware chk_box18_net/chk_box20_total + the serializer's `igds_section` flag.
5. **E** — the R2-M-02 parallel-approval proof: 4 concurrent approvals → unique contiguous legal numbers, journals balanced (GREEN on the unchanged tree, as predicted).
6. **F** — 5 in-step version pins → v1.2.19, the P99 IGDS branch, the §13 ladder row, corpus manifest 1860→1895 / badge 2861→2896 + six surfaces.

### Verification matrix (all green)
backend **1895 ×2** (45.51s/82.82s) · vitest **920/920** · tsc 0 · eslint 0 errors (1 pre-existing warning) · ruff 0 · mypy 682≤ratchet · **e2e:full 81/81** (5.1m) · **mobile-nav 17/17 — the 51st consecutive verdict: NO TailwindCSS v4 bug** · rls_smoke 13/13 · corpus 4/4 · Docker static gates 57/57 · env sweep zero drift · screenshots **1072–1079 pixel-verified**.

### Docs batch
P111 plan; README/AGENTS/CLAUDE heads (CLAUDE 2.108.0) + rows (Backend 1895, DB v1.2.19); DEPLOYMENT preamble + §13 ladder; API guide 3.45.0 + P111 addendum; both posters; sandbox skill §8; .env.example P111 entry (zero drift); worklog + session_246 log.

### Honest notes
- The e2e scratch GC had consumed the demo org mid-session (login 401) — restored via the §9 bootstrap + compactor before the captures.
- mypy moved 680 → 682 (within the ratchet).
- Environment layers survived this recycle; only processes needed restarting.

### Forward register (P112 candidates)
Live Docker build-and-boot proof · PINT-SG official artefacts + live AP round-trip (R1-M-06) · broad-except narrowing (44 unannotated sites) · L-06 hermetic posture · PAD/doc-corpus archival · repo-wide query budget (R2-L-02) · P109 apportionment residuals (direct-exempt leg, annual true-up, reg-33) · MFA (R2-M-03) · F7 annual consolidation · F8 straddling supplies.

Key artifacts: docs/REMEDIATION_PLAN_2026-12-07_P111.md · docs/session_246.md · worklog.md · docs/screenshots/1072-1079_session246.png · apps/backend/tests/{invariants/test_prescribed_periods_p111.py, gst/test_f7_f8_p111.py, invariants/test_parallel_approval_p111.py}
