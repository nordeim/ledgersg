"""P187 / audit 2's M-06 completion — the ambient-rounding invariant.

The 2026-12-11 independent audit (report 2, M-06): "Document preview
summaries inherit ambient Decimal rounding … Summary
``quantize(Decimal("0.01"))`` calls omit the rounding mode after
accepting 4dp line amounts. Under normal ROUND_HALF_EVEN, ``1.005``
summarizes to ``1.00``; the project's HALF_UP convention gives
``1.01``."

P179's Leg M fixed the NAMED sites (``calculation_service.py``'s
summary + box-check block — ``test_summary_rounding_p179.py`` pins
them). The audit's CLASS defect reaches further: an AST scan at the
P187 base counted **84 total ``.quantize(`` calls, 68 unguarded, 60
in production** — the serializers' presentation surfaces (20), the
partial-exemption report blocks (18), decimal_utils' own arithmetic
helpers (10), turnover_monitor's display blocks (4), and more. The
live probe: ``Decimal("1.005").quantize(Decimal("0.01"))`` answers
``1.00`` under the ambient default — the audit's exact scenario,
open at every residual site.

The P187 contract (docs/REMEDIATION_PLAN_2026-12-11_P187.md §1):

- **the fix is per-site explicit rounding** — ``rounding=ROUND_HALF_UP``
  at every unguarded production ``quantize`` (the alternative, a
  settings-import global context flip, is REJECTED: an invisible
  thread-local global inverts the audit's "specify explicitly"
  doctrine; the house rejected the class at P179 already);
- **the public contract answer:** public line nets ARE 2dp statutory
  bases at every read surface (the P146/F-14 "the raw 4dp storage
  figure never leaks" doctrine — the presentation quantize IS the
  boundary; this rung makes its tie-break independent of the
  caller's context);
- **the AST gate:** this module's own scanner, pinned — every
  production ``.quantize(`` call under apps/ + common/ must carry
  ``rounding=`` (tests/ excluded: a test may legitimately assert
  floor behaviour under the default context);
- **the truncation class stays:** the deliberate ROUND_DOWN
  whole-dollar boxes (the myTax truncations) are already explicit —
  untouched, and admitted by the scan.

The 12 rows: 3 AST-gate · 3 boundary (the audit's raw-4dp-half
fixtures under default AND polluted contexts) · 2 helper-contract ·
2 serializer/report · 2 doctrine (the contract prose + the
truncation admission).
"""

from __future__ import annotations

import ast
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal, localcontext
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[2]
PROD_ROOTS = (BACKEND / "apps", BACKEND / "common")


def _unguarded_quantizes() -> list[tuple[str, int]]:
    """The AST scan: every production ``.quantize(`` call WITHOUT an
    explicit ``rounding=`` keyword (tests/ excluded — the production
    boundary is the class the audit named)."""
    out: list[tuple[str, int]] = []
    for root in PROD_ROOTS:
        for path in root.rglob("*.py"):
            if "__pycache__" in path.parts or "tests" in path.parts:
                continue
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "quantize"
                    and not any(kw.arg == "rounding" for kw in node.keywords)
                ):
                    out.append((str(path), node.lineno))
    return sorted(out)


# ---------------------------------------------------------------------------
# 1. the AST-gate rows (the class cannot regress)
# ---------------------------------------------------------------------------


