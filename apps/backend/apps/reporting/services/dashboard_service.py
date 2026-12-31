"""
Dashboard service for LedgerSG.

TDD Implementation - Dashboard Real Calculations
Phase 3: Production Ready (TDD)
Phase 4: Redis Caching (TDD)
"""

import logging
from datetime import date, timedelta
from decimal import Decimal
from typing import Any
from uuid import UUID

from django.core.cache import cache
from django.db.models import F, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone

from apps.core.models import (
    BankAccount,
    FiscalYear,
    GSTReturn,
    InvoiceDocument,
    Organisation,
    Payment,
)
from common.decimal_utils import money

logger = logging.getLogger(__name__)


class DashboardService:
    """Service for dashboard data aggregation with real database queries and Redis caching."""

    GST_THRESHOLD_LIMIT = Decimal("1000000.00")
    GST_THRESHOLD_SAFE = Decimal("0.70")
    GST_THRESHOLD_WARNING = Decimal("0.90")
    CACHE_TIMEOUT = 300  # 5 minutes

    def _get_cache_key(self, org_id: str, today: date | None = None) -> str:
        """Generate cache key for dashboard data.

        P228 (W6): the optional ``today`` anchor rides the key — an
        injected-anchor compute lives in its own keyspace
        (``dashboard:{org_id}:{iso}``) and can never poison the
        production row. ``today=None`` (every production caller)
        keeps the byte-identical legacy key — no deploy-time
        invalidation.
        """
        if today is None:
            return f"dashboard:{org_id}"
        return f"dashboard:{org_id}:{today.isoformat()}"

    def invalidate_dashboard_cache(self, org_id: str) -> None:
        """Invalidate dashboard cache for organization."""
        cache_key = self._get_cache_key(org_id)
        cache.delete(cache_key)
        logger.info(f"Invalidated dashboard cache for org:{org_id}")

    def get_dashboard_data(self, org_id: str, today: date | None = None) -> dict[str, Any]:
        """
        Get dashboard data with 5-minute Redis caching.

        Phase 4 TDD Implementation - Uses cache with fallback to database queries.

        P227 (V6): the optional ``today`` anchor makes the date-dependent
        surfaces (the filing-deadline alert) testable — the
        ``current_prescribed_period`` precedent; production callers omit
        it and get the SGT date line.
        """
        # Try to get from cache
        cache_key = self._get_cache_key(org_id, today)
        try:
            cached_data: dict[str, Any] | None = cache.get(cache_key)
            if cached_data is not None:
                logger.debug(f"Cache hit for dashboard:{org_id}")
                return cached_data
        except Exception as e:  # noqa: BLE001 — a cache-backend failure must serve the DB compute (fail-open); the warning carries the cause
            logger.warning("Cache get failed for org %s: %s", org_id, e)

        logger.debug(f"Cache miss for dashboard:{org_id}")

        # Compute from database
        data = self._compute_dashboard_data(org_id, today)

        # Cache for 5 minutes
        try:
            cache.set(cache_key, data, timeout=self.CACHE_TIMEOUT)
            logger.debug(f"Cached dashboard data for org:{org_id}")
        except Exception as e:  # noqa: BLE001 — a cache.set failure must never fail the dashboard answer (the DB compute stands)
            logger.warning("Failed to cache dashboard data: %s", e)

        return data

    def _compute_dashboard_data(self, org_id: str, today: date | None = None) -> dict[str, Any]:
        """
        Compute dashboard data from database (original logic).

        Phase 3 TDD Implementation - Uses real database queries.
        """
        try:
            org_uuid = UUID(org_id) if isinstance(org_id, str) else org_id
        except (ValueError, TypeError):
            logger.error(f"Invalid org_id: {org_id}")
            return self._get_empty_dashboard()

        if today is None:
            today = timezone.localdate()

        # P226 (LSG10-M06, the 2026-12-16 report 2): the prescribed-period
        # truth — the org's OWN filing frequency + prescribed offset
        # through the same anchor arithmetic create_return_periods
        # carries (the single source of truth). The pre-P226 block
        # hard-coded calendar quarters + a day-30 due date from today
        # alone — wrong for every monthly filer, every staggered-quarter
        # registrant (Dec–Feb, P111) and every 31-day due month.
        from apps.gst.services.return_service import GSTReturnService

        try:
            org_row = Organisation.objects.get(id=org_uuid)
            period_start, period_end, filing_due_date = GSTReturnService.current_prescribed_period(
                org_row.gst_filing_frequency,
                org_row.gst_prescribed_offset_months,
                today,
            )
        except Organisation.DoesNotExist:
            return self._get_empty_dashboard()
        days_remaining = (filing_due_date - today).days

        try:
            fiscal_year = FiscalYear.objects.filter(org_id=org_uuid, is_closed=False).first()

            gst_result = self.calculate_gst_liability(org_id, period_start, period_end)

            revenue_mtd = self.query_revenue_mtd(org_id, today)
            revenue_ytd = (
                self.query_revenue_ytd(org_id, str(fiscal_year.id))
                if fiscal_year
                else Decimal("0.0000")
            )

            outstanding_receivables = self.query_outstanding_receivables(org_id)
            outstanding_payables = self.query_outstanding_payables(org_id)
            cash_on_hand = self.calculate_cash_on_hand(org_id)

            threshold_status = self.query_gst_threshold_status(org_id)
            compliance_alerts = self.generate_compliance_alerts(org_id, today)

            invoice_counts = self._get_invoice_counts(org_uuid)

            gst_payable = gst_result.get("net_gst", Decimal("0.0000"))

            # P286/E1 (report 5's L-03 registered arm): the UNFILED
            # liability — the sum of box18 over the org's unfiled-
            # computed returns (COMPUTED/REVIEWED; FILED/AMENDED are
            # the filed family, DRAFT carries no computation, EXPIRED
            # is the F7 tombstone). The current-period Box 8 stays
            # the card's own value; this sibling line answers the
            # audit's exhibit — a dashboard reading 0.00 while an
            # unfiled computed return accrues penalties.
            #
            # P287/B2 (the P286 self-audit's M-2): return_type bounds
            # to F5/F8 — an unfiled F7 correction carries the
            # corrected FULL-PERIOD box18, so beside its FILED F5 it
            # would overstate by the whole period (the correction's
            # delta accounting belongs to the amendment flow's own
            # disclosures, never a gross-liability card).
            #
            # P287/B3 (the self-audit's L-1): period_end bounds to
            # BEFORE the current prescribed period began — the
            # current period's own COMPUTED preview is the card's
            # Box 8 story (the same current_prescribed_period anchor
            # this method rides at the top), never a second
            # presentation in the sibling line.
            unfiled_liability = (
                GSTReturn.objects.filter(
                    org_id=org_uuid,
                    status__in=("COMPUTED", "REVIEWED"),
                    return_type__in=("F5", "F8"),
                    period_end__lt=period_start,
                ).aggregate(
                    total=Coalesce(
                        Sum("box18_net_gst_copy"), Decimal("0.0000")
                    )
                )["total"]
                or Decimal("0.0000")
            )

            return {
                "gst_payable": str(gst_payable),
                "gst_payable_display": self._format_display(gst_payable),
                "unfiled_gst_liability": str(unfiled_liability),
                "unfiled_gst_liability_display": self._format_display(
                    unfiled_liability
                ),
                "outstanding_receivables": self._format_display(outstanding_receivables),
                "outstanding_payables": self._format_display(outstanding_payables),
                "revenue_mtd": self._format_display(revenue_mtd),
                "revenue_ytd": self._format_display(revenue_ytd),
                "cash_on_hand": self._format_display(cash_on_hand),
                "gst_threshold_status": threshold_status.get("status", "SAFE"),
                "gst_threshold_utilization": threshold_status.get("utilization", 0),
                # P209 (R9-L8): the rolling 12-month turnover renames to
                # its own name — the pre-P209 ``gst_threshold_amount``
                # carried the CURRENT TURNOVER under the threshold's
                # name (the audit's misnomer row: "SGD 1,300.15" beside
                # the limit's "SGD 1,000,000.00")
                "current_turnover": self._format_display(
                    threshold_status.get("amount", Decimal("0.0000"))
                ),
                "gst_threshold_limit": self._format_display(self.GST_THRESHOLD_LIMIT),
                "compliance_alerts": compliance_alerts,
                "invoices_pending": invoice_counts.get("pending", 0),
                "invoices_overdue": invoice_counts.get("overdue", 0),
                "bills_overdue": invoice_counts.get("bills_overdue", 0),
                "invoices_peppol_pending": invoice_counts.get("peppol_pending", 0),
                "current_gst_period": {
                    "start_date": period_start.isoformat(),
                    "end_date": period_end.isoformat(),
                    "filing_due_date": filing_due_date.isoformat(),
                    "days_remaining": max(days_remaining, 0),
                },
                "last_updated": timezone.now().isoformat(),
                # P263 (the audits' M06(r12) row): the explicit health
                # state — the healthy compute answers "ok" so the
                # degraded arm below can never be mistaken for it
                "dashboard_state": "ok",
                # P263 (the audits' M05(r12) row): the honest label —
                # this threshold read is the ROLLING-12-month sales
                # trend, not the IRAS statutory taxable-turnover
                # determination (the retrospective calendar-year and
                # evidence-backed prospective tests live in their
                # own future service)
                "gst_threshold_basis": "rolling_sales_non_statutory",
            }

        except Exception as e:  # noqa: BLE001 — the dashboard degrades to the explicit degraded shape rather than 500 (the availability doctrine); the error names the org for forensics; a FAILED COMPUTE IS NEVER A SAFE ZERO
            logger.error("Error computing dashboard data for org %s: %s", org_id, e)
            return self._get_degraded_dashboard()

    def _get_degraded_dashboard(self) -> dict[str, Any]:
        """P263 (the audits' M06(r12) row): the DEGRADED shape — a
        computation failure is never a healthy zero. The figures read
        zero with the explicit ``dashboard_state: "degraded"`` marker
        and the threshold reads ``UNAVAILABLE`` (never SAFE — the
        pre-P263 fail-open shape was indistinguishable from a healthy
        nil position and suppressed the very warning a broken query
        deserved)."""
        base = self._get_empty_dashboard()
        base["dashboard_state"] = "degraded"
        base["gst_threshold_status"] = "UNAVAILABLE"
        base["gst_threshold_basis"] = "unavailable"
        base["degraded_reason"] = (
            "dashboard computation failed — figures are placeholders, "
            "not a healthy zero; see the server log (Error computing "
            "dashboard data)"
        )
        return base

    def _get_empty_dashboard(self) -> dict[str, Any]:
        """Return empty dashboard structure."""
        return {
            "gst_payable": "0.0000",
            "gst_payable_display": "SGD 0.00",
            "unfiled_gst_liability": "0.0000",
            "unfiled_gst_liability_display": "SGD 0.00",
            "outstanding_receivables": "SGD 0.00",
            "outstanding_payables": "SGD 0.00",
            "revenue_mtd": "SGD 0.00",
            "revenue_ytd": "SGD 0.00",
            "cash_on_hand": "SGD 0.00",
            "gst_threshold_status": "SAFE",
            "gst_threshold_utilization": 0,
            "current_turnover": "SGD 0.00",
            "gst_threshold_limit": "SGD 1,000,000.00",
            "compliance_alerts": [],
            "invoices_pending": 0,
            "invoices_overdue": 0,
                "bills_overdue": 0,
            "invoices_peppol_pending": 0,
            "current_gst_period": {
                "start_date": timezone.localdate().isoformat(),
                "end_date": timezone.localdate().isoformat(),
                "filing_due_date": timezone.localdate().isoformat(),
                "days_remaining": 0,
            },
            "last_updated": timezone.now().isoformat(),
            # P263: the honest no-data state (an unknown org is not a
            # computed-ok org and never a degraded one)
            "dashboard_state": "empty",
        }

    def _format_display(self, amount: Decimal) -> str:
        """Format amount as SGD string with 2 decimal places."""
        try:
            amount_decimal = Decimal(str(amount))
            return f"SGD {amount_decimal:,.2f}"
        except (ValueError, TypeError):
            return "SGD 0.00"

    def query_revenue_mtd(self, org_id: str, today: date) -> Decimal:
        """Query month-to-date revenue from approved sales invoices.

        P256 (the audits' M01 family — LSG19-M01/LSG20-M01/
        LSG21-M02/LSG22-M01): the ytd sibling's own P243 parity —
        the OVERDUE status joins the counted set (an invoice flipped
        OVERDUE never drops out of the revenue figure) and the
        same-window approved SALES_CREDIT_NOTE nets (the books'
        mirror: the live 500-vs-300 shape)."""
        org_uuid = UUID(org_id) if isinstance(org_id, str) else org_id
        month_start = today.replace(day=1)

        counted = InvoiceDocument.objects.filter(
            org_id=org_uuid,
            document_type__in=["SALES_INVOICE", "SALES_DEBIT_NOTE"],
            status__in=["APPROVED", "PARTIALLY_PAID", "PAID", "OVERDUE"],
            issue_date__gte=month_start,
            issue_date__lte=today,
        ).annotate(_net_base=F("base_total_amount") - F("base_total_gst")).aggregate(
            total=Sum("_net_base")
        )
        credited = InvoiceDocument.objects.filter(
            org_id=org_uuid,
            document_type="SALES_CREDIT_NOTE",
            status__in=["APPROVED", "PARTIALLY_PAID", "PAID", "OVERDUE"],
            issue_date__gte=month_start,
            issue_date__lte=today,
        ).annotate(_net_base=F("base_total_amount") - F("base_total_gst")).aggregate(
            total=Sum("_net_base")
        )
        net = (counted.get("total") or Decimal("0.0000")) - (
            credited.get("total") or Decimal("0.0000")
        )
        return money(max(net, Decimal("0.0000")))

    def query_revenue_ytd(self, org_id: str, fiscal_year_id: str) -> Decimal:
        """Query year-to-date revenue from approved sales invoices."""
        org_uuid = UUID(org_id) if isinstance(org_id, str) else org_id

        try:
            fiscal_year = FiscalYear.objects.get(id=fiscal_year_id, org_id=org_uuid)
        except FiscalYear.DoesNotExist:
            return Decimal("0.0000")

        counted = InvoiceDocument.objects.filter(
            org_id=org_uuid,
            document_type__in=["SALES_INVOICE", "SALES_DEBIT_NOTE"],
            status__in=["APPROVED", "PARTIALLY_PAID", "PAID", "OVERDUE"],
            issue_date__gte=fiscal_year.start_date,
            issue_date__lte=fiscal_year.end_date,
        ).annotate(_net_base=F("base_total_amount") - F("base_total_gst")).aggregate(
            total=Sum("_net_base")
        )
        # P243 (ADR-7): the same-window approved credit notes net
        # (the books-mirror fix — the live 1,500-vs-1,300 shape).
        credited = InvoiceDocument.objects.filter(
            org_id=org_uuid,
            document_type="SALES_CREDIT_NOTE",
            status__in=["APPROVED", "PARTIALLY_PAID", "PAID", "OVERDUE"],
            issue_date__gte=fiscal_year.start_date,
            issue_date__lte=fiscal_year.end_date,
        ).annotate(_net_base=F("base_total_amount") - F("base_total_gst")).aggregate(
            total=Sum("_net_base")
        )
        net = (counted.get("total") or Decimal("0.0000")) - (
            credited.get("total") or Decimal("0.0000")
        )
        return money(max(net, Decimal("0.0000")))

    # P47/BE-P47-M1: the credit-note netting (the per-document
    # allocation model, shipped — see aged_service._netting_map for the
    # model statement). The dashboard's outstanding figures must net the
    # same credit notes the aged report nets (the mirrored-surfaces
    # contract the aged service's docstring carries): netting one and
    # not the other would trade a cross-ledger divergence for a
    # cross-report one.
    def _netted_outstanding(
        self, org_uuid: UUID, doc_types: list[str], netting_types: list[str]
    ) -> Decimal:
        """Outstanding over the document types, each invoice's outstanding
        netted by the unapplied credit notes correcting it (per-invoice
        floor 0 — a CN against a fully-paid original nets it to 0, never
        below), summed."""
        outstanding_rows = (
            InvoiceDocument.objects.filter(
                org_id=org_uuid,
                document_type__in=doc_types,
                status__in=["APPROVED", "PARTIALLY_PAID", "OVERDUE"],
            )
            .filter(amount_paid__lt=F("total_incl"))
            .values_list("id", "total_incl", "amount_paid")
        )
        from apps.reporting.services.aged_service import _netting_map

        netting = _netting_map(org_uuid, netting_types, timezone.localdate())
        total = Decimal("0.0000")
        for doc_id, total_incl, amount_paid in outstanding_rows:
            outstanding = (total_incl or Decimal("0.0000")) - (amount_paid or Decimal("0.0000"))
            outstanding -= netting.get(doc_id, Decimal("0.0000"))
            if outstanding > 0:
                total += outstanding
        return money(total)

    def query_outstanding_receivables(self, org_id: str) -> Decimal:
        """Query outstanding receivables from unpaid sales invoices.

        P47/BE-P47-M1: the outstanding nets the approved sales credit
        notes' unapplied amounts against their original invoices — the
        same per-document netting the aged receivables report carries
        (an approved CN posts Cr AR immediately; the outstanding figure
        the customer-owing surfaces show must agree with the ledger
        basis).
        """
        org_uuid = UUID(org_id) if isinstance(org_id, str) else org_id

        return self._netted_outstanding(
            org_uuid,
            ["SALES_INVOICE", "SALES_DEBIT_NOTE"],
            ["SALES_CREDIT_NOTE"],
        )

    def query_outstanding_payables(self, org_id: str) -> Decimal:
        """Query outstanding payables from unpaid purchase invoices.

        P7/F-9: PARTIALLY_PAID bills are included — a partially-paid bill
        still owes its remainder, and the amount_paid__lt filter handles
        the arithmetic (mirrors receivables; the pre-P7 status filter made
        partially-paid bills vanish from payables entirely).

        P47/BE-P47-M1: the payable twin of the receivables netting — the
        approved purchase credit notes' unapplied amounts net against
        their original bills. P158 (audit 1's L-08): the buyer's
        PURCHASE_DEBIT_NOTE joins the netting set (the IRAS
        "Invoicing Customers" confirmation — credit due from the
        supplier) and leaves the face-value payable set.
        """
        org_uuid = UUID(org_id) if isinstance(org_id, str) else org_id

        return self._netted_outstanding(
            org_uuid,
            ["PURCHASE_INVOICE"],
            ["PURCHASE_CREDIT_NOTE", "PURCHASE_DEBIT_NOTE"],
        )

    def calculate_gst_liability(
        self, org_id: str, period_start: date, period_end: date
    ) -> dict[str, Any]:
        """Calculate GST liability (output tax - input tax) for a period.

        P11/H-4: re-sourced from DOCUMENT LINES with the F5 computation's
        exact semantics. The old query read JournalLine.tax_code /
        tax_amount — but the posting engine never sets them, so every real
        organisation reported GST Payable = SGD 0.00 on the dashboard
        forever. Delegating to get_f5_box_amounts keeps ONE statutory
        computation (posting document types only — quotes/POs excluded;
        credit notes netted; claimable input tax only) and derives the
        dashboard KPI from it (output = Box 6, input = Box 7, net = Box 8).
        """
        from apps.gst.services.calculation_service import GSTCalculationService

        boxes = GSTCalculationService.get_f5_box_amounts(
            org_id=UUID(org_id) if isinstance(org_id, str) else org_id,
            # P163: the F5 service's contract is ISO strings — the
            # date->str boundary explicit (the same shape the gst
            # views pass straight from query params).
            period_start=period_start.isoformat(),
            period_end=period_end.isoformat(),
        )

        output_tax = money(Decimal(boxes["box6"]))
        input_tax = money(Decimal(boxes["box7"]))
        net_gst = money(Decimal(boxes["box8"]))

        return {
            "output_tax": output_tax,
            "input_tax": input_tax,
            "net_gst": net_gst,
        }

    def calculate_cash_on_hand(self, org_id: str) -> Decimal:
        """
        Calculate cash position across all bank accounts.

        Formula: opening_balance + sum(reconciled payments received) - sum(reconciled payments made)

        P89/N+1: three org-wide aggregates — the openings once, the
        received once, the made once — never two SUMs PER bank account
        (the P87 sweep's registered note, closed at the seam; the gates:
        tests/integration/test_n1_batch_query_counts_p89.py). The
        semantics are byte-identical to the per-account walk: active
        accounts' openings, non-voided payments only.
        """
        org_uuid = UUID(org_id) if isinstance(org_id, str) else org_id

        opening_total = BankAccount.objects.filter(
            org_id=org_uuid,
            is_active=True,
        ).aggregate(total=Sum("opening_balance"))["total"] or Decimal("0.0000")

        received_total = Payment.objects.filter(
            bank_account__org_id=org_uuid,
            bank_account__is_active=True,
            payment_type="RECEIVED",
            is_voided=False,
        ).aggregate(total=Sum("base_amount"))["total"] or Decimal("0.0000")

        made_total = Payment.objects.filter(
            bank_account__org_id=org_uuid,
            bank_account__is_active=True,
            payment_type="MADE",
            is_voided=False,
        ).aggregate(total=Sum("base_amount"))["total"] or Decimal("0.0000")

        return money(opening_total + received_total - made_total)

    def query_gst_threshold_status(self, org_id: str) -> dict[str, Any]:
        """Check GST registration threshold status (12-month rolling revenue).

        P256 (the audits' M01 family): the ytd sibling's own P243
        parity — the OVERDUE status joins the counted set and the
        same-window approved SALES_CREDIT_NOTE nets (the books'
        mirror: the live 1500-vs-1300 shape; the S$1M threshold
        monitor must never overstate turnover)."""
        org_uuid = UUID(org_id) if isinstance(org_id, str) else org_id
        today = timezone.localdate()
        twelve_months_ago = today - timedelta(days=365)

        counted = InvoiceDocument.objects.filter(
            org_id=org_uuid,
            document_type__in=["SALES_INVOICE", "SALES_DEBIT_NOTE"],
            status__in=["APPROVED", "PARTIALLY_PAID", "PAID", "OVERDUE"],
            issue_date__gte=twelve_months_ago,
            issue_date__lte=today,
        ).annotate(_net_base=F("base_total_amount") - F("base_total_gst")).aggregate(
            total=Sum("_net_base")
        )
        credited = InvoiceDocument.objects.filter(
            org_id=org_uuid,
            document_type="SALES_CREDIT_NOTE",
            status__in=["APPROVED", "PARTIALLY_PAID", "PAID", "OVERDUE"],
            issue_date__gte=twelve_months_ago,
            issue_date__lte=today,
        ).annotate(_net_base=F("base_total_amount") - F("base_total_gst")).aggregate(
            total=Sum("_net_base")
        )
        net = (counted.get("total") or Decimal("0.0000")) - (
            credited.get("total") or Decimal("0.0000")
        )

        amount = money(max(net, Decimal("0.0000")))
        utilization = int((amount / self.GST_THRESHOLD_LIMIT) * 100)

        if utilization >= 90:
            status = "CRITICAL"
        elif utilization >= 70:
            status = "WARNING"
        else:
            status = "SAFE"

        return {
            "status": status,
            "utilization": utilization,
            "amount": amount,
        }

    def generate_compliance_alerts(
        self, org_id: str, today: date | None = None
    ) -> list[dict[str, Any]]:
        """Generate compliance alerts based on business rules."""
        org_uuid = UUID(org_id) if isinstance(org_id, str) else org_id
        alerts = []
        if today is None:
            today = timezone.localdate()

        # Check for overdue invoices — P310 (Wave D2, the audits'
        # M-03/M-02 row): the populations split honestly — the SALES
        # figure under its receivables framing, the bills' own payables
        # alert beside it (never a mixed count under one message).
        overdue_invoices = (
            InvoiceDocument.objects.filter(
                org_id=org_uuid,
                document_type="SALES_INVOICE",
                status__in=["APPROVED", "PARTIALLY_PAID", "PAID", "OVERDUE"],
                due_date__lt=today,
            )
            .filter(amount_paid__lt=F("total_incl"))
            .count()
        )

        if overdue_invoices > 0:
            alerts.append(
                {
                    "id": f"overdue_{org_id}",
                    "severity": "HIGH",
                    "title": "Overdue Invoices",
                    "message": f"{overdue_invoices} sales invoice(s) are overdue for payment.",
                    "action_required": "Review and follow up on overdue invoices.",
                }
            )

        overdue_bills = (
            InvoiceDocument.objects.filter(
                org_id=org_uuid,
                document_type="PURCHASE_INVOICE",
                status__in=["APPROVED", "PARTIALLY_PAID", "PAID", "OVERDUE"],
                due_date__lt=today,
            )
            .filter(amount_paid__lt=F("total_incl"))
            .count()
        )

        if overdue_bills > 0:
            alerts.append(
                {
                    "id": f"bills_overdue_{org_id}",
                    "severity": "MEDIUM",
                    "title": "Overdue Bills",
                    "message": f"{overdue_bills} supplier bill(s) are overdue for payment.",
                    "action_required": "Review payables before due dates pass.",
                }
            )

        # Check for GST filing deadline — P227 (V6): the alert watches
        # the filing ACTUALLY upcoming — the LAST ENDED period's due
        # date — not the current in-progress window. The P226 rewrite
        # correctly re-aimed the period arithmetic but keyed the alert
        # to the CURRENT period's due date, which is always >= 28 days
        # out (the current period has just begun): the 14-day window
        # was mathematically unreachable — dead logic both pre-P226
        # (the constant day-30 shape) and post-P226. The current-period
        # CARD above keeps the in-progress window (one truth, two
        # consumers: the card shows the period, the alert watches the
        # deadline).
        from apps.core.models import Organisation
        from apps.gst.services.return_service import GSTReturnService

        org_row = Organisation.objects.filter(id=org_uuid).first()
        filing_frequency = getattr(org_row, "gst_filing_frequency", None) if org_row else None
        prescribed_offset = (
            getattr(org_row, "gst_prescribed_offset_months", None) if org_row else None
        )
        period_start_cal, _, filing_due_date = GSTReturnService.last_ended_prescribed_period(
            filing_frequency,
            prescribed_offset,
            today,
        )
        days_remaining = (filing_due_date - today).days

        # P274 (R5-R16-H02): the OVERDUE arm — an unfiled return past
        # its own due date alerts FIRST and HIGH (the pre-P274
        # ``days_remaining > 0`` bound hid the penalty-bearing state
        # entirely; a 295-day-late COMPUTED return never surfaced).
        # The arm reads the ACTUAL return rows (the prescribed
        # calendar alone can never be overdue — its last-ended period
        # is always due at a month end ahead of today).
        from apps.core.models import GSTReturn

        # the prescribed period's own return: FILED/AMENDED raises
        # neither the approaching nor the overdue arm (the calendar
        # alone never knew the filing happened — R16-H02's second
        # half)
        prescribed_return = GSTReturn.objects.filter(
            org_id=org_uuid,
            period_start=period_start_cal,
            status__in=["FILED", "AMENDED"],
        ).first()
        overdue_returns = GSTReturn.objects.filter(
            org_id=org_uuid,
            status__in=["DRAFT", "COMPUTED", "REVIEWED"],
            filing_due_date__lt=today,
        ).order_by("filing_due_date")
        for past_due in overdue_returns:
            days_late = (today - past_due.filing_due_date).days
            alerts.append(
                {
                    "id": f"gst_filing_overdue_{past_due.id}",
                    "severity": "HIGH",
                    "title": "GST Filing OVERDUE",
                    "message": (
                        f"The {past_due.period_start.strftime('%b %Y')} "
                        f"return is {days_late} day(s) past its filing "
                        f"due date ({past_due.filing_due_date.strftime('%d %b %Y')}) "
                        "— late filing penalties apply."
                    ),
                    "action_required": (
                        "File the overdue GST return now (penalties "
                        "accrue from the due date)."
                    ),
                }
            )
        # P336/B4 (this wave's baseline find, DASH-01): the approaching
        # arm covers the DUE DAY itself. The pre-P336 ``days_remaining >
        #`` bound read the calendar due date (always a month end) — on
        # the last day of a month ``days_remaining == 0`` and NO arm
        # fired: the alert was silent on the one day that still avoids
        # the penalty (the P274 comment's premise — "the calendar due
        # date is always ahead of today" — is false on a month end).
        if days_remaining == 0 and prescribed_return is None:
            alerts.append(
                {
                    "id": f"gst_filing_due_today_{org_id}",
                    "severity": "HIGH",
                    "title": "GST Filing Due Today",
                    "message": (
                        f"GST filing is due TODAY ({filing_due_date.strftime('%d %b %Y')}) "
                        "— late filing penalties apply from tomorrow."
                    ),
                    "action_required": "Submit the GST return today.",
                }
            )
        elif days_remaining <= 14 and days_remaining > 0 and prescribed_return is None:
            alerts.append(
                {
                    "id": f"gst_filing_{org_id}",
                    "severity": "MEDIUM",
                    "title": "GST Filing Approaching",
                    "message": (
                        f"GST filing due in {days_remaining} days "
                        f"({filing_due_date.strftime('%d %b %Y')})."
                    ),
                    "action_required": "Prepare and submit GST return.",
                }
            )

        return alerts

    def _get_invoice_counts(self, org_uuid: UUID) -> dict[str, Any]:
        """Get counts of invoices by status.

        P310 (Wave D2, the 2026-12-26 audit reports 4/5's M-03/M-02
        row, r4 verified live: the "invoices overdue" count mixed
        SALES and PURCHASE documents — 9 read with 6 unpaid sales
        invoices and 3 bills under the receivables framing): the
        populations split honestly — ``invoices_overdue`` is the
        receivables' own SALES figure, ``bills_overdue`` the payables
        twin (additive key; the web's receivables card consumes the
        sales figure, the payables figure rides the payload for the
        payables surfaces)."""
        pending = InvoiceDocument.objects.filter(
            org_id=org_uuid,
            document_type="SALES_INVOICE",
            status="DRAFT",
        ).count()

        overdue = (
            InvoiceDocument.objects.filter(
                org_id=org_uuid,
                document_type="SALES_INVOICE",
                status__in=["APPROVED", "PARTIALLY_PAID", "OVERDUE"],
                due_date__lt=timezone.localdate(),
            )
            .filter(amount_paid__lt=F("total_incl"))
            .count()
        )

        bills_overdue = (
            InvoiceDocument.objects.filter(
                org_id=org_uuid,
                document_type="PURCHASE_INVOICE",
                status__in=["APPROVED", "PARTIALLY_PAID", "OVERDUE"],
                due_date__lt=timezone.localdate(),
            )
            .filter(amount_paid__lt=F("total_incl"))
            .count()
        )

        peppol_pending = InvoiceDocument.objects.filter(
            org_id=org_uuid,
            document_type="SALES_INVOICE",
            status__in=["APPROVED", "PARTIALLY_PAID", "PAID"],
            invoicenow_status="PENDING",
        ).count()

        return {
            "pending": pending,
            "overdue": overdue,
            "bills_overdue": bills_overdue,
            "peppol_pending": peppol_pending,
        }
