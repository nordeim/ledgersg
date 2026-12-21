# Session 558 — P276: the evidence lifecycle's completion (2026-12-21)

## The inputs and the scoping pass

The owner's brief centred on session_556/557 (the P275 BUILD-side wave, pushed at `1ca4a995` + the owner's session_557 re-upload). The environment survived intact (PG v1.2.91, Redis, venv); the baseline vitest read 1366/1366; the re-audit of the eight reports found NO new findings beyond the register — three register rows became actionable: the evidence endpoint's WEB affordance (the P275 register's #3), the timeliness dimensions (report 7's LSG27-M04), and the app-role pytest lane (report 8's role-disparity finding). The plan: `docs/REMEDIATION_PLAN_2026-12-20_P276.md`.

## The waves (TDD, RED-first; 15 backend + 6 web rows)

- **Wave A — the evidence web affordance:** the coverage dialog's DECLARED rows gain the inline Add-evidence disclosure (the IRAS reference + the optional submitted-at); absent on SUBMITTED (the one-shot doctrine's UI arm) and EXCLUDED rows; the typed refusals render inline. The api-client's `invoiceNowCoverageEvidence` member + the `useSubmitCoverageEvidence` hook (the P272 declaration's own refetch idiom).
- **Wave B — the timeliness dimensions:** the position read's computed status gains `LATE_SUBMITTED` (the civil-date past-deadline split — the `localdate` idiom, never the UTC `.date()` trap; the SGT-midnight boundary pinned) + `TIMING_UNKNOWN` (evidence without a timestamp). A disclosure vocabulary, never a gate. The dialog's chip map gains the amber/slate members.
- **Wave C — the app-role pytest lane:** `tests/security/test_app_role_lane_p276.py` — the two-connection convention (the OWNER seeds, `ledgersg_app` probes): the RLS-subject proof, the fence matrix sweep (4 families), the tenant window (opens exactly at the window; the second org stays invisible inside org A's window), the §15 grant boundaries. The module owns its committed-world cleanup (the P179 idiom — the SQL-first unmanaged models never flush; discovered the hard way via the UEN-collision on the second test).

## The finds along the way

- The `test_organisation` fixture's data COMMITS under `django_db(transaction=True)` but the unmanaged SQL-first models never flush — the module-owned cleanup (the P179 precedent) is mandatory, else the second test's own setup fails on the UEN uniqueness.
- The app_user INSERT is LEGAL for the serving role (the registration flow needs it) — the lane's c6 boundary re-aimed at the append-only audit trail (the real §15 line).
- The EvidenceUpgradeCell's first write carried a stray invalid prop (caught by tsc discipline, fixed before commit).

## The gates (the measured end-state)

pytest **4717** (4702 + 15; 0 failed 0 skipped — the clean final run; the first full run's 11 stragglers were the corpus-count family + one badge arithmetic slip, each fixed and re-verified: the P263 b3b + the P249 r1b in-step re-aims under the new vocabulary, the build's submitted_at stamp completion, the Generator/TYPE_CHECKING import discipline, and the badge 6175 recomputation) · vitest **1372** (166 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds the 3428 pin · schema HOLDS v1.2.91 (no rung — the status is read-computed) · census 48/157 · **the e2e:full canonical run 86/86 (7.5m — the 41st consecutive mobile-nav no-Tailwind-v4-bug proof)** · badge **6175**. The screenshot set: docs/screenshots/p276-{login,dashboard,reports,mobile-dashboard,mobile-nav-open}.png.

## The corpus re-pin

The manifest (backend 4717 · badge 6175 · the P276 note · session_558) · CHANGELOG 3.100.9 · AGENTS 3.100.9 + the count rows + Total Passing 6,175 · CLAUDE 2.183.0 · README badge + standing-gate + the count rows · TESTING.md · the backend README + BACKEND_STATUS · the PAD · the poster (12 surfaces) · both sandbox SKILLs · the hostinger SKILL · the docker runner's expect-lines (4717/1372/86) + the z-summary's P276 upstream row + session pointer · DEPLOYMENT's counts · the API guide's P276 Addendum.