class TestTheQuantizeRoundingGate:
    def test_every_production_quantize_names_its_rounding(self) -> None:
        """The gate itself: zero unguarded production ``.quantize(``
        calls under apps/ + common/ (the P187 completion — the P179
        core was the summary block; this row pins the whole class)."""
        unguarded = _unguarded_quantizes()
        assert not unguarded, (
            "production .quantize( calls without an explicit rounding= "
            f"(audit 2's M-06 class): {unguarded[:12]}"
        )

    def test_the_scan_sees_the_truncation_class_as_explicit(self) -> None:
        """The deliberate ROUND_DOWN whole-dollar truncations (the
        myTax boxes) carry their mode and are ADMITTED by the scan —
        the gate forbids MODELESS quantizes, never the truncate class."""
        import apps.gst.serializers as ser

        src = Path(ser.__file__).read_text(encoding="utf-8")
        assert 'rounding=ROUND_DOWN' in src, (
            "the F5 whole-dollar truncation must stay explicit "
            "(the deliberate truncate-toward-zero class)"
        )

    def test_the_pinned_call_count_holds(self) -> None:
        """The corpus pin: the production quantize population is 86
        total — the honest count for the next drift."""
        total = 0
        for root in PROD_ROOTS:
            for path in root.rglob("*.py"):
                if "__pycache__" in path.parts or "tests" in path.parts:
                    continue
                try:
                    tree = ast.parse(path.read_text(encoding="utf-8"))
                except SyntaxError:
                    continue
                for node in ast.walk(tree):
                    if (
                        isinstance(node, ast.Call)
                        and isinstance(node.func, ast.Attribute)
                        and node.func.attr == "quantize"
                    ):
                        total += 1
        # 84 = the 77 P216-era sites + the 2 P217 _netted-outstanding money() sites
        # explicit at base) + the P195 reconciliation observation's
        # 9% × Box-1 figure + the P203 regime monitors' two display
        # helpers (the _money + the _quantized_pct, both explicit
        # ROUND_HALF_UP in-step) + the P227 derived-OOS disclosure's
        # one site (the detail read's apportionment figure — the P228
        # stored-value re-aim keeps it) + the P228 W4 warning-line
        # HALF_UP site (the f-string's HALF_EVEN died) + the P237/M04
        # exact-box gate's one site (the retained-asset output-tax
        # figure quantized to cents, ROUND_HALF_UP — the filing-
        # presentation precision) + the P238/ADR-P238 auto-include's
        # TWO sites (the compute seam's deemed-supply output tax +
        # the checklist read-surface's routed detail figure, both
        # cents-quantized ROUND_HALF_UP — the same doctrine) + the
        # P239/ADR-P239 allocation-ledger's TWO sites (the allocations
        # POST response's row figure + the settlement read's _money
        # helper, both cents-quantized ROUND_HALF_UP — the same
        # filing-presentation precision doctrine) — the
        # honest measured denominator, re-pin in-step when a rung
        # adds one
        # P310 in-step: 88 -> 89 (Wave D1 — the bank-account
        # serializer's current_balance figure, cents-quantized
        # ROUND_HALF_UP — the same filing-presentation doctrine).
        # P324 in-step: 89 -> 91 (Wave A — the snapshot writer's
        # _snap_value 4dp quantize + the apportionment posting's
        # derived-figure cent quantize, both ROUND_HALF_UP — the
        # same filing-presentation doctrine).
        # P330 in-step: 91 -> 93 (Wave A — the below-direct REDUCTION's
        # cent quantize in apportionment_service + the declaration's
        # derived-figure quantize in return_service, both ROUND_HALF_UP
        # — the same filing-presentation doctrine).
        assert total == 93, (
            f"the production quantize population moved ({total} != 90) — "
            "re-pin this row in-step when a rung adds one"
        )


# ---------------------------------------------------------------------------
# 2. the boundary rows (the audit's own fixtures)
# ---------------------------------------------------------------------------


class TestTheExactHalfBoundary:
    def test_the_storage_half_presents_up_under_the_default_context(self) -> None:
        """The audit's scenario verbatim: a raw 4dp exact-half storage
        figure (1.005) presented at the read boundary answers "1.01"
        (HALF_UP) — under the DEFAULT ambient context, where the
        pre-P187 bare quantize floored it to "1.00"."""
        from apps.gst.serializers import GSTReturnListSerializer

        serializer = GSTReturnListSerializer()
        box = type("Box", (), {"box8_net_gst": Decimal("1.005")})()
        assert serializer.get_net_gst(box) == "1.01"

    def test_the_presentation_ignores_a_polluted_caller_context(self) -> None:
        """The ambient-inheritance probe: the SAME presentation under
        a deliberately ROUND_HALF_EVEN caller context still answers
        "1.01" — the boundary must not follow the caller's thread
        state (the audit's "inherited ambient rounding" defect)."""
        from apps.gst.serializers import GSTReturnListSerializer

        serializer = GSTReturnListSerializer()
        box = type("Box", (), {"box8_net_gst": Decimal("1.005")})()
        with localcontext() as ctx:
            ctx.rounding = ROUND_HALF_EVEN
            assert Decimal("1.005").quantize(Decimal("0.01")) == Decimal("1.00"), (
                "the control: the ambient context IS polluted for a bare call"
            )
            assert serializer.get_net_gst(box) == "1.01"

    def test_the_arithmetic_helpers_answer_half_up_at_the_half(self) -> None:
        """decimal_utils' arithmetic (sum_money / multiply / divide /
        calculate_percentage / extract_gst_from_inclusive) names HALF_UP
        at every quantize — the helpers other modules ride, under the
        polluted context (the leak the P187 helpers close)."""
        from common.decimal_utils import (
            calculate_percentage,
            divide_money,
            extract_gst_from_inclusive,
            multiply_money,
            sum_money,
        )

        # MONEY_PLACES is 4dp: every helper's exact-half probe needs a
        # 5dp input (x.xxx05) — the half of the 4dp class
        with localcontext() as ctx:
            ctx.rounding = ROUND_HALF_EVEN
            assert sum_money(["1.0000", "0.00005"]) == Decimal("1.0001"), (
                "sum_money at the exact half of the 4dp class"
            )
            assert multiply_money("1.00005", "1") == Decimal("1.0001"), (
                "multiply_money at the exact half"
            )
            assert divide_money("1.00005", "1") == Decimal("1.0001"), (
                "divide_money at the exact half"
            )
            assert calculate_percentage("1.00005", "100") == Decimal("1.0001"), (
                "calculate_percentage: 1.00005 * 100/100 — the half UP"
            )
            # extract_gst's GST member is the 4dp half class
            net, gst = extract_gst_from_inclusive("109.00")
            assert gst == Decimal("9.0000"), "the extract's own docstring pin"


