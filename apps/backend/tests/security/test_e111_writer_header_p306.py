"""P306/Wave A TDD module — the E111 family's WRITER-side completion
(the P305 changeset self-audit's fresh-eyes F1 row, dispositioned by
the doctrine pass).

The family's sixth surface closed at P305 (the check's capture side);
this wave closes the seventh — the STAMPER's own header read at
``scripts/_stamp_schema_rung.py``: ``_header_version()`` still carried
the P305-era truncating regex ``Version:\\s+(\\d+\\.\\d+\\.\\d+)`` —
a hand-edited 4-part file header ``'1.2.101.1'`` was TRUNCATED to the
canonical prefix ``'1.2.101'``, PASSED ``_is_canonical_triplet`` (the
truncated prefix IS canonical), and the ledger row was stamped with
the phantom value (reproduced at source by the session's own probe:
the old pattern captures ``'1.2.101'`` from ``'1.2.101.1'``). The
trailing-dot shape ``'1.2.101.'`` truncated the same way — the same
phantom-stamp class; the 2-part/Nd/leading-zero shapes already
answered the boundary's typed refusal family.

The fix (the writer's own doctrine — the mirror of the P305 capture
side): the capture widens to the SAME full dotted-digit run the check
carries — ``Version:\\s+(\\d+(?:\\.\\d+)*\\.?)`` — and the read
boundary gains the canonical refusal: a NON-canonical capture
answers the typed SystemExit naming the raw value (the P292/C2 +
P293/A2 refusal family the stamper already answers for the
unparseable and argv-supplied shapes), never a truncated stamp. The
canonical capture is byte-identical — ``'1.2.101'`` stamps exactly
as before.

The F2 rider (the fresh-eyes' latent-class pin): the live schema
file's header census is pinned — exactly ONE ``Version:`` site and it
is the canonical triplet — so the widened capture's first-match
anchoring has exactly the one site to anchor on (the latent
dual-site false-positive class surfaced only by a future file
edition, now pinned against).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any
from unittest import mock

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]
STAMPER_SCRIPT = str(REPO_ROOT / "scripts" / "_stamp_schema_rung.py")
SCHEMA_FILE = REPO_ROOT / "apps" / "backend" / "database_schema.sql"


def _load_stamper(tag: str) -> Any:
    """The P293 idiom — the stamper loaded as a module under a unique
    name (its module-level PSQL resolution is side-effect free)."""
    import importlib.util

    name = f"stamp_schema_rung_p306_{tag}"
    spec = importlib.util.spec_from_file_location(name, STAMPER_SCRIPT)
    assert spec is not None and spec.loader is not None
    mod: Any = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestTheWriterHeaderDoctrineP306:
    """The stamper's own header read joins the family's canonical
    doctrine — a non-canonical file header answers the typed refusal
    naming the raw value, never a truncated canonical prefix stamped
    as the phantom current version."""

    def test_t1_the_four_part_header_never_stamps_truncated(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """A schema file whose header reads ``Version: 1.2.101.1``
        answers the typed refusal naming ``'1.2.101.1'`` — never the
        truncated ``'1.2.101'`` that passes the canonical gate and
        stamps the phantom row. RED on the pre-P306 tree: the current
        capture returns the truncated prefix silently.
        """
        mod = _load_stamper("t1")
        monkeypatch.setattr(
            mod,
            "SCHEMA",
            mock.Mock(
                **{
                    "read_text.return_value": (
                        "-- LedgerSG schema\nVersion: 1.2.101.1\n"
                    ),
                    "read_bytes.return_value": b"x",
                }
            ),
        )
        with pytest.raises(SystemExit) as excinfo:
            mod._header_version()
        msg = str(excinfo.value)
        assert "1.2.101.1" in msg, (
            f"the typed refusal names the FULL raw header the capture "
            f"saw (never the truncated prefix): {msg}"
        )
        assert "canonical" in msg, (
            f"the refusal states the canonical-triplet doctrine the "
            f"header violated: {msg}"
        )

    def test_t2_the_trailing_dot_header_never_stamps_truncated(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """``Version: 1.2.101.`` (the trailing-dot hand-edit) answers
        the typed refusal — the old capture truncated to the
        canonical ``'1.2.101'`` and stamped the phantom row (the same
        class as t1, the sentence-punctuation shape).
        """
        mod = _load_stamper("t2")
        monkeypatch.setattr(
            mod,
            "SCHEMA",
            mock.Mock(
                **{
                    "read_text.return_value": (
                        "-- LedgerSG schema\nVersion: 1.2.101.\n"
                    ),
                    "read_bytes.return_value": b"x",
                }
            ),
        )
        with pytest.raises(SystemExit) as excinfo:
            mod._header_version()
        assert "1.2.101." in str(excinfo.value), (
            "the typed refusal names the trailing-dot raw header"
        )

    def test_t3_the_canonical_header_is_byte_identical(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The control: a canonical header ``Version: 1.2.101``
        returns ``'1.2.101'`` — the live re-stamp posture is
        unchanged (no live-boot change; the widened capture is
        byte-identical on the canonical shape).
        """
        mod = _load_stamper("t3")
        monkeypatch.setattr(
            mod,
            "SCHEMA",
            mock.Mock(
                **{
                    "read_text.return_value": (
                        "-- LedgerSG schema\nVersion: 1.2.106\n"
                    ),
                    "read_bytes.return_value": b"x",
                }
            ),
        )
        # P325 in-step: the mock + the assert re-aimed together (the
        # canonical-capture control rides the current header rung).
        assert mod._header_version() == "1.2.106", (
            "the canonical capture is byte-identical (the control)"
        )

    def test_t4_the_live_file_carries_exactly_one_canonical_site(
        self,
    ) -> None:
        """The F2 rider (the fresh-eyes latent-class pin): the LIVE
        schema file's header census — exactly ONE ``Version:`` site,
        and it is the canonical triplet. The widened capture anchors
        on the first ``\\d+`` site; this pin proves the live file has
        exactly the one site (a future edition adding an earlier
        1-group ``Version:`` comment site would fail this pin — the
        latent dual-site class surfaced at pin time, not at runtime).
        """
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        sites = re.findall(r"Version:\s*\S+", text)
        assert len(sites) == 1, (
            f"the live schema file carries exactly ONE Version: site "
            f"(the F2 anchoring latent class pinned): {sites}"
        )
        header = re.search(
            r"Version:\s+(\d+(?:\.\d+)*\.?)", text
        )
        assert header is not None
        value = header.group(1)
        parts = value.split(".")
        assert len(parts) == 3 and all(
            p.isascii() and p.isdigit()
            and not (len(p) > 1 and p.startswith("0"))
            for p in parts
        ), (
            f"the live header site is the canonical triplet: {value!r}"
        )

    def test_t5_the_loose_shapes_answer_the_refusal_family(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The boundary's completeness: the 2-part ``'1.2'`` and the
        Nd ``'1.2.١٠١'`` headers answer the SAME typed refusal
        family (naming the raw value + the canonical doctrine) — the
        2-part shape previously answered the unparseable-refusal, the
        Nd shape previously passed the capture and refused only at
        the ordered-history gate's canonical clause; both now refuse
        AT THE READ BOUNDARY with the value named."""
        mod = _load_stamper("t5")
        for raw in ("1.2", "1.2.\u0661\u0660\u0661"):
            monkeypatch.setattr(
                mod,
                "SCHEMA",
                mock.Mock(
                    **{
                        "read_text.return_value": (
                            f"-- LedgerSG schema\nVersion: {raw}\n"
                        ),
                        "read_bytes.return_value": b"x",
                    }
                ),
            )
            with pytest.raises(SystemExit) as excinfo:
                mod._header_version()
            assert raw in str(excinfo.value), (
                f"the typed refusal names the raw header value "
                f"{raw!r} at the read boundary"
            )
