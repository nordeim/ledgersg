"""
GST Calculation service for LedgerSG.

Handles all GST calculations including:
- Line-level GST calculation
- BCRS deposit exemption
- Document totals
- Rounding per IRAS standards
"""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, TypedDict
from uuid import UUID

from common.decimal_utils import money
from common.exceptions import ValidationError


class LineGstResult(TypedDict):
    """P167: the line-GST result's honest per-key shape — the three
    monetary keys are ALWAYS Decimal at runtime; only the exemption
    flag is bool. The old `dict[str, Decimal | bool]` union conflated
    all four keys and made every downstream `.quantize()` a
    union-attr error."""

    net_amount: Decimal
    gst_amount: Decimal
    total_amount: Decimal
    is_bcrs_exempt: bool


class GSTCalculationService:
    """Service class for GST calculations.

    P155/L-06 (audit 1): the silent-default constant is RETIRED — this
    class holds NO ``DEFAULT_GST_RATE``. A line without a rate is the
    caller's statement, never the service's invention: name a rate
    per line ("rate": 0 for zero-rated supplies) or pass an explicit
    ``default_rate``. A wrong rate is worse than an error (B-3/H-04).
    """

    @staticmethod
    def calculate_line_gst(
        amount: Decimal, rate: Decimal, is_bcrs_deposit: bool = False, rounding: int = 2
    ) -> LineGstResult:
        """
        Calculate GST for a single line item.

        Singapore IRAS rules:
        - GST is calculated per line and rounded to 2 decimal places
        - BCRS (beverage container) deposits are GST exempt

        Args:
            amount: Line amount (excluding GST)
            rate: GST rate (e.g., 0.09 for 9%)
            is_bcrs_deposit: Whether this is a BCRS deposit
            rounding: Decimal places for rounding (default: 2)

        Returns:
            Dictionary with gst_amount, total_amount, net_amount
        """
        amount = money(amount)

        # BCRS deposits are GST exempt
        if is_bcrs_deposit:
            return {
                "net_amount": amount,
                "gst_amount": Decimal("0.00"),
                "total_amount": amount,
                "is_bcrs_exempt": True,
            }

        # Calculate GST
        # P201 (audits 2026-12-12_3 N-2 / _5 R5-L2 / _7 R3-N2): a
        # NEGATIVE rate is a data fault (a minus-sign slip, a
        # mis-seeded code row), never a zero-rated line — the pre-fix
        # ``else`` arm made it indistinguishable from rate=0 on every
        # line, document, journal posting and F5 box downstream. The
        # typed refusal surfaces at the calculation seam.
        if rate is not None and rate < 0:
            raise ValidationError(
                f"The GST rate {rate} is negative — a tax rate below zero "
                "is a data fault, not a zero-rated line. Fix the rate "
                "(the tax-code row or the line entry) and retry.",
                code="gst_rate_negative",
            )
        if rate and rate > 0:
            # P13/B-2: the quantum must be the rounding-place unit —
            # Decimal("0.01") for rounding=2 (IRAS cent-level rounding).
            # The old expression Decimal(f"0.{('0' * rounding)}1") built
            # 0.001 for rounding=2 — one decimal place too fine, leaking
            # mil-level GST amounts (100.05 × 0.09 → 9.005) into lines,
            # totals, journal postings and F5 boxes.
            quantum = Decimal(1).scaleb(-rounding)
            gst_amount = (amount * rate).quantize(quantum, rounding=ROUND_HALF_UP)
        else:
            gst_amount = Decimal("0.00")

        total_amount = amount + gst_amount

        result: LineGstResult = {
            "net_amount": amount,
            "gst_amount": gst_amount,
            "total_amount": total_amount,
            "is_bcrs_exempt": False,
        }
        return result

    @staticmethod
    def calculate_document_gst(
        lines: list[dict[str, Any]], default_rate: Decimal | None = None
    ) -> dict[str, Any]:
        """
        Calculate GST for a document with multiple lines.

        P155/L-06 (audit 1's "remove the silent default"): a rate-less
        line is REFUSED with the typed ``gst_rate_missing`` when no
        explicit ``default_rate`` was supplied — the pure-arithmetic
        preview contract is OPT-IN, never silent. Lines with an
        explicit rate — including ``"rate": 0`` (zero-rated) — are
        unchanged.

        Args:
            lines: List of line dictionaries with:
                - amount: Line amount
                - rate: GST rate (optional; REQUIRED when no default_rate)
                - is_bcrs_deposit: Whether BCRS exempt
            default_rate: Opt-in default GST rate for lines without
                one; None (the default) refuses a rate-less line.

        Returns:
            Document totals with breakdown

        Raises:
            ValidationError: code ``gst_rate_missing`` — a line carried
                no rate and no default was supplied.
        """
        total_net = Decimal("0.00")
        total_gst = Decimal("0.00")
        total_amount = Decimal("0.00")
        bcrs_total = Decimal("0.00")

        line_results = []

        for index, line in enumerate(lines):
            amount = money(line.get("amount", 0))
            # P155/L-06: the rate-less line's refusal — the silent 9%
            # fallback is gone. The line is named (its id when present,
            # its 1-based position otherwise) and the remedy rides the
            # message (the P154 claim-gate refusal class).
            line_rate = line.get("rate")
            if line_rate is None:
                if default_rate is None:
                    line_name = line.get("id") or f"line {index + 1}"
                    raise ValidationError(
                        f"{line_name} has no GST rate and no default_rate was "
                        f"supplied — name a rate per line (\"rate\": \"0\" for "
                        f"zero-rated supplies) or pass an explicit "
                        f"default_rate. The silent 9% fallback was removed: "
                        f"a wrong rate is worse than an error.",
                        code="gst_rate_missing",
                    )
                line_rate = default_rate
            rate = Decimal(str(line_rate))
            is_bcrs = line.get("is_bcrs_deposit", False)

            result = GSTCalculationService.calculate_line_gst(
                amount=amount, rate=rate, is_bcrs_deposit=is_bcrs
            )

            line_results.append(
                {
                    "line_id": line.get("id"),
                    "net_amount": str(result["net_amount"]),
                    "gst_amount": str(result["gst_amount"]),
                    "total_amount": str(result["total_amount"]),
                    "is_bcrs_exempt": result["is_bcrs_exempt"],
                }
            )

            total_net += result["net_amount"]
            total_gst += result["gst_amount"]
            total_amount += result["total_amount"]

            if result["is_bcrs_exempt"]:
                bcrs_total += result["net_amount"]

        return {
            "lines": line_results,
            "summary": {
                # P179 (audit report 2's M-06): the summary quantizes
                # name their rounding mode — the house money() HALF_UP
                # convention (the pre-P179 bare quantizes inherited the
                # ambient context's ROUND_HALF_EVEN, so a raw 4dp exact
                # half — 1.005 — floored to 1.00 instead of the house's
                # 1.01).
                "total_net": str(
                    total_net.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                ),
                "total_gst": str(
                    total_gst.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                ),
                "total_amount": str(
                    total_amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                ),
                "bcrs_exempt_total": str(
                    bcrs_total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                ),
                "taxable_amount": str(
                    (total_net - bcrs_total).quantize(
                        Decimal("0.01"), rounding=ROUND_HALF_UP
                    )
                ),
            },
        }

    @staticmethod
    def get_f5_box_amounts(org_id: UUID, period_start: str, period_end: str) -> dict[str, Any]:
        """
        Calculate F5 form box amounts for a period.

        Aggregates posted documents against the tax codes' IRAS F5 box
        mapping columns (f5_supply_box / f5_purchase_box / f5_tax_box),
        honouring is_claimable for input tax and is_reverse_charge for Box 14.

        Box convention (matches gst.return columns, the DB CHECK constraints
        and IRAS):
            Box 1 = standard-rated supplies      Box 6 = output tax due
            Box 2 = zero-rated supplies          Box 7 = input tax claimed
            Box 3 = exempt supplies              Box 8 = Box 6 - Box 7
            Box 4 = Box 1 + Box 2 + Box 3       Box 13 = the P&L revenue (P183)
            Box 5 = total taxable purchases      Box 14 = reverse charge

        P183 (audit 2's H-03 / audit 1's AUD-06, ADR-P183): Box 13 is
        the period's P&L operating revenue — the GL journal read on
        REVENUE-typed accounts (base_credit - base_debit, entry_date
        within the window) — NOT the document-sum. The pre-P183
        document-sum survives as the disclosed reconciliation basis
        (``box13_document_basis``) + the variance
        (``box13_gl_variance``); the supply-side boxes (1-8, 14) keep
        the document basis — one return, two statutes.

        Period basis (P108, R1-M-04): the statutory tax point —
        COALESCE(tax_point_date, document_date) — the IRAS earlier-of
        rule (invoice issuance or payment receipt). NULL tax points
        (pre-P108 rows) keep the document_date basis. The schema twin
        gst.compute_f5_return carries the same basis (one
        implementation basis, one truth).

        Args:
            org_id: Organisation ID
            period_start: Period start date (YYYY-MM-DD)
            period_end: Period end date (YYYY-MM-DD)

        Returns:
            F5 box amounts dictionary
        """
        from django.db import connection

        # One query over document lines joined to their documents and tax
        # codes. Sales documents feed the supply/output side; purchase
        # documents feed the purchase/input side. VOID and DRAFT documents
        # are excluded; BCRS deposit lines are out of scope for GST.
        #
        # P95/A01: the boxes aggregate the SGD base columns
        # (base_line_amount / base_gst_amount — stamped at approval by
        # the FX posting basis, journal_service's P82 block) — never the
        # document-currency columns. IRAS requires the return in SGD;
        # the pre-P95 query summed line_amount/gst_amount, mixing the
        # document currency into every box for FX documents and
        # diverging from the SQL function gst.compute_f5_return (which
        # already read the base columns — two implementations, two
        # truths). The COALESCE(NULLIF(base, 0), line) shape keeps the
        # legacy/unstamped row (pre-P82 or direct-created test rows —
        # SGD documents whose base equals the line) reading the line
        # column, which is identical for SGD documents.
        #
        # P11/H-3: only POSTING document types count — quotes and purchase
        # orders never post GL entries, so they must not feed statutory
        # boxes (a converted quote reaches APPROVED with the same lines as
        # its converted invoice — without this filter, F5 double-counts).
        # Credit notes net their boxes (IRAS: the return reports supplies
        # NET of credit notes issued in the period) — computed below via
        # the sign column. P158 (audit 1's L-08): the buyer's
        # PURCHASE_DEBIT_NOTE joins the netting set — the IRAS
        # "Invoicing Customers" confirmation (2026-11-02): a debit note
        # is issued "to a supplier from whom credit is due" and "must
        # show the same details required for credit notes", so it nets
        # purchases exactly like a credit note; the SELLER's
        # SALES_DEBIT_NOTE keeps the additive direction (P11/C-1).
        posting_types = (
            "SALES_INVOICE",
            "SALES_CREDIT_NOTE",
            "SALES_DEBIT_NOTE",
            "PURCHASE_INVOICE",
            "PURCHASE_CREDIT_NOTE",
            "PURCHASE_DEBIT_NOTE",
        )
        placeholders = ", ".join(["%s"] * len(posting_types))
        # P32/BE-P32-H1 (S608, documented false positive): the f-string
        # interpolates ONLY the %s placeholder list built from the
        # module-constant posting_types tuple; every value flows through
        # the params list — no user input reaches the SQL text.
        # P32/BE-P32-H1 (S608, documented false positive): the f-string
        # interpolates ONLY the %s placeholder list built from the
        # module-constant posting_types tuple; every value flows through
        # the params list — no user input reaches the SQL text. The
        # suppression lives in pyproject.toml per-file-ignores (the
        # diagnostic anchors mid-string, beyond a noqa comment's reach).
        query = f"""
            SELECT
                tc.f5_supply_box,
                tc.f5_purchase_box,
                tc.f5_tax_box,
                tc.is_claimable,
                tc.is_reverse_charge,
                tc.is_residual_input_tax,
                tc.is_reg33_exempt,
                CASE WHEN d.document_type::text LIKE 'PURCHASE%%'
                     THEN 'PURCHASE' ELSE 'SALES' END AS side,
                CASE WHEN d.document_type::text LIKE '%%CREDIT_NOTE'
                          OR d.document_type::text = 'PURCHASE_DEBIT_NOTE'
                     THEN -1 ELSE 1 END AS sign,
                SUM(COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)) AS total_amount,
                SUM(COALESCE(NULLIF(dl.base_gst_amount, 0), dl.gst_amount)) AS total_gst,
                COUNT(*) FILTER (
                    WHERE COALESCE(dl.base_line_amount, 0) = 0
                      AND COALESCE(dl.line_amount, 0) <> 0
                ) AS legacy_fallback_rows
            FROM invoicing.document_line dl
            JOIN invoicing.document d ON d.id = dl.document_id
            JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
            WHERE d.org_id = %s
                AND COALESCE(d.tax_point_date, d.document_date) BETWEEN %s AND %s
                AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
                AND d.document_type IN ({placeholders})
                AND COALESCE(dl.is_bcrs_deposit, FALSE) = FALSE
            GROUP BY 1, 2, 3, 4, 5, 6, 7, 8, 9
        """

        with connection.cursor() as cursor:
            cursor.execute(query, [str(org_id), period_start, period_end, *posting_types])
            rows = cursor.fetchall()

        # P163 (the typing slice): the F5 boxes' honest shape — Decimal
        # amounts per box + the ONE int disclosure counter (the P120
        # legacy_fallback_rows). The value union is the truth; the
        # payload build below already splits on it.
        boxes: dict[str, Decimal | int] = {
            "box1": Decimal("0.00"),
            "box2": Decimal("0.00"),
            "box3": Decimal("0.00"),
            "box4": Decimal("0.00"),
            "box5": Decimal("0.00"),
            "box6": Decimal("0.00"),
            "box7": Decimal("0.00"),
            "box8": Decimal("0.00"),
            "box13": Decimal("0.00"),
            # P183 (ADR-P183): the disclosed reconciliation pair — the
            # pre-P183 document-sum basis + the GL-figure variance (the
            # P120 legacy_fallback_rows disclosure pattern).
            "box13_document_basis": Decimal("0.00"),
            "box13_gl_variance": Decimal("0.00"),
            # P226 (LSG10-L03, the 2026-12-16 report 2): the
            # out-of-scope document-sum — the KNOWN reconciling item.
            # An OS supply is revenue the GL read (Box 13's own basis)
            # includes but NO F5 supply box can carry: explained
            # divergence, subtracted before the variance so the P208
            # REVIEWED-forcing gate never fires on an out-of-scope-only
            # period (the audit's live false positive).
            "box13_out_of_scope": Decimal("0.00"),
            "box14": Decimal("0.00"),
            # P109 (v1.2.17): the residual input-tax pool — the raw
            # two-truths figure the return-level standard method
            # apportions (a residual code is is_claimable = FALSE, so
            # raw Box 7 never includes it — the fail-closed posture)
            "residual_input_tax": Decimal("0.00"),
            # P156 (v1.2.42, audit 1's M-09): the regulation-33 portion
            # of the exempt supplies — the ES33/ESN33 catalogue split
            # (P123) the standard method's numerator consumes when the
            # Regulation 35 Test passes (IRAS Partial Exemption guide
            # (9th ed.), paras 4.1-4.2 + 7.1(d)(i)). Box 3 keeps EVERY
            # exempt supply (the F5 box rule); this figure rides its own
            # column.
            "exempt_reg33": Decimal("0.00"),
            # P120 (audit 2 H-02): the FX-fallback disclosure — the
            # count of contributing rows whose base amount is missing
            # while the line amount is non-zero (the rows the
            # transaction-currency COALESCE fallback reads). DISCLOSURE
            # ONLY — the fallback arithmetic is unchanged.
            "legacy_fallback_rows": 0,
        }

        for (
            supply_box,
            purchase_box,
            tax_box,
            is_claimable,
            is_reverse_charge,
            is_residual,
            is_reg33,
            side,
            sign,
            amount,
            gst_amount,
            fallback_rows,
        ) in rows:
            amount = Decimal(str(amount or 0)) * sign
            gst_amount = Decimal(str(gst_amount or 0)) * sign
            boxes["legacy_fallback_rows"] += int(fallback_rows or 0)  # the int counter

            if side == "SALES":
                # Supplies feed Boxes 1/2/3 (net amounts, excluding GST)
                if supply_box in (1, 2, 3):
                    boxes[f"box{supply_box}"] += amount
                    # P183 (ADR-P183): the sales-side document
                    # aggregation feeds the DISCLOSED reconciliation
                    # basis — Box 13 itself is the GL read (below). The
                    # pre-P183 behaviour is preserved verbatim on this
                    # key: the document-sum the characterization suites
                    # pin.
                    boxes["box13_document_basis"] += amount
                    # P156 (audit 1's M-09): the reg-33 portion of the
                    # exempt supplies (the ES33 lines) — the sign column
                    # nets credit notes identically to Box 3.
                    if supply_box == 3 and is_reg33:
                        boxes["exempt_reg33"] += amount
                elif supply_box is None:
                    # P226 (LSG10-L03): the OOS family — SALES-side rows
                    # whose tax code carries NO supply box (out of scope
                    # of the GST system). Revenue to the GL, invisible to
                    # the F5 boxes: the KNOWN reconciling item, netted
                    # with the same sign convention the basis carries
                    # (credit notes net it identically).
                    boxes["box13_out_of_scope"] += amount
                # Output tax feeds Box 6 via the tax-box mapping
                if tax_box == 6:
                    boxes["box6"] += gst_amount
            else:
                # Purchases feed Box 5 (total taxable purchases)
                if purchase_box == 5:
                    boxes["box5"] += amount
                # Input tax feeds Box 7 only when claimable (IRAS: blocked
                # and denied input tax — is_claimable = FALSE — never enters
                # Box 7 even though the purchase itself counts in Box 5)
                if tax_box == 7 and is_claimable:
                    boxes["box7"] += gst_amount
                # P109 (v1.2.17): the residual pool — the mixed-use codes'
                # GST, apportioned at the return level by the standard
                # method (never claimed by code — is_claimable = FALSE)
                if is_residual:
                    boxes["residual_input_tax"] += gst_amount
                # Reverse charge supplies (Box 14)
                if is_reverse_charge:
                    boxes["box14"] += amount
                    # P95/A02: IRAS states the Box 14 value is also
                    # included in Box 1 (supplies), and the RC output tax
                    # is accounted in Box 6 — the pre-P95 shape fed
                    # Boxes 5/7/14 only, understating Box 8 by the full
                    # RC GST amount for an RC business.
                    boxes["box1"] += amount
                    boxes["box6"] += gst_amount
                    # P106/M-01: Box 13 is REVENUE — a reverse-charged
                    # PURCHASE is not revenue and must not feed it. The
                    # pre-P106 branch carried `box13 += amount` here, so a
                    # period containing only an RC purchase reported
                    # phantom revenue (the GL↔F5 invariant pins the tie-out).

        # Derived boxes — the DB CHECKs (chk_box4_total, chk_box8_net)
        # enforce these identities for anything above DRAFT status.
        boxes["box4"] = boxes["box1"] + boxes["box2"] + boxes["box3"]
        boxes["box8"] = boxes["box6"] - boxes["box7"]

        # P183 (ADR-P183): Box 13 is the P&L operating revenue — the GL
        # journal read on REVENUE-typed accounts (the SGD base columns,
        # the entry date within the window). The IRAS exclusions ride the
        # COA: the type-7 OTHER_INCOME family (grants, disposal gains)
        # and the asset/liability families never feed it; journal-only
        # revenue (manual journals crediting revenue accounts — accruals,
        # year-end adjustments) IS included — the P&L truth the
        # document-sum can never see. The document-sum survives as the
        # disclosed reconciliation basis; the variance is the honest
        # divergence between the two bases (journal-only revenue,
        # non-REVENUE document lines, the tax-point/entry-date window
        # difference, void reversals landing in a later period).
        gl_revenue = GSTCalculationService._gl_revenue(
            org_id, period_start, period_end
        )
        boxes["box13"] = gl_revenue
        # P226 (LSG10-L03): the variance is the UNEXPLAINED divergence —
        # the OOS revenue is explained (a statutory non-supply that is
        # still P&L revenue), subtracted before the variance the P208
        # gate consumes. Real reconciliation gaps (journal-only revenue,
        # non-REVENUE document lines, window differences) still read.
        boxes["box13_gl_variance"] = (
            gl_revenue
            - boxes["box13_document_basis"]
            - boxes["box13_out_of_scope"]
        )

        # P120: the fallback count is an int — it rides alongside the
        # money strings, never through the 2-dp quantize
        payload: dict[str, str | int] = {}
        for box, value in boxes.items():
            if box == "legacy_fallback_rows":
                payload[box] = int(value)
                continue
            # P163: the per-box values are Decimal by construction —
            # the claim explicit at the quantize boundary.
            # P179 (M-06): the rounding mode names the house HALF_UP —
            # the public box-string boundary never inherits the ambient
            # context's rounding.
            assert isinstance(value, Decimal), f"box {box} is not a Decimal"
            payload[box] = str(
                value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            )
        return payload

    @staticmethod
    def _gl_revenue(org_id: UUID, period_start: str, period_end: str) -> Decimal:
        """The period's P&L operating revenue (P183 / ADR-P183).

        ONE query over the journal lines posted to REVENUE-typed
        accounts, netted ``base_credit - base_debit`` (the SGD base
        columns — IRAS: the return is in SGD), the entry date within
        the F5 window. The account-type resolution honours BOTH shapes
        the chart carries: the seeded FK (``coa.account_type_id`` ->
        ``coa.account_type.code``) and the ORM ``account_type`` VARCHAR
        (``COALESCE``). The IRAS exclusions ride the COA by
        construction — the type-7 OTHER_INCOME family (grants,
        disposal gains) and the asset/liability families never match;
        journal-only revenue (manual journals crediting revenue
        accounts) is included — the P&L truth the document-sum can
        never see. Reversal entries post contra legs on the same
        accounts, so the window sum nets them; credit notes post
        Dr REVENUE (the P11/C-1 shape) and net identically.

        Args:
            org_id: Organisation ID
            period_start: Period start date (YYYY-MM-DD)
            period_end: Period end date (YYYY-MM-DD)

        Returns:
            The period's operating revenue as a Decimal (0 when the
            books carry no revenue postings in the window).
        """
        from django.db import connection

        query = """
            SELECT COALESCE(SUM(jl.base_credit - jl.base_debit), 0)
            FROM journal.line jl
            JOIN journal.entry je ON je.id = jl.entry_id
            JOIN coa.account a ON a.id = jl.account_id
            LEFT JOIN coa.account_type at ON at.id = a.account_type_id
            WHERE je.org_id = %s
                AND je.entry_date BETWEEN %s AND %s
                AND COALESCE(at.code, a.account_type) = 'REVENUE'
        """
        with connection.cursor() as cursor:
            cursor.execute(query, [str(org_id), period_start, period_end])
            row = cursor.fetchone()
        return Decimal(str(row[0] if row and row[0] is not None else 0))

    # ------------------------------------------------------------------
    # P109 (v1.2.17) — the partial-exemption apportionment (the standard
    # method). Statutory basis re-verified 2026-12-07 against the IRAS
    # e-Tax Guide "GST: Partial Exemption and Input Tax Recovery"
    # (6th ed.): residual input tax (para 2.4 — "input tax that cannot
    # be directly identified as incurred in the making of either
    # taxable or exempt supplies") is apportioned by
    # (Value of taxable supplies / Value of total supplies), the ratio
    # "rounded off to the nearest whole number" (para 7.2); the De
    # Minimis rule (reg 28, para 3.2): the total value of exempt
    # supplies does not exceed an average of $40,000 a month AND 5% of
    # the total taxable+exempt supplies. Mirrored statement-for-
    # statement by the SQL twin gst.compute_f5_return (two truths, one
    # basis).
    # ------------------------------------------------------------------

    @staticmethod
    def compute_apportionment(
        taxable: Decimal, exempt: Decimal, residual: Decimal
    ) -> tuple[int | None, Decimal]:
        """The standard method: the recovery rate and the apportioned
        residual input tax.

        Args:
            taxable: the period's taxable supplies (standard + zero
                rated — Box 1 + Box 2)
            exempt: the period's exempt supplies (Box 3)
            residual: the period's residual input-tax pool

        Returns:
            (rate, apportioned) — the WHOLE-percent rate (IRAS para
            7.2: "rounded off to the nearest whole number"; the guide's
            own worked examples: 95%, 86.48% -> 86%) and the claimable
            portion (residual x rate/100, the 2-dp money quantum).
            rate is None when total supplies are zero: no supplies, no
            attribution basis (fail-closed — nothing is claimable).
        """
        total = taxable + exempt
        if total <= 0:
            return None, Decimal("0.00")
        rate = int(
            (taxable / total * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        )
        apportioned = (residual * Decimal(rate) / 100).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        return rate, apportioned

    # IRAS reg 28 (para 3.2): the exempt-supply thresholds — an average
    # of $40,000 a month over the period AND 5% of the total taxable +
    # exempt supplies ("does not exceed" — the boundary satisfies).
    DE_MINIMIS_MONTHLY_EXEMPT = Decimal("40000")
    DE_MINIMIS_RATIO = Decimal("0.05")

    @staticmethod
    def compute_de_minimis(
        exempt: Decimal,
        taxable: Decimal,
        period_start: date,
        period_end: date,
    ) -> bool:
        """The reg-28 De Minimis flag — DISCLOSURE ONLY, never an
        auto-claim: satisfying the rule lets a business claim ALL input
        tax (including exempt-attributable), but the longer-period test
        (the guide's para 8) and the reg 26/27 exclusions are operator
        determinations — the box-override path (with the REVIEWED gate)
        is the filing remedy, and the computed Box 7 keeps the
        apportioned figure.
        """
        if exempt <= 0:
            return False
        total = taxable + exempt
        if total <= 0:
            return False
        months = (
            (period_end.year - period_start.year) * 12
            + (period_end.month - period_start.month)
            + 1
        )
        monthly_average = exempt / Decimal(max(months, 1))
        ratio = exempt / total
        return (
            monthly_average <= GSTCalculationService.DE_MINIMIS_MONTHLY_EXEMPT
            and ratio <= GSTCalculationService.DE_MINIMIS_RATIO
        )


def calculate_gst_summary(
    net_amount: Decimal,
    gst_rate: Decimal,
    is_bcrs_deposit: bool = False,
) -> tuple[Decimal, Decimal, Decimal]:
    """
    Convenience function for GST calculation.

    P155/L-06: the rate is an EXPLICIT argument — the silent-default
    constant this signature once leaned on is retired (the function
    has no callers; the explicit rate is the honest contract).

    Args:
        net_amount: Amount before GST
        gst_rate: GST rate (required, e.g. Decimal("0.09") for 9%)
        is_bcrs_deposit: Whether BCRS exempt

    Returns:
        Tuple of (net_amount, gst_amount, total_amount)
    """
    result = GSTCalculationService.calculate_line_gst(
        amount=net_amount, rate=gst_rate, is_bcrs_deposit=is_bcrs_deposit
    )

    # P163: the envelope's Decimal entries — the bool rides the 4th key
    # only; the isinstance reads make the tuple's claim explicit.
    net = result["net_amount"]
    gst = result["gst_amount"]
    total = result["total_amount"]
    assert isinstance(net, Decimal) and isinstance(gst, Decimal) and isinstance(total, Decimal)
    return (net, gst, total)
