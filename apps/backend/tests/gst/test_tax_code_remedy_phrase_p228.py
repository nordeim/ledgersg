"""P228 / Leg A — the tax-code remedy-phrase gate (W5): the
statutory-refusal message must name the remedy that actually works.

The finding (confirmed at source): the P227 re-aimed message says a
wrong-rate row "is corrected by creating a NEW code entry under your
own code string" — but ``create_tax_code`` refuses a second row for
the same (org, code) pair (the duplicate guard) and every reserved
system string. An operator holding wrong-rate code "SRAB" who reads
"your own code string" as "SRAB" hits the duplicate refusal — the
exact dead-end-advertising class the P227 V9 fix targeted.

The fix: the phrase names "a NEW (non-reserved) code string".
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.django_db

SERVICE = Path(__file__).resolve().parents[2] / "apps" / "gst" / "services" / "tax_code_service.py"


def _refusal_message() -> str:
    """The statutory-field refusal message, read from source (the
    message the operator sees on the statutory-field refusal). The
    implicit string concatenation across source lines is joined
    first (the file's own line-wrapping is not the contract)."""
    text = SERVICE.read_text(encoding="utf-8")
    joined = re.sub(r'"\s*\n\s*"', "", text)
    m = re.search(r"A wrong-rate row is corrected by (.*?)\",", joined, re.DOTALL)
    assert m, "the statutory-refusal remedy phrase must ship in the service"
    return m.group(1)


class TestTaxCodeRemedyPhraseP228:
    """W5: the remedy phrase names the path that works."""

    def test_the_phrase_names_a_new_non_reserved_code_string(self) -> None:
        """THE W5 ROW: the remedy must read "a NEW (non-reserved) code
        string" — never the ambiguous "your own code string"."""
        phrase = _refusal_message()
        assert "NEW (non-reserved) code string" in phrase, (
            f"the remedy phrase must name the NEW (non-reserved) code "
            f"string path — the duplicate guard refuses the same code "
            f"string and the reserved guard refuses every system code; "
            f"got: {phrase!r}"
        )

    def test_the_ambiguous_phrase_is_gone(self) -> None:
        phrase = _refusal_message()
        assert "your own code string" not in phrase, (
            "the ambiguous 'your own code string' phrase must die — it "
            "reads as the blocked same-string path (the V9 class)"
        )

    def test_the_editable_family_is_still_named(self) -> None:
        """The control: the honest remainder of the P227 fix stays —
        the escalation path + the editable family are still named."""
        text = SERVICE.read_text(encoding="utf-8")
        assert "catalogue process" in text or "escalat" in text, (
            "the escalation remedy must stay named"
        )
        assert "name/description/is_active" in text, "the editable family must stay named"
