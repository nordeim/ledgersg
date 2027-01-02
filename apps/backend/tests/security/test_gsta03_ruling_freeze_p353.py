"""P353 — the GSTA-03 pending-ruling freeze (characterization pins).

The register's next Medium statutory row without a baseline: **GSTA-03** —
the De Minimis rule is never applied to the computed Box 7 (disclosure
only), and the longer-period adjustment proposal covers only the
calendar-quarter cycle.

The delegated GST audit's evidence (the IRAS Partial Exemption guide,
9th ed.): in a De-Minimis-satisfied quarter the IRAS Appendix-3 worked
example claims the residual input tax in FULL (S$10,112.76, not the
apportioned S$9,708.25), subject to the longer-period adjustment; the
LPA surface exists only for the Apr-Jun quarter of the calendar-quarter
cycle; the annual "claimed" sum uses the stored apportioned figure
(override-blind); and para 8.6(a) (no longer period when exempt
supplies arose only in the last period of the tax year) has no arm.

These pins freeze the CURRENT state so the tax owner's ruling is a
deliberate, in-step change rather than drift. The baseline:
``docs/GSTA03_DE_MINIMIS_LPA_BASELINE_P353.md``.
"""

from __future__ import annotations

from pathlib import Path

from django.test import TestCase

BACKEND = Path(__file__).resolve().parents[2]  # apps/backend
REPO = BACKEND.parents[1]  # the repo root

CALCULATION = BACKEND / "apps" / "gst" / "services" / "calculation_service.py"
RETURN_SERVICE = BACKEND / "apps" / "gst" / "services" / "return_service.py"
BASELINE = REPO / "docs" / "GSTA03_DE_MINIMIS_LPA_BASELINE_P353.md"


def _generate_f5_body() -> str:
    src = RETURN_SERVICE.read_text(encoding="utf-8")
    return src.split("def generate_f5")[1].split("\n    def ")[0]


def _lpa_body() -> str:
    src = RETURN_SERVICE.read_text(encoding="utf-8")
    return src.split("def propose_lpa")[1].split("\n    def ")[0]


class TestTheDeMinimisFreezeP353(TestCase):
    def test_de_minimis_is_disclosure_only(self) -> None:
        """The freeze: the De Minimis flag never grows the computed
        Box 7 by itself — the box grows by the APPORTIONED residual
        only, and the flag rides as a stored disclosure. The ruling's
        option (a) (apply the guide's Appendix-3 treatment) would
        DELIBERATELY change this — moving the pin is the ruling wave's
        own first act, never an accident."""
        calc = CALCULATION.read_text(encoding="utf-8")
        # the docstring phrase wraps mid-line ("never an\nauto-claim")
        self.assertIn(
            "DISCLOSURE ONLY, never an",
            calc,
            "compute_de_minimis's disclosure-only contract is the GSTA-03 "
            "freeze's anchor — if the ruling has landed (the satisfied "
            "quarter claiming the residual in full), re-pin this gate IN "
            "THE SAME CHANGESET to the new contract "
            "(docs/GSTA03_DE_MINIMIS_LPA_BASELINE_P353.md names the "
            "Box-7 site and the GL chain); if no ruling has landed, this "
            "is drift — revert it.",
        )
        body = _generate_f5_body()
        self.assertIn("gst_return.box7_input_tax_claimable += apportioned", body)

    def test_the_lpa_surface_is_the_apr_jun_quarter_only(self) -> None:
        """The freeze: the LPA proposal rides only the Apr-Jun quarter
        of the calendar-quarter cycle — monthly filers and the
        1 May–30 Apr / 1 Jun–31 May tax-year registrants (para 8.4
        rows 2–3) are typed-refused. The ruling's generalisation would
        DELIBERATELY widen this guard."""
        body = _lpa_body()
        self.assertIn("lpa_not_quarterly", body)
        self.assertIn("lpa_not_first_period", body)
        self.assertIn("period_start.month != 4", body)

    def test_the_annual_claimed_sum_is_override_blind(self) -> None:
        """The freeze: the annual LPA 'claimed' sums each quarter's
        STORED apportioned figure, not the FILED Box 7 — whenever the
        filer overrode Box 7 the proposal's delta misstates the claim.
        The ruling's derivation change (claimed = filed Box 7 less the
        directly-attributable slice) would DELIBERATELY move this."""
        body = _lpa_body()
        self.assertIn("q.apportioned_input_tax or zero", body)


class TestTheBaselineP353(TestCase):
    def test_the_baseline_document_exists(self) -> None:
        """The ruling's evidence base is in the repo (the P348/P349/
        P352 facts-for-ruling pattern)."""
        self.assertTrue(
            BASELINE.exists(),
            "docs/GSTA03_DE_MINIMIS_LPA_BASELINE_P353.md must exist — "
            "the GSTA-03 ruling consumes it (the Appendix-3 figures, "
            "the coverage gaps, the blast radius, the options)",
        )
        text = BASELINE.read_text(encoding="utf-8")
        for anchor in (
            "10,112.76",
            "para 8.4",
            "the ruling stays the tax owner's",
        ):
            self.assertIn(anchor, text, f"the baseline must carry {anchor!r}")
