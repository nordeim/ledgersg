"""P252 — the idempotency status-prose drift closure (the P251 plan's
§2.3 promise, landed; docs/REMEDIATION_PLAN_2026-12-18_P252.md §1).

The finding: six prose sites said "typed 409" beside the code name
while the raise is
``common.exceptions.ValidationError`` — ``common/exceptions.py`` maps
it to **HTTP 400**, and ``wrap_response`` renders the 400 envelope.
The typed-refusal envelope (the code + message) IS the contract; the
docs' stray "409" was the drift.

The deliberate scope limit (pinned by the c-family rows): the OTHER
"typed 409" sites are CORRECT and must never be over-corrected —
``overlapping_period`` / ``overlapping_filed_period`` /
``allocation_already_reversed`` / the P149 second-payment refusal
raise ``DuplicateResource`` (the literal 409), and the PDPA
retention-floor refusal answers a literal ``HTTP_409_CONFLICT``
Response. Only the ``idempotency_payload_mismatch`` family was
drifted.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from rest_framework import status

from tests.gst.test_settlement_integrity_p243 import (
    _allocate,
    _filed_f5,
)

if TYPE_CHECKING:
    from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"
APP_DIRS = [
    REPO / "apps" / "backend" / "apps",
    REPO / "apps" / "backend" / "tests",
]

# The drifted line shape: "409" (or "409 idempotency_payload_mismatch")
# within a line that also names the idempotency code. The correct
# prose after this wave names the REAL contract: HTTP 400 + the typed
# code (the code IS the machine-readable refusal).
_DRIFT_LINE = re.compile(
    r"^(?=.*\bidempotency_payload_mismatch\b)(?=.*\b409\b).*$",
    re.MULTILINE,
)


def _iter_py_sites() -> list[tuple[Path, int, str]]:
    sites: list[tuple[Path, int, str]] = []
    this_module = Path(__file__).resolve()
    for app_dir in APP_DIRS:
        for py in app_dir.rglob("*.py"):
            if ".venv" in py.parts or "__pycache__" in py.parts:
                continue
            # The gate module itself DESCRIBES the drift class in its
            # own docstrings (the word "409" beside the code name in
            # the finding's prose) — the gate never audits itself.
            if py == this_module:
                continue
            for lineno, line in enumerate(
                py.read_text(encoding="utf-8").splitlines(), start=1
            ):
                if _DRIFT_LINE.search(line):
                    sites.append((py, lineno, line.strip()))
    return sites


class TestTheProseDriftClassDies:
    """a1-a3 — no idempotency-payload prose line names the wrong
    status anywhere in the living code surfaces (the schema comment
    block, the app code, the test tree). RED on the unfixed tree:
    all six sites fire."""

    def test_a1_no_drift_in_the_schema_file(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        drifted = [
            f"database_schema.sql:{m.start()} (line "
            f"{text.count(chr(10), 0, m.start()) + 1})"
            for m in _DRIFT_LINE.finditer(text)
        ]
        assert not drifted, (
            "the idempotency_payload_mismatch prose still says 409 in "
            "the schema file (the P251 §2.3 row): " + "; ".join(drifted)
        )

    def test_a2_no_drift_in_the_app_code(self) -> None:
        sites = [
            f"{py.relative_to(REPO)}:{lineno}"
            for py, lineno, _ in _iter_py_sites()
        ]
        assert not sites, (
            "the idempotency_payload_mismatch prose still says 409 "
            "(the P251 §2.3 row): " + "; ".join(sites)
        )

    def test_a3_the_correct_prose_lands(self) -> None:
        """The six sites now name the REAL contract: the 400 + the
        typed code (spot-check the two schema sites + the service
        docstring)."""
        schema = SCHEMA_FILE.read_text(encoding="utf-8")
        assert (
            "typed 400 ``idempotency_payload_mismatch``" in schema
            or "typed 400 idempotency_payload_mismatch" in schema
        ), "the schema rung banner must name the typed 400"
        service = (
            REPO / "apps" / "backend" / "apps" / "gst" / "services"
            / "return_service.py"
        ).read_text(encoding="utf-8")
        assert "typed 400 ``idempotency_payload_mismatch``" in service, (
            "the service docstring must name the typed 400"
        )


class TestTheRealContractReproved:
    """b1-b2 — the P243 row re-proved at the service seam (the same
    idiom the P243 module uses): the changed-payload replay raises
    ValidationError (the real status class — never the stale row's
    success); the identical replay still answers the original row."""

    def test_b1_changed_payload_answers_the_400_class(
        self, test_organisation: Any, test_user: AppUser
    ) -> None:
        from common.exceptions import ValidationError as TypedValidationError

        row = _filed_f5(test_organisation, "900.00")
        first = _allocate(row, test_user, "50.00", "p252-b1-key")
        with pytest.raises(TypedValidationError) as excinfo:
            _allocate(row, test_user, "999.00", "p252-b1-key")
        # The REAL status contract: ValidationError maps to HTTP 400
        # (common/exceptions.py) — the prose this wave aligns.
        assert excinfo.value.code == "idempotency_payload_mismatch"
        assert (
            TypedValidationError.status_code
            == status.HTTP_400_BAD_REQUEST
        )
        # And the first row is untouched (never the stale success).
        assert str(first.amount) == "50.00"

    def test_b2_identical_replay_still_answers_the_original(
        self, test_organisation: Any, test_user: AppUser
    ) -> None:
        row = _filed_f5(test_organisation, "900.00")
        first = _allocate(row, test_user, "50.00", "p252-b2-key")
        replay = _allocate(row, test_user, "50.00", "p252-b2-key")
        assert replay.id == first.id, (
            "the identical replay answers the ORIGINAL row (the "
            "duplicate-retry contract byte-unchanged)"
        )


class TestTheTrue409FamilyStays409:
    """c1-c2 — the scope limit pinned: the DuplicateResource family's
    prose may keep its 409 (the code IS 409); a future prose
    "simplification" must not over-correct the correct sites."""

    def test_c1_the_overlap_refusal_is_a_real_409(self) -> None:
        from common.exceptions import DuplicateResource

        assert (
            DuplicateResource.status_code
            == status.HTTP_409_CONFLICT
        ), "the DuplicateResource class is the literal 409 — the prose is true"

    def test_c2_the_true_409_prose_is_untouched(self) -> None:
        service = (
            REPO / "apps" / "backend" / "apps" / "gst" / "services"
            / "return_service.py"
        ).read_text(encoding="utf-8")
        assert "typed 409 ``overlapping_filed_period``" in service, (
            "the overlap gates' 409 prose is TRUE (DuplicateResource) — "
            "the P252 scope limit holds"
        )
