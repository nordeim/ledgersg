"""P91 schema-doc-truth gates — the schema-count surfaces can no longer drift.

The P89 sprint added the §20 block (v1.2.5) and updated DEPLOYMENT §4's
prose but missed the version header, the §4 verify comment, the §13
upgrade-ladder row and the sandbox runbook's count pair — the P90 report's
"ungated staleness" class on four more surfaces. The corpus-truth gate
(test_no_status_corpus_drift_p84.py) pins the SUITE-COUNT surfaces; this
gate applies the same doctrine to the SCHEMA-COUNT surfaces:

- the canonical numbers are DERIVED, never pinned: the table/view counts
  from the schema file's own CREATE statements, the policy count from the
  live ``pg_policies`` (the suite already runs against the schema-loaded
  test database), and the latest version from the file's own changelog;
- every doc surface that names them is pinned to the derived value, so a
  future schema sprint that adds a table/policy/versioned block without
  moving the docs fails HERE with the drift named.

The honest gate is doc-source-level for DEPLOYMENT.md and the sandbox
runbook (what a fresh-host operator reads) and live-DB-level for the
policy count (what the database actually enforces).
"""

import re
from pathlib import Path

import pytest
from django.db import connection

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCHEMA = BACKEND_ROOT / "database_schema.sql"
REPO_ROOT = BACKEND_ROOT.parent.parent
DEPLOYMENT = REPO_ROOT / "docs" / "DEPLOYMENT.md"
RUNBOOK = (
    REPO_ROOT
    / "docs"
    / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
)

DOMAIN_SCHEMAS = ("core", "coa", "gst", "journal", "invoicing", "banking", "audit")
_SCHEMA_ALT = "|".join(DOMAIN_SCHEMAS)


@pytest.fixture(scope="module")
def schema_sql() -> str:
    return SCHEMA.read_text()


@pytest.fixture(scope="module")
def deployment_sql() -> str:
    return DEPLOYMENT.read_text()


@pytest.fixture(scope="module")
def runbook_sql() -> str:
    return RUNBOOK.read_text()


def _latest_changelog_version(sql: str) -> str:
    """The latest vX.Y.Z dated row in the schema file's VERSION CHANGELOG."""
    versions = re.findall(
        r"^-- v(\d+\.\d+\.\d+) \(\d{4}-\d{2}-\d{2}\)", sql, re.M
    )
    assert versions, "the VERSION CHANGELOG must carry dated vX.Y.Z rows"
    return max(versions, key=lambda v: tuple(int(p) for p in v.split(".")))


def _derived_information_schema_count(sql: str) -> int:
    """The fresh-load count the §4/§3 verify queries print: the CREATE
    TABLE statements in the seven domain schemas (the §15b/§15c framework
    tables are public.-prefixed and excluded) + the domain views."""
    tables = len(
        re.findall(
            rf"^CREATE TABLE (?:IF NOT EXISTS )?({_SCHEMA_ALT})\.", sql, re.M
        )
    )
    views = len(
        re.findall(
            rf"CREATE (?:OR REPLACE )?VIEW ({_SCHEMA_ALT})\.", sql
        )
    )
    return tables + views


def _section(text: str, start: str, end: str) -> str:
    begin = text.index(start)
    finish = text.index(end, begin)
    return text[begin:finish]


@pytest.mark.django_db
class TestSchemaDocDriftP91:
    def test_deployment_section4_verify_comment_matches_the_prose(
        self, deployment_sql, schema_sql
    ):
        """DEPLOYMENT §4's verify comment must carry the DERIVED count —
        the P89 prose says "= 31" while the code-block comment still said
        "# 30" (the prose edit missed the comment; measured live: the
        query prints 31 on a schema-load-only host)."""
        section = _section(deployment_sql, "## 4. Load the SQL schema", "## 5.")
        derived = _derived_information_schema_count(schema_sql)
        assert f"# {derived}" in section, (
            f"DEPLOYMENT §4's verify comment must carry # {derived} (the "
            f"fresh-load information_schema count: the derived CREATE TABLE "
            f"+ view statements in the seven domain schemas) — the prose "
            f"and the comment disagree"
        )

    def test_deployment_section13_ladder_reaches_the_latest_version(
        self, deployment_sql, schema_sql
    ):
        """DEPLOYMENT §13's upgrade ladder must document the step for the
        changelog's LATEST version — the P89 §20 (v1.2.5) step was never
        added, so a production host following §13 verbatim has no
        documented path to the email_invitation table."""
        section = _section(
            deployment_sql, "## 13. Updating an existing deployment", "## 14."
        )
        latest = _latest_changelog_version(schema_sql)
        assert latest in section, (
            f"DEPLOYMENT §13's upgrade ladder must document the step to "
            f"v{latest} (the schema changelog's latest versioned block) — "
            f"a host on the prior version has no documented upgrade path"
        )

    def test_sandbox_runbook_section3_counts_match_the_schema(
        self, runbook_sql, schema_sql
    ):
        """The sandbox runbook's §3 verification comments must carry the
        live numbers (the query prints 31 objects / 103 policies on a
        v1.2.5 load) — the stale 30/99 pair sends a fresh-host operator
        chasing a wrong-database misload that did not happen."""
        section = _section(runbook_sql, "## 3. Roles, databases", "## 4. Redis")
        derived = _derived_information_schema_count(schema_sql)
        assert f"# {derived}" in section, (
            f"the runbook §3 verify comment must carry # {derived} (the "
            f"information_schema count on the current schema)"
        )
        with connection.cursor() as cursor:
            cursor.execute("SELECT count(*) FROM pg_policies")
            live_policies = cursor.fetchone()[0]
        assert f"# {live_policies}" in section, (
            f"the runbook §3 verify comment must carry # {live_policies} "
            f"(the live pg_policies count on the current schema)"
        )
        assert "# 30" not in section.replace(f"# {derived}", ""), (
            "the runbook §3 must not carry the stale # 30 comment"
        )
        assert "# 99" not in section, (
            "the runbook §3 must not carry the stale # 99 comment"
        )

    def test_sandbox_runbook_convention6_names_the_live_policy_count(
        self, runbook_sql
    ):
        """§0 convention 6 is the runbook's own "verify after every load"
        doctrine — it must name the LIVE policy count (103 post-P89
        §17b), not the P17-era 99."""
        with connection.cursor() as cursor:
            cursor.execute("SELECT count(*) FROM pg_policies")
            live_policies = cursor.fetchone()[0]
        assert f"{live_policies} policies" in runbook_sql, (
            f"the runbook's schema-count convention must name the live "
            f"policy count ({live_policies})"
        )
        assert "99 policies" not in runbook_sql, (
            "the runbook must not carry the stale 99-policies claim"
        )
