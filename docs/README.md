# docs/ — the LedgerSG documentation index

**P161 (audit 1's I-02, the second half).** The P159 sprint archived
the ~90 root artefacts to `docs/archive/` and gated the root census;
this index closes the finding's remaining half: it tells an auditor or
a new engineer which `docs/` file is **CURRENT** and where the
superseded history lives.

## The live contract (CURRENT)

| Document | Status | What it is |
|---|---|---|
| `DEPLOYMENT.md` | CURRENT | the deployment + operations runbook (§12 the boot gates, §13 the schema ladder, §16 the sprint history) |
| `API_CLI_Usage_Guide.md` | CURRENT | the API + CLI contract guide (version 3.96.0) |
| `CLAIMS_REGISTRY.md` | CURRENT | the claim→proof map (every public claim's pinned evidence) |
| `PDPA_RETENTION_MATRIX.md` | CURRENT | the PDPA retention/disclosure matrix (the H-03 reference) |
| `TOKEN_THEFT_RUNBOOK.md` | CURRENT | the token-theft response runbook |
| `Tailwind-V4-Validation-Report.md` | CURRENT | the TailwindCSS v4 validation doctrine (the mobile-nav verdicts) |
| `ADR-P154-myTax-submission-integration.md` | CURRENT | the accepted ADR: no myTax API integration; record-then-transcribe with the checklist |
| `ADR-P172-TTL-doctrine.md` | CURRENT | the accepted ADR: the 300 s step-up / 120 s challenge TTLs are reviewed domain rules, not knobs |
| `ledgersg-dev-sandbox-setup-and-configation_SKILL.md` | CURRENT | the dev-sandbox setup + configuration skill (the §8 gate matrix) |
| `how-to-git-push-using-ssh-wrapper_SKILL.md` | CURRENT | the SSH-wrapper push runbook |
| `Windows_Deployment_Guide.md` | CURRENT | the Windows-host deployment guide |
| `backend_service_start_guide.md` | CURRENT | the backend service start guide |
| `README.md` | CURRENT | this index |

## The per-sprint families (appended, never indexed one-by-one)

Three file families accumulate by CONVENTION, one record per sprint, and
are the corpus doctrine's own record:

- `session_<N>.md` — the session log for sprint N (the owner saves
  each sprint's record; the logs are appended, never edited);
- `REMEDIATION_PLAN_<date>_P<N>.md` — the validated remediation plan
  for sprint P<N> (the TDD spec for the sprint it names);
- `Independent_Code_Review_Audit_Report_<date>_<N>.md` — the dated
  independent code-review audit reports the cycles are GIVEN (the live
  register inputs: the `2026-12-09` trio, the `2026-12-11` pair; each
  cycle re-validates its pair finding-by-finding at the live tree).
  P179 generalised this family's gate pattern (the P161-era gate
  hardcoded the `2026-12-09` date and the owner's `2026-12-11` pair
  tripped it); the PRE-P161 pairs (2026-11-24, 12-03, 12-05 … 12-08)
  stay archived in `docs/archive/`.

## The superseded history

Everything else that ever accumulated here — the pre-P100 session
summaries (`P1xx_SESSION_*`), the historical remediation reports
(`REMEDIATION_2026-*`), the validation/status reports
(`Current_Project_Status*`, `Comprehensive_Validation_Report*`), the
prior audit pairs (2026-11-24, 12-03, 12-05 … 12-08), the one-off
design/prompt/analysis artefacts — lives in **`docs/archive/`**
(the P159 policy README there explains the archive's own rules).

The census gate `apps/backend/tests/security/test_docs_index_p161.py`
enforces this split: a NEW historical-class file at `docs/` top
level fails the suite with the archive-or-justify remedy.
