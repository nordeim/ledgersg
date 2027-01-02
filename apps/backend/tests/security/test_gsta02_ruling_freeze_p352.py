"""P352 — the GSTA-02 pending-ruling freeze (characterization pins).

The register's one remaining High without a baseline: **GSTA-02** — the
P156 disclosure-only doctrine (the reg-34 org classification is an
org-managed fact, never a compute input) vs the delegated GST audit's
recommendation (the IRAS Partial Exemption guide's para 7.1(d)(ii)
branch: for a regulation-34 business the numerator is the taxable
supplies alone, the ES33 value staying in the denominator).

These pins freeze the CURRENT state so the ruling — when the tax owner
makes it — is a deliberate, in-step change rather than drift:

1. ``generate_f5`` does not read the classification (the freeze; the
   option-(b) flip would DELIBERATELY break this pin — the baseline
   document names the two numerator sites).
2. The LPA annual branch (``return_service.py``'s ``propose_lpa``)
   mirrors the same reg33 split — the SECOND site any option-(b)
   change must move with the compute branch.
3. The serializer's disclosure contract (``org_classification`` +
   ``reg34_caveat``) — the keys that survive every option.

Characterization pins (Mode D): GREEN on arrival is the intended
shape; each row documents what it freezes and where the ruling moves
it. The baseline: ``docs/GSTA02_REG34_NUMERATOR_BASELINE_P352.md``.
"""

from __future__ import annotations

from pathlib import Path

from django.test import TestCase

BACKEND = Path(__file__).resolve().parents[2]  # apps/backend
REPO = BACKEND.parents[1]  # the repo root (apps/backend/..)

RETURN_SERVICE = BACKEND / "apps" / "gst" / "services" / "return_service.py"
SERIALIZERS = BACKEND / "apps" / "gst" / "serializers.py"
BASELINE = REPO / "docs" / "GSTA02_REG34_NUMERATOR_BASELINE_P352.md"


def _generate_f5_body() -> str:
    src = RETURN_SERVICE.read_text(encoding="utf-8")
    return src.split("def generate_f5")[1].split("\n    def ")[0]


def _lpa_body() -> str:
    src = RETURN_SERVICE.read_text(encoding="utf-8")
    return src.split("def propose_lpa")[1].split("\n    def ")[0]


class TestThePendingRulingFreezeP352(TestCase):
    def test_generate_f5_does_not_read_the_classification(self) -> None:
        """The freeze: the compute is classification-blind (the P156
        doctrine holds pending the GSTA-02 ruling). The option-(b) flip
        would DELIBERATELY break this pin — moving it is the ruling
        wave's own first act, never an accident."""
        body = _generate_f5_body()
        self.assertNotIn(
            "get_classification",
            body,
            "generate_f5 reading the org classification means the GSTA-02 "
            "ruling has landed (or drifted in) — if the ruling chose "
            "option (b), re-pin this gate IN THE SAME CHANGESET to the "
            "7.1(d)(ii) branch's contract and move the two numerator "
            "sites together (docs/GSTA02_REG34_NUMERATOR_BASELINE_P352.md "
            "names both); if no ruling has landed, this is drift — "
            "revert it.",
        )

    def test_the_lpa_annual_branch_mirrors_the_same_reg33_split(self) -> None:
        """The second blast-radius site: the annual LPA branch carries
        the same reg35/reg33 split as the compute branch. An option-(b)
        change that moves only the compute branch leaves the LPA
        proposal computing the recovery under the WRONG numerator for a
        reg-34 business — the two sites move together or not at all."""
        body = _lpa_body()
        self.assertIn("annual_numerator = a_taxable + a_reg33", body)
        self.assertIn("annual_numerator = a_taxable", body)

    def test_the_disclosure_contract_survives_every_option(self) -> None:
        """The serializer's disclosure keys — the org's classification
        and the caveat copy — exist regardless of which option the
        ruling picks (the disclosure IS the P156 doctrine's product;
        option (b) only adds the compute branch beneath it)."""
        src = SERIALIZERS.read_text(encoding="utf-8")
        self.assertIn('"org_classification": org_classification', src)
        self.assertIn('"reg34_caveat":', src)
        self.assertIn('"regulation_34_business"', src)

    def test_the_baseline_document_exists(self) -> None:
        """The ruling's evidence base is in the repo (the P348/P349
        facts-for-ruling pattern: the ruling decides on a landed
        baseline, never from memory)."""
        self.assertTrue(
            BASELINE.exists(),
            "docs/GSTA02_REG34_NUMERATOR_BASELINE_P352.md must exist — "
            "the GSTA-02 ruling consumes it (the fixture delta, the "
            "blast radius, the options)",
        )
        text = BASELINE.read_text(encoding="utf-8")
        for anchor in (
            "7.1(d)(ii)",
            "option (b)",
            "the ruling stays the tax owner's",
        ):
            self.assertIn(anchor, text, f"the baseline must carry {anchor!r}")
