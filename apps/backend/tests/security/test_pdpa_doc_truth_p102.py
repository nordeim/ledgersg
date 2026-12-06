"""P102/M-03 — the PDPA doc-truth gates (the matrix pins to the schema).

The P84 corpus-truth doctrine applied to the PDPA retention matrix
(docs/PDPA_RETENTION_MATRIX.md): every table and column the inventory
names must exist in database_schema.sql, the purge task's grace constant
must match the matrix's purpose-expiry row, and the erasure service's
field list must match the matrix's redaction row. A future schema sprint
that touches a PII table without moving the matrix fails HERE with the
drift named (the P89/P90 "ungated staleness" class, closed for this
surface).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCHEMA = BACKEND_ROOT / "database_schema.sql"
REPO_ROOT = BACKEND_ROOT.parent.parent
MATRIX = REPO_ROOT / "docs" / "PDPA_RETENTION_MATRIX.md"
TASKS = BACKEND_ROOT / "apps" / "core" / "tasks.py"
PDPA_SERVICE = BACKEND_ROOT / "apps" / "core" / "services" / "pdpa_service.py"

# the inventory's own table set (the §1 matrix rows — the PII tables)
PII_TABLES = (
    ("core", "app_user"),
    ("core", "email_invitation"),
    ("core", "password_reset_token"),
    ("core", "email_verification_token"),
    ("core", "consent_record"),
    ("invoicing", "contact"),
    ("banking", "bank_account"),
    ("banking", "payment"),
    ("banking", "payment_allocation"),
    ("invoicing", "document"),
    ("gst", "peppol_transmission_log"),
    ("audit", "event_log"),
    ("core", "user_organisation"),
)

# the contact's communication-PII columns (the inventory's row for the
# contact + the erasure redaction list)
CONTACT_PII_COLUMNS = (
    "email",
    "phone",
    "fax",
    "website",
    "address_line_1",
    "address_line_2",
    "city",
    "state_province",
    "postal_code",
    "notes",
    "company_name",
    "legal_name",
)


@pytest.fixture(scope="module")
def schema_sql() -> str:
    return SCHEMA.read_text()


@pytest.fixture(scope="module")
def matrix_md() -> str:
    return MATRIX.read_text()


class TestPdpaDocTruthP102:
    def test_the_matrix_exists_and_names_the_doctrine(self, matrix_md: str):
        # the blockquote wraps — normalize whitespace AND the blockquote
        # markers before matching
        flat = re.sub(r"[\s>]+", " ", matrix_md)
        assert "retention limitation" in flat
        assert "IRAS" in flat
        assert "5 years" in flat
        assert "DNC Registry" in flat

    def test_every_inventory_table_exists_in_the_schema(self, schema_sql: str):
        for schema_name, table in PII_TABLES:
            pattern = rf"CREATE TABLE (IF NOT EXISTS )?{schema_name}\.{table} "
            assert re.search(pattern, schema_sql), (
                f"the PDPA inventory names {schema_name}.{table} but the schema "
                "does not create it — the matrix and database_schema.sql have "
                "drifted (move the matrix with the schema sprint)"
            )

    def test_the_contact_pii_columns_exist(self, schema_sql: str):
        for column in CONTACT_PII_COLUMNS:
            assert re.search(rf"^\s+{column}\s+VARCHAR|^\s+{column}\s+TEXT", schema_sql, re.M), (
                f"the contact PII column {column} (the inventory + the erasure "
                "redaction list) is not in the schema"
            )

    def test_the_consent_table_and_doctrine_columns(self, schema_sql: str):
        for column in ("granted_at", "withdrawn_at", "superseded_at", "purpose", "channel"):
            assert f"{column} " in schema_sql.split("core.consent_record")[1][:2000] or re.search(
                rf"CREATE TABLE IF NOT EXISTS core\.consent_record.*?{column}", schema_sql, re.S
            ), f"core.consent_record must carry {column} (the consent lifecycle)"

    def test_the_purge_grace_constant_matches_the_matrix(self):
        tasks = TASKS.read_text()
        assert "PURGE_GRACE_DAYS = 30" in tasks, (
            "the retention matrix's row 1 names the 30-day purpose-expiry — "
            "apps/core/tasks.py's PURGE_GRACE_DAYS must carry the same number"
        )
        matrix = MATRIX.read_text()
        assert "30 days past expiry" in matrix

    def test_the_erasure_field_list_matches_the_service(self):
        service = PDPA_SERVICE.read_text()
        for field in CONTACT_PII_COLUMNS:
            assert f'"{field}"' in service, (
                f"the erasure service's ERASE_PII_FIELDS must include {field} "
                "(the matrix's redaction row names the same class)"
            )

    def test_the_matrix_names_the_standing_gates(self, matrix_md: str):
        assert "test_pdpa_doc_truth_p102" in matrix_md
        assert "test_pdpa_p102" in matrix_md
        assert "test_no_schema_doc_drift_p91" in matrix_md
