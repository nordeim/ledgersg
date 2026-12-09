#!/usr/bin/env python3
"""P161 / Leg C — the docs/ historical sweep (audit 1's I-02 second
half). git mv the historical-class files from docs/ top level to
docs/archive/ (the P159 history-preserving convention). DRY RUN by
default; --apply executes."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/z/my-project/ledgersg")
DOCS = REPO / "docs"
ARCHIVE = DOCS / "archive"

# the LIVE contract set (mirrors test_docs_index_p161.py)
LIVE_DOCS = {
    "DEPLOYMENT.md",
    "API_CLI_Usage_Guide.md",
    "CLAIMS_REGISTRY.md",
    "PDPA_RETENTION_MATRIX.md",
    "TOKEN_THEFT_RUNBOOK.md",
    "Tailwind-V4-Validation-Report.md",
    "ADR-P154-myTax-submission-integration.md",
    "ledgersg-dev-sandbox-setup-and-configation_SKILL.md",
    "how-to-git-push-using-ssh-wrapper_SKILL.md",
    "Windows_Deployment_Guide.md",
    "backend_service_start_guide.md",
    "README.md",
}

FAMILY_PATTERNS = (
    re.compile(r"^session_\d+\.md$"),
    re.compile(r"^REMEDIATION_PLAN_\d{4}-\d{2}-\d{2}_P\d+\.md$"),
    re.compile(r"^Independent_Code_Review_Audit_Report_2026-12-09_\d\.md$"),
)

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
    re.compile(r"^Independent_Code_Review_Audit_Report_2026-1[12]-(?!12-09)"),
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


def classify(name: str) -> str:
    if name in LIVE_DOCS:
        return "live"
    if any(p.match(name) for p in FAMILY_PATTERNS):
        return "family"
    if any(p.match(name) for p in HISTORICAL_PATTERNS):
        return "historical"
    return "UNCLASSIFIED"


def main() -> int:
    apply = "--apply" in sys.argv
    moves = []
    unclassified = []
    for entry in sorted(DOCS.glob("*.md")):
        kind = classify(entry.name)
        if kind == "historical":
            moves.append(entry)
        elif kind == "UNCLASSIFIED":
            unclassified.append(entry.name)

    print(f"historical (to move): {len(moves)}")
    print(f"unclassified (NEEDS A DECISION — NOT MOVED): {len(unclassified)}")
    for name in unclassified:
        print(f"  UNCLASSIFIED: {name}")

    if unclassified:
        print("\nREFUSING to apply: classify every file first "
              "(extend LIVE_DOCS / FAMILY_PATTERNS / HISTORICAL_"
              "PATTERNS in BOTH this script and the p161 test).")
        return 1

    if not apply:
        print("\nDRY RUN — re-run with --apply")
        return 0

    ARCHIVE.mkdir(exist_ok=True)
    for entry in moves:
        target = ARCHIVE / entry.name
        if target.exists():
            print(f"  SKIP (already archived): {entry.name}")
            continue
        subprocess.run(
            ["git", "-C", str(REPO), "mv", str(entry), str(target)],
            check=True,
        )
    print(f"moved {len(moves)} files to docs/archive/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
