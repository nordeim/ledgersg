# Changelog

The sprint-notes landing surface (audit 2's M-06: "move sprint
notes to CHANGELOG links"). Each entry links the plan + the
session log; the claim→proof map lives in
`docs/CLAIMS_REGISTRY.md`; the counts live in
`scripts/status_manifest.json`.

## [P118] — 2026-12-07 — The claims-registry drift gate + the CHANGELOG seed

- **The sprint (audit 2's M-06, the two safe legs):**
  `docs/CLAIMS_REGISTRY.md` — the machine-checked
  Complete-markers→proof map (10 compliance rows + 8 technical
  bullets + the status-headline claims, every proof path a live
  repo file) + this CHANGELOG (the sprint-notes landing surface)
  + the authoritative-sources precedence note (the registry's
  preamble: the live suites > the manifest > the registry > the
  audit reports > the plans; older docs are historical
  narrative).
- **The gate:** `apps/backend/tests/security/test_claims_registry_p118.py`
  (9 pins: the census — every README ✅ Complete row registered;
  every proof path exists; every named gate exists; the
  technical claims; the README link; the precedence note; the
  CHANGELOG contract).
- **The counts:** backend **1959** (1952 + 7… +9 pins) · web
  unit 920 · e2e 81 · **badge 2962** — schema v1.2.19
  unchanged; zero web-source changes; zero API changes.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P118.md](docs/REMEDIATION_PLAN_2026-12-07_P118.md)
  · the session log: [docs/session_260.md](docs/session_260.md)

## [P117] — 2026-12-07 — The token-theft runbook + the honest blast-radius mandate

- Audit 2's M-03 (the two executable doc legs):
  `docs/TOKEN_THEFT_RUNBOOK.md` (the triage table + the response
  ladder wired to the live P105 session-revocation endpoints +
  the detection surfaces + the tripwires) + the mandate reword
  (zero-JWT-exposure = zero exposure **at rest**; the honest
  ≤15-minute in-memory window vs the 7-day revocable refresh
  session stated at the claim sites). The 9-pin doc-truth suite;
  the endpoints live-verified.
- **The counts:** backend 1952 · web unit 920 · e2e 81 · badge
  2953 — schema v1.2.19 unchanged.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P117.md](docs/REMEDIATION_PLAN_2026-12-07_P117.md)
  · the session log: [docs/session_258.md](docs/session_258.md)

## [P116] — 2026-12-07 — The CI test-evidence artifact

- Audit 2's M-07 (the logs-attached leg): both CI test jobs now
  emit `--junitxml` + the teed console log under
  `set -o pipefail`, uploaded as `backend-test-report` /
  `frontend-test-report` with `if: always()`; the 8-pin gate
  suite pins the artifact shape + the zero-`continue-on-error`
  posture (the vacuous-PASS drift-breaker).
- **The counts:** backend 1943 · web unit 920 · e2e 81 · badge
  2944.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P116.md](docs/REMEDIATION_PLAN_2026-12-07_P116.md)

## [P115] — 2026-12-07 — The hermetic test posture

- Audit 2's L-06: every test helper spawns via `sys.executable`
  (the five `.venv/bin/python` spawn expressions replaced — any
  venv name / system / container Python works);
  `docs/TESTING.md`'s prerequisites truth-up; the doc-truth +
  drift-breaker pin suite.
- **The counts:** backend 1935 · web unit 920 · e2e 81.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P115.md](docs/REMEDIATION_PLAN_2026-12-07_P115.md)

## [P114] — 2026-12-07 — The PDPA erasure fail-closed gate

- Audit 2's M-04: `POST contacts/{id}/erase/` gains
  `mode=delete` — fail-closed (409 naming the blocking documents
  + the retention-until date derived from the matrix's own
  5-years-after-year-of-transaction rule); the
  anonymise-in-place default unchanged.
- **The counts:** backend 1926 · web unit 920 · e2e 81.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P114.md](docs/REMEDIATION_PLAN_2026-12-07_P114.md)

## [P113] — 2026-12-07 — The repo-wide query budget

- Audit 2's L-02: the top-10 org-scoped list endpoints each
  pinned to an absolute SELECT budget on a fixed substrate,
  SHRINK-ONLY (+1 headroom); the maiden measurement caught a
  live N+1 (accounts/ per-account child-existence SELECT — fixed
  by the correlated-EXISTS annotation).
- **The counts:** backend 1913 · web unit 920 · e2e 81.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P113.md](docs/REMEDIATION_PLAN_2026-12-07_P113.md)

## [P112] — 2026-12-07 — The typed-handler narrowing batch

- Audit 2's M-01: the auth error-text leak fixed (the refresh
  path's catches narrowed to `TokenError` with a fixed client
  message); the 44 unannotated broad excepts treated
  (typed/annotated); the tree-wide zero-unannotated gate.
- **The counts:** backend 1904 · web unit 920 · e2e 81.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P112.md](docs/REMEDIATION_PLAN_2026-12-07_P112.md)

## [P111] — 2026-12-07 — The prescribed-periods + F7/F8 + IGDS batch

- Audit 1's M-08: schema v1.2.19 — `gst_prescribed_offset_months`
  + `igds_approved` on `core.organisation`; the IGDS-aware Box
  18-21 CHECKs; the F7 request path (the concession thresholds +
  the 14-day window); the F8 final-return path (the
  last-registration segment + the $10,000 rule); the R2-M-02
  parallel-approval proof.
- **The counts:** backend 1895 · web unit 920 · e2e 81.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P111.md](docs/REMEDIATION_PLAN_2026-12-07_P111.md)

## [P110] — 2026-12-07 — The contained-stack reliability batch

- Schema v1.2.18: the P107 upgrade block's pdpa ALTER pair
  to_regclass-guarded (the fresh-Docker-volume boot abort,
  reproduced live); the live ON_ERROR_STOP fresh-boot gate; the
  compose marker-gated db healthcheck; the orchestrator v2.6.0
  (the TTY-agnostic exec seam — the AI-agent contract).
- **The counts:** backend 1881 · web unit 920 · e2e 81.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P110.md](docs/REMEDIATION_PLAN_2026-12-07_P110.md)

---

*Earlier sprints (P0-P109): the per-sprint narrative lives in
the `docs/REMEDIATION_PLAN_*` / `docs/REMEDIATION_*` series and
the session logs — historical narrative per the precedence note
in `docs/CLAIMS_REGISTRY.md`; the headline chain is in the
README's milestones table.*
