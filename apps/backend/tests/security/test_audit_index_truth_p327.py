"""P327/SECURITY — the audit-index truth gate (the P286/G3 register's
own coherence, closed after five report batches landed unpinned).

The P286 context (report 3's I02, the discoverability register):
``docs/AUDIT_INDEX.md`` is the rolling map of the independent audit
reports — every row: the report's date + sequence, its focus line, and
the remediation wave family that consumed it. The builder
(``scripts/build_audit_index.py``) documented its own re-run contract:
"re-run it when a new report batch lands." Five batches landed since
the last re-pin (2026-12-22 / P286): 2026-12-23 ×7, 2026-12-26 ×5,
2026-12-27 ×4, 2026-12-28 ×5 — 21 reports the register silently
missed, including the five 2026-12-28 reports that drove the P324/P325
remediations themselves (87 files on disk vs 66 rows in the index).

The gate: the index's own count line must equal the number of report
files the docs/ tree holds (the builder's regex, verbatim — the three
``2026-12-23_consolidated*`` artifacts the regex skips are excluded
from the count exactly as the builder excludes them); every report
file's (date, seq) pair must have a row and every row must map a file
(the map is the register — a missing row is a report the operator
cannot discover); and the "last re-pinned" line must carry the wave
that last regenerated it. RED on the stale 66-row index → GREEN after
the rebuild. A future report batch landing without the re-run then
FAILS the suite — the register's own drift class becomes structurally
impossible.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
DOCS = REPO / "docs"
INDEX = DOCS / "AUDIT_INDEX.md"

# the builder's own filename contract, verbatim — the regex
# build_audit_index.py applies to the glob (the consolidated-*
# artifacts fail the ``_(\d+)\.md`` tail and are skipped by the
# builder's re.match; the count here must skip them identically).
REPORT_RE = re.compile(
    r"Independent_Code_Review_Audit_Report_(\d{4}-\d{2}-\d{2})_(\d+)\.md"
)


def _report_files() -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    for path in sorted(DOCS.glob("Independent_Code_Review_Audit_Report_*.md")):
        m = REPORT_RE.match(path.name)
        if m:
            pairs.append((m.group(1), m.group(2)))
    return pairs


def _index_rows(text: str) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    row_re = re.compile(
        r"^\| (\d{4}-\d{2}-\d{2}) \| _(\d+) \|", re.MULTILINE
    )
    for m in row_re.finditer(text):
        rows.append((m.group(1), m.group(2)))
    return rows


def test_index_count_matches_the_report_files() -> None:
    """The register's own count line names the real file count."""
    files = _report_files()
    text = INDEX.read_text(encoding="utf-8")
    m = re.search(r"\*\*(\d+) reports\*\* · last re-pinned", text)
    assert m is not None, "the AUDIT_INDEX count line is missing"
    assert int(m.group(1)) == len(files), (
        f"AUDIT_INDEX.md claims {m.group(1)} reports but docs/ holds "
        f"{len(files)} report files — the P286/G3 re-run contract "
        "('re-run it when a new report batch lands') was missed: "
        "re-run scripts/build_audit_index.py (its PLAN_MAP carries "
        "the consuming-wave families for every landed batch)"
    )


def test_every_report_file_has_a_row_and_vice_versa() -> None:
    """The map is complete in BOTH directions — no report is
    undiscoverable, no row names a file that does not exist."""
    files = set(_report_files())
    rows = set(_index_rows(INDEX.read_text(encoding="utf-8")))
    missing = files - rows
    assert not missing, (
        f"reports with no register row: {sorted(missing)} — the "
        "discoverability register (P286/G3) must carry a row for every "
        "landed report; re-run scripts/build_audit_index.py"
    )
    phantom = rows - files
    assert not phantom, (
        f"register rows naming no report file: {sorted(phantom)} — the "
        "register's rows must map real files (a deleted report without "
        "an index rebuild)"
    )


def test_the_last_repin_line_carries_the_current_wave() -> None:
    """The provenance line names the wave that last regenerated the
    register — a stale re-pin line misdates every count that follows
    it (the P159 'headers current, bodies stale' drift class, on the
    register's own surface)."""
    text = INDEX.read_text(encoding="utf-8")
    assert "**100 reports** · last re-pinned 2027-01-02 (P350)." in text, (
        "the AUDIT_INDEX re-pin line does not carry the P327 "
        "regeneration — the index and its provenance line drifted apart"
    )
