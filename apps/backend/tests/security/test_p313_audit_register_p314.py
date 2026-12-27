"""P314/Wave A — the P313 self-audit register's own pins (the
fres-eyes channel over commit f3eb52f4): the refused lane never stamps
(A1), the amend seam's reversal walk passes the return's own id as the
lock exemption so the early-filed amend class actually posts (A2), and
the coverage envelope's page links are RELATIVE (A5 — the P201 doctrine).
"""

from __future__ import annotations

import pathlib

import pytest

REPO = pathlib.Path(__file__).resolve().parents[4]


class TestTheRefusedLaneNeverStampsP314:
    def test_a1_the_refused_outcome_exits_nonzero_before_the_stamp(self) -> None:
        """A1: main() raises SystemExit(1) when ANY outcome is
        'refused' — the stamp (which stamps BOTH databases
        unconditionally) is never reached; the p294 precedent."""
        source = (REPO / "scripts" / "apply_p311_rung.py").read_text(
            encoding="utf-8"
        )
        assert 'any(o == "refused" for o in outcomes)' in source, (
            "the refused lane falls through to the stamp — a damaged "
            "volume ends with a rung-history row claiming the rung applied"
        )
        assert source.index(
            'any(o == "refused" for o in outcomes)'
        ) < source.index("[sys.executable, str(STAMP)"), (
            "the refused check must run BEFORE the stamp subprocess"
        )


class TestTheAmendReversalWalkP314:
    def test_a2_the_walk_passes_the_returns_own_id_as_the_exemption(self) -> None:
        """A2: reverse_apportionment_adjustment threads
        exclude_return_id=gst_return.id — at the amend seam the row
        being amended is BY DEFINITION the covering row (its own window
        must never block its own statutory reversal; every OTHER
        covering row still refuses the date)."""
        source = (
            REPO / "apps" / "backend" / "apps" / "gst" / "services"
            / "apportionment_service.py"
        ).read_text(encoding="utf-8")
        assert "exclude_return_id=gst_return.id" in source, (
            "the walk never exempts the return's own covering window — "
            "BOTH candidates are structurally refused at the amend seam "
            "and the skip falsely labels no_apportionment_entry"
        )

    def test_a2b_the_lock_supports_the_exemption(self) -> None:
        """The lock seam itself: assert_not_gst_locked accepts
        exclude_return_id and EXCLUDES it from the covering query."""
        source = (
            REPO / "apps" / "backend" / "apps" / "gst" / "services"
            / "period_lock.py"
        ).read_text(encoding="utf-8")
        assert "exclude_return_id" in source
        assert "locked = locked.exclude(id=exclude_return_id)" in source

    def test_a2c_the_filing_walk_stays_unexempted(self) -> None:
        """The FILING seam's own walk (post_apportionment_adjustment)
        passes NO exemption — a filing never exempts any covering row
        (only the amend seam's own statutory reversal does)."""
        source = (
            REPO / "apps" / "backend" / "apps" / "gst" / "services"
            / "apportionment_service.py"
        ).read_text(encoding="utf-8")
        head = source[: source.index("def reverse_apportionment_adjustment")]
        assert "exclude_return_id" not in head, (
            "the filing seam's walk must never carry the exemption"
        )


@pytest.mark.django_db
class TestTheCoverageEnvelopeRelativeLinksP314:
    def test_a5_the_page_links_are_relative(self) -> None:
        """A5: the coverage GET's next/previous are RELATIVE
        URL-or-None (the P201 doctrine the family's _page_url owns;
        the absolute build_absolute_uri shape leaked the serving
        Host)."""
        source = (
            REPO / "apps" / "backend" / "apps" / "peppol" / "views.py"
        ).read_text(encoding="utf-8")
        assert "build_absolute_uri" not in source, (
            "the coverage envelope bakes the serving Host into the page "
            "links — the P201 authority-leak class"
        )
        assert 'f"{request.path}?{query.urlencode()}"' in source, (
            "the page links must be the family's relative shape"
        )


class TestTheDrillPopulationAssertsP314:
    def test_a3_the_drill_seeds_the_bank_account_source(self) -> None:
        """A3: POPULATION_SQL seeds the bank_account row the
        bank_transaction INSERT..SELECT consumes (the fresh baseline
        seeds none — a zero-row silent no-op)."""
        source = (REPO / "scripts" / "populated_upgrade_parity.py").read_text(
            encoding="utf-8"
        )
        assert "INSERT INTO banking.bank_account" in source, (
            "the bank_transaction population has no source row — it "
            "silently inserts zero rows and the RESTRICT evidence for "
            "that table is never exercised"
        )
        assert "the population is ASSERTED" in source, (
            "the drill never asserts the RESTRICT families carry rows"
        )

    def test_a4_the_refusal_probe_verifies_the_fk_violation(self) -> None:
        """A4: the refusal probe distinguishes the FK violation (23503)
        from an unrelated infra failure — never fail-open PARITY."""
        source = (REPO / "scripts" / "populated_upgrade_parity.py").read_text(
            encoding="utf-8"
        )
        assert '23503' in source, (
            "the refusal probe answers PARITY for ANY non-zero exit — "
            "a connection failure reads as the RESTRICT posture"
        )
