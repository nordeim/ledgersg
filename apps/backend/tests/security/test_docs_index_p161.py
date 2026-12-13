"""P161 / Leg C (audit 1's I-02, the SECOND half) — the docs/ index
+ the historical sweep.

P159 archived the ~90 ROOT artefacts (the first half, gated by
``test_root_artefact_census_p159.py``). The ``docs/`` tree itself
still buries the live contract: hundreds of pre-P100 historical
reports (session summaries, remediation reports, validation reports,
prior audit pairs) with nothing telling an auditor which doc is
CURRENT DOCTRINE.

THE CONTRACT (the audit's "docs-index with status (current/
superseded) and archiving pre-P100 sprint notes"):

- ``docs/README.md`` EXISTS and carries the live-contract index —
  one row per LIVE doc, each with a one-line status;
- the historical class is MOVED to ``docs/archive/`` (the same
  history-preserving ``git mv`` convention P159 used for the root);
- the census: ``docs/*.md`` at the TOP LEVEL carries exactly the
  live contract set + the corpus doctrine's session/plan/audit
  records; a NEW file matching a HISTORICAL class at top level
  FAILS this gate (the archive-or-justify remedy, the P159 gate's
  own shape).
"""

from __future__ import annotations

import re
from pathlib import Path

DOCS = Path(__file__).resolve().parents[4] / "docs"
README = DOCS / "README.md"

# the LIVE contract set (the index's own rows — the docs the corpus
# doctrine reads as current; the session/plan/audit families are
# appended per sprint and indexed by CONVENTION, never one-by-one)
LIVE_DOCS = {
    "DEPLOYMENT.md",
    "API_CLI_Usage_Guide.md",
    "CLAIMS_REGISTRY.md",
    "PDPA_RETENTION_MATRIX.md",
    "TOKEN_THEFT_RUNBOOK.md",
    "Tailwind-V4-Validation-Report.md",
    "ADR-P154-myTax-submission-integration.md",
    "ADR-P172-TTL-doctrine.md",
    "ledgersg-dev-sandbox-setup-and-configation_SKILL.md",
    "how-to-git-push-using-ssh-wrapper_SKILL.md",
    "Windows_Deployment_Guide.md",
    "backend_service_start_guide.md",
    "README.md",  # the index itself
}

# the appended-per-sprint families (the corpus doctrine keeps them;
# the index's session section names the convention)
FAMILY_PATTERNS = (
    re.compile(r"^session_\d+\.md$"),
    re.compile(r"^REMEDIATION_PLAN_\d{4}-\d{2}-\d{2}_P\d+\.md$"),
    # P179: the AUDIT family is appended per sprint exactly like the
    # session/plan families (this module's own docstring wording) —
    # the dated independent code-review reports are the live register
    # inputs each cycle reads. P161 hardcoded the 2026-12-09 trio;
    # the owner's 2026-12-11 pair tripped the historical census at the
    # P179 base (the cycle's live find, confirmed by execution). The
    # dated family now generalises: every pair a cycle was GIVEN stays
    # at top level as that cycle's record; the PRE-P161 pairs remain
    # in docs/archive/ where the P161 sweep moved them.
    re.compile(r"^Independent_Code_Review_Audit_Report_\d{4}-\d{2}-\d{2}_\d\.md$"),
)

