"""P225 (LSG8-L04, report 6) — the README Current Status table's
manifest-parity wave.

The finding (Verified): the README's ``Current Status`` table still
carries figures three-plus months stale — ``924 unit tests`` (the
manifest says 1314), ``2235 tests passing`` (3876), ``v1.2.19`` (the
schema header says v1.2.69) — while the same file's header block and
the corpus-truth gate (p84) carry the live numbers. An operator
reading the table makes release decisions from stale counts.

The fix (L04's own recommended shape): the three rows re-aim to the
manifest-pinned figures, and THIS gate pins them to the manifest the
same way the p159/p84 gates pin the other surfaces — the table can
never drift again without a failing row.

The gate rows (3): the frontend row (1314 + the e2e figure), the
backend row (3876), the database row (v1.2.69).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[4]
README = REPO / "README.md"
MANIFEST = REPO / "scripts" / "status_manifest.json"
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"


# P235: the typed shape (the tests-tree mypy slice)
def _manifest() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return data


def _schema_version() -> str:
    m = re.search(r"Version:\s+(1\.2\.\d+)", SCHEMA.read_text(encoding="utf-8"))
    assert m, "the schema header must carry a version"
    return m.group(1)


class TestReadmeCurrentStatusTableP225:
    """The three rows the audit named — pinned to the manifest."""

    def test_the_frontend_row_carries_the_manifest_web_count(self) -> None:
        """The frontend row's unit-test figure must read the
        manifest's web_unit (1314 — not the stale 924)."""
        m = _manifest()
        text = README.read_text(encoding="utf-8")
        row = re.search(
            r"\| \*\*Frontend\*\* \|[^|]*\|[^|]*\| 16 pages, \*\*"
            r"(\d+) unit tests",
            text,
        )
        assert row, "the frontend row must carry the unit-test figure"
        assert int(row.group(1)) == m["web_unit"], (
            f"the frontend row reads {row.group(1)} — the manifest says "
            f"{m['web_unit']} (update the row with the corpus, the same "
            f"commit)"
        )

    def test_the_backend_row_carries_the_manifest_backend_count(self) -> None:
        """The backend row's passing figure must read the manifest's
        backend count (3876 — not the stale 2235)."""
        m = _manifest()
        text = README.read_text(encoding="utf-8")
        row = re.search(
            r"\| \*\*Backend\*\* \|[^|]*\|[^|]*\| 90\+ endpoints, \*\*"
            r"([\d,]+) tests passing\*\*",
            text,
        )
        assert row, "the backend row must carry the tests-passing figure"
        assert int(row.group(1).replace(",", "")) == m["backend"], (
            f"the backend row reads {row.group(1)} — the manifest says "
            f"{m['backend']}"
        )

    def test_the_database_row_carries_the_schema_header_version(self) -> None:
        """The database row's version figure must read the schema
        header (v1.2.69 — not the stale v1.2.19)."""
        text = README.read_text(encoding="utf-8")
        row = re.search(
            r"\| \*\*Database\*\* \| v(1\.2\.\d+) \|", text)
        assert row, "the database row must carry the schema version"
        assert row.group(1) == _schema_version(), (
            f"the database row reads v{row.group(1)} — the schema header "
            f"says v{_schema_version()}"
        )