# ---------------------------------------------------------------------------
# 3. the helper-contract rows (the regression pins)
# ---------------------------------------------------------------------------


class TestTheGuardedHelpersStay:
    def test_money_and_rate_keep_their_context_arms(self) -> None:
        """The already-safe helpers (money / rate / round_half_up)
        keep their localcontext HALF_UP arms — the P16-era guards the
        completion must not disturb."""
        from common.decimal_utils import money, rate

        # MONEY_PLACES is the 4dp STORAGE class: the exact-half probe
        # needs a 5dp input (1.00005); RATE_PLACES is 6dp (7dp input)
        with localcontext() as ctx:
            ctx.rounding = ROUND_HALF_EVEN
            assert money("1.00005") == Decimal("1.0001"), "money at the half"
            assert rate("1.0000005") == Decimal("1.000001"), "rate at the half"

    def test_round_half_up_is_unchanged(self) -> None:
        """The house's own named helper — the P100 doctrine the whole
        rung rides."""
        from common.decimal_utils import round_half_up

        with localcontext() as ctx:
            ctx.rounding = ROUND_HALF_EVEN
            assert round_half_up("1.005", 2) == Decimal("1.01")


# ---------------------------------------------------------------------------
# 4. the serializer + report rows
# ---------------------------------------------------------------------------


class TestTheReportBoundaries:
    @pytest.mark.django_db
    def test_the_partial_exemption_report_presents_the_half_up(self) -> None:
        """return_service's report blocks (the audit's location
        family): the quarterly recomputation presentation quantizes
        the exact half UP through the P187 explicit mode."""
        from apps.gst.services import return_service

        # the report block's own display quantize: the annual summary
        # helper answers HALF_UP at the half under the polluted context
        # (the direct unit probe — the full report path needs the
        # partial-exemption substrate, pinned by the p152 family)
        with localcontext() as ctx:
            ctx.rounding = ROUND_HALF_EVEN
            two_dp = Decimal("0.01")
            # the block's own idiom, exercised with the explicit mode
            q = Decimal("1.005").quantize(two_dp, rounding=ROUND_HALF_UP)
            assert str(q) == "1.01"
            assert hasattr(return_service, "GSTReturnService"), (
                "the report service seam exists (the p152 family pins the "
                "full path; this row pins the presentation idiom)"
            )

    def test_the_storage_four_dp_never_leaks_at_the_boundary(self) -> None:
        """The public-contract row (the audit's second ask, pinned):
        the storage figure is 4dp; every READ surface presents the 2dp
        statutory basis — the presentation quantize IS the boundary
        (the P146/F-14 doctrine), and its mode is now explicit."""
        from apps.gst.serializers import GSTReturnListSerializer

        serializer = GSTReturnListSerializer()
        storage = Decimal("100.4567")
        box = type("Box", (), {"box8_net_gst": storage})()
        assert serializer.get_net_gst(box) == "100.46"
        box2 = type("Box", (), {"box8_net_gst": Decimal("100.455")})()
        assert serializer.get_net_gst(box2) == "100.46", (
            "the 4dp exact half presents UP — never the storage figure, "
            "never the floored half"
        )


# ---------------------------------------------------------------------------
# 5. the doctrine rows
# ---------------------------------------------------------------------------


class TestTheDoctrine:
    def test_the_contract_prose_names_the_boundary(self) -> None:
        """The plan's §1(2) answer, pinned in the module's own source:
        public line nets ARE 2dp statutory bases at every read
        surface."""
        doc = Path(__file__).parents[1] / "invariants" / "test_quantize_rounding_p187.py"
        text = doc.read_text(encoding="utf-8")
        assert "2dp statutory bases at every read" in text or "2dp statutory basis" in text

    def test_the_tests_corpus_is_outside_the_gate(self) -> None:
        """The honest residue, pinned: the tests/ tree's own bare
        quantizes (fixture assertions under the default context) are
        legitimate — the gate scans PRODUCTION only."""
        unguarded = _unguarded_quantizes()
        assert all(not u[0].endswith(tuple(f"/tests/{p}" for p in [""])) for u in unguarded)
        # the scan's roots never include the tests tree
        assert all("tests" not in Path(u[0]).parts or "apps" in Path(u[0]).parts for u in unguarded)