# the HISTORICAL class (the archive-or-justify census): the report
# families that predate the P100 corpus discipline + the one-off
# analysis artefacts
HISTORICAL_PATTERNS = (
    re.compile(r"^P1\d\d_SESSION_\d+_SUMMARY\.md$"),
    re.compile(r"^REMEDIATION_2026-1[12].*\.md$"),
    re.compile(r"^REMEDIATION_2026-12-0[0-8].*\.md$"),
    re.compile(r"^Current_Project_Status"),
    re.compile(r"^Comprehensive_Validation_Report"),
    re.compile(r"^(BACKEND|FRONTEND)_TEST_REPORT\.md$"),
    re.compile(r"^GAP_"),
    re.compile(r"^Code_Review_Audit_2026-11-24"),
    re.compile(r"^AUDIT_REPORT_LEDGERSG_2026-12-03"),
    # P179: the Independent_Code_Review_Audit_Report historical pattern
    # (2026-1[12]-(?!12-09)) was REMOVED — the dated audit family moved
    # to FAMILY_PATTERNS (the per-sprint corpus family); the pre-P161
    # pairs stay in docs/archive/ untouched by this census.
    re.compile(r"^(VALIDATION|STATUS|MODEL_ALIGNMENT|DATABASE|SCHEMA|DOCUMENT)"),
    re.compile(r"^(MILESTONE|GREEN_PHASE|VALIDATED)"),
    re.compile(r"^(design|prompt|plan_|status|docs_updated|coding_agent)"),
    re.compile(r"^(code_review|fix_|runtime_error|sample_|schema_model)"),
    re.compile(r"^(GEMINI|TAILWIND_V4_0|nextjs-tailwind|backend_milestone|frontend_milestone|ledgersg-audit-report|dev_docker_container_setup)"),
    re.compile(
        r"^(API_VALIDATION|BANKING_INTEGRATION|CHANGELOG_2026|COMPREHENSIVE"
        r"|Code_Document_Review|DOCKER_FIX|FRONTEND_STARTUP"
        r"|Documents_Validation)"
    ),
    re.compile(r"^PHASE"),
    re.compile(r"^Plan_README"),
    re.compile(r"^README_"),
    re.compile(r"^README_v"),
    re.compile(r"^REMEDIATION_PLAN_2026-11-21\.md$"),
    re.compile(r"^REMEDIATION_PLAN_2026-11-27_P22B_not_applied\.md$"),
    re.compile(r"^TRANSACTION_LIST_TEST_FIXES"),
    re.compile(r"^Validated_Understanding"),
    re.compile(r"^database[-_]schema[-_]design"),
    re.compile(r"^database[-_]schema[-_]design[-_]review"),
    re.compile(r"^database_validation_report"),
    re.compile(r"^deploy_pg\.md$"),
    re.compile(r"^session_273_narrative\.md$"),
)


class TestDocsIndexP161:
    def test_the_index_exists_and_names_the_live_contract(self) -> None:
        """RED at base: no docs/README.md exists."""
        assert README.exists(), (
            "docs/README.md — the live-docs index (audit 1's I-02: "
            "'a docs-index with status (current/superseded)') — is "
            "the deliverable of this leg"
        )
        text = README.read_text(encoding="utf-8")
        for doc in sorted(LIVE_DOCS - {"README.md"}):
            assert doc in text, (
                f"the index names {doc} (one row per live-contract doc)"
            )
        assert "docs/archive/" in text, (
            "the index points at the archive (the superseded home)"
        )
        assert "CURRENT" in text, "the status column carries CURRENT"
        assert "session_" in text and "REMEDIATION_PLAN_" in text, (
            "the index's convention section names the per-sprint families"
        )

    def test_no_historical_class_at_docs_top_level(self) -> None:
        """The census: the historical class lives in docs/archive/."""
        historical = []
        for entry in sorted(DOCS.glob("*.md")):
            name = entry.name
            if name in LIVE_DOCS:
                continue
            if any(p.match(name) for p in FAMILY_PATTERNS):
                continue
            if any(p.match(name) for p in HISTORICAL_PATTERNS):
                historical.append(name)
        assert historical == [], (
            "historical-class docs at docs/ top level — git mv them to "
            "docs/archive/ (the P159 convention) or extend "
            "LIVE_DOCS/FAMILY_PATTERNS with the justification: "
            f"{historical}"
        )

    def test_the_archive_receives_the_sweep(self) -> None:
        """The moved class is IN the archive (the history-preserving
        git mv — the files exist under docs/archive/)."""
        archive = DOCS / "archive"
        moved = archive / "Current_Project_Status.md"
        assert moved.exists(), (
            "the archive carries the swept historical class (e.g. "
            "Current_Project_Status.md — the git mv preserves history)"
        )
