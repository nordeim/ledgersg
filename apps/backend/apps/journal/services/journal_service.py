"""
Journal Entry service for LedgerSG.

Manages double-entry bookkeeping including:
- Journal entry creation with line items
- Debit/credit balance validation
- Automatic posting from invoices
- Reversal entries for voided documents
- Fiscal period validation

FIELD ALIGNMENT (SQL Schema v1.0.2):
- source_type: VARCHAR(30) - matches journal.entry.source_type
- narration: TEXT - matches journal.entry.narration
- source_id: UUID - matches journal.entry.source_id
"""

from contextlib import suppress
from datetime import date
from decimal import Decimal
from typing import Any
from uuid import UUID

from django.db import connection, transaction
from django.db.models import Prefetch, Q
from django.utils import timezone

from apps.core.models import Account, FiscalPeriod, InvoiceDocument, JournalEntry, JournalLine
from common.decimal_utils import money, rate, sum_money
from common.exceptions import ResourceNotFound, ValidationError

# Journal source types (aligned with SQL schema journal.entry.source_type CHECK constraint)
SOURCE_TYPES = {
    "MANUAL": "Manual Entry",
    "SALES_INVOICE": "Sales Invoice",
    "PURCHASE_INVOICE": "Purchase Invoice",
    "SALES_CREDIT_NOTE": "Sales Credit Note",
    "PURCHASE_CREDIT_NOTE": "Purchase Credit Note",
    "SALES_DEBIT_NOTE": "Sales Debit Note",
    "PURCHASE_DEBIT_NOTE": "Purchase Debit Note",
    "PAYMENT_RECEIVED": "Payment Received",
    "PAYMENT_MADE": "Payment Made",
    "BANK_FEE": "Bank Fee",
    "FX_REVALUATION": "FX Revaluation",
    "YEAR_END": "Year End",
    "OPENING_BALANCE": "Opening Balance",
    "REVERSAL": "Reversal Entry",
    # P310 (v1.2.102, the 2026-12-26 audit reports 4/5's H-02 row):
    # the filing seam's statutory apportionment adjustment — the
    # honest provenance (never MANUAL-laundered); source_id is the
    # gst.return's id; the amendment seam reverses it.
    "GST_APPORTIONMENT": "GST Apportionment Adjustment",
}

# Backwards compatibility: map old entry_type values to new source_type
ENTRY_TYPE_TO_SOURCE_TYPE = {
    "MANUAL": "MANUAL",
    "INVOICE": "SALES_INVOICE",
    "CREDIT_NOTE": "SALES_CREDIT_NOTE",
    "PAYMENT": "PAYMENT_RECEIVED",
    "ADJUSTMENT": "MANUAL",
    "REVERSAL": "REVERSAL",
    "OPENING": "OPENING_BALANCE",
    "CLOSING": "YEAR_END",
}

# Legacy constant for backwards compatibility
ENTRY_TYPES = SOURCE_TYPES


# P217: the manual-line forbidden family by seeded code — the GST
# input/output pair, the retained-earnings class, and current-year
# earnings (the year-end close family). The equity class (3000 and the
# other equity rows) is deliberately ABSENT: opening capital is the
# sanctioned manual path.
_MANUAL_FORBIDDEN_ACCOUNT_CODES = frozenset({"1600", "2600", "3100"})

class JournalService:
    """Service class for journal entry operations."""

    @staticmethod
    def list_entries(
        org_id: UUID,
        source_type: str | None = None,
        fiscal_period_id: UUID | None = None,
        account_id: UUID | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        source_id: UUID | None = None,
        entry_type: str | None = None,
        source_document_id: UUID | None = None,
    ) -> list[JournalEntry]:
        """
        List journal entries.

        Args:
            org_id: Organisation ID
            source_type: Filter by source type (SQL schema field)
            fiscal_period_id: Filter by fiscal period
            account_id: Filter by account (lines)
            date_from: Filter from date
            date_to: Filter to date
            source_id: Filter by source document ID
            entry_type: (Deprecated) Use source_type instead
            source_document_id: (Deprecated) Use source_id instead

        Returns:
            List of JournalEntry instances
        """
        queryset = JournalEntry.objects.filter(org_id=org_id)

        # Handle backwards compatibility
        effective_source_type = source_type
        if entry_type and not source_type:
            effective_source_type = ENTRY_TYPE_TO_SOURCE_TYPE.get(entry_type, entry_type)

        if effective_source_type:
            queryset = queryset.filter(source_type=effective_source_type)

        if fiscal_period_id:
            queryset = queryset.filter(fiscal_period_id=fiscal_period_id)

        if date_from:
            queryset = queryset.filter(entry_date__gte=date_from)

        if date_to:
            queryset = queryset.filter(entry_date__lte=date_to)

        # Handle backwards compatibility for source_id
        effective_source_id = source_id or source_document_id
        if effective_source_id:
            queryset = queryset.filter(source_id=effective_source_id)

        if account_id:
            entry_ids = JournalLine.objects.filter(account_id=account_id).values_list(
                "entry_id", flat=True
            )
            queryset = queryset.filter(id__in=entry_ids)

        return list(queryset.order_by("-entry_date", "-entry_number").prefetch_related("lines"))

    @staticmethod
    def get_entry(org_id: UUID, entry_id: UUID) -> JournalEntry:
        """
        Get journal entry by ID.

        Args:
            org_id: Organisation ID
            entry_id: Journal entry ID

        Returns:
            JournalEntry instance
        """
        try:
            # P29/BE-H1: the detail seam prefetches the lines with their
            # accounts in ONE joined SELECT — the pre-P29 plain .get()
            # walked the account FK on every line when the detail
            # serializer read account_code/account_name (a 5-line entry
            # paid 7-8 queries where 2-3 would do). No order_by on the
            # prefetch — the related manager's default order is the
            # serialized-line contract.
            return JournalEntry.objects.prefetch_related(
                Prefetch(
                    "lines",
                    queryset=JournalLine.objects.select_related("account"),
                )
            ).get(id=entry_id, org_id=org_id)
        except JournalEntry.DoesNotExist as exc:
            raise ResourceNotFound(f"Journal entry {entry_id} not found") from exc

    @staticmethod
    def create_entry(
        org_id: UUID,
        entry_date: date,
        source_type: str | None = None,
        narration: str | None = None,
        lines: list[dict[str, Any]] | None = None,
        fiscal_period_id: UUID | None = None,
        source_id: UUID | None = None,
        user_id: UUID | None = None,
        entry_type: str | None = None,
        description: str | None = None,
        source_invoice_id: UUID | None = None,
        reversal_of_id: UUID | None = None,
        exclude_return_id: UUID | None = None,
    ) -> JournalEntry:
        """
        Create a new journal entry with lines.

        Args:
            org_id: Organisation ID
            entry_date: Entry date
            source_type: Source type per SQL schema (MANUAL, SALES_INVOICE, etc.)
            narration: Entry narration/description per SQL schema
            lines: List of line dictionaries with:
                - account_id: Account UUID
                - debit: Debit amount (or 0)
                - credit: Credit amount (or 0)
                - description: Line description (optional)
            fiscal_period_id: Fiscal period ID (auto-detected if not provided)
            source_id: Source document ID per SQL schema
            user_id: Creating user ID (None reaches the DB's NOT NULL
                IntegrityError by CONTRACT — the P10 fail-closed gates
                live at the callers (transition_status's VOID arm);
                never a silent anonymous post)
            entry_type: (Deprecated) Use source_type instead
            description: (Deprecated) Use narration instead
            source_invoice_id: (Deprecated) Use source_id instead
            reversal_of_id: The original entry this one reverses (the
                create_reversal contract — the reversal INSERT carries the
                linkage so the §11c trigger can verify the pair matches)

        Returns:
            Created JournalEntry instance
        """
        # Handle backwards compatibility
        effective_source_type = source_type
        if entry_type and not source_type:
            effective_source_type = ENTRY_TYPE_TO_SOURCE_TYPE.get(entry_type, entry_type)

        effective_narration = narration or description or ""
        effective_source_id = source_id or source_invoice_id

        # Ensure lines is a list
        if lines is None:
            lines = []

        if effective_source_type not in SOURCE_TYPES:
            valid_types = ", ".join(SOURCE_TYPES.keys())
            raise ValidationError(f"Invalid source type. Valid: {valid_types}")

        if len(lines) < 2:
            raise ValidationError("Journal entry must have at least 2 lines.")

        total_debits = sum_money(line.get("debit", 0) for line in lines)
        total_credits = sum_money(line.get("credit", 0) for line in lines)

        # P96/A17 (schema v1.2.7): the balance contract is EXACT. The
        # pre-P96 tolerance (0.0001, matching the old DB trigger) waved
        # real imbalances through (the audit's probe P7 committed a
        # 100.0001/100.0000 entry); the new contract: the DOCUMENT
        # currency must balance EXACTLY here (a typed 400), and any
        # BASE-currency FX conversion residue is absorbed by an explicit
        # rounding line on 6990 (below) — never by a tolerance.
        if total_debits != total_credits:
            raise ValidationError(f"Debits ({total_debits}) must equal credits ({total_credits}).")

        # P208 (audit report 2's R9-M1, the account-class half): the
        # MANUAL surface's control-account guard — a manual line on a
        # system or control account (is_system OR is_control: the
        # AR/AP subledger pair, the GST input/output family, the
        # retained-earnings class) is REFUSED with the typed
        # system_control_account. The schema's own doctrine — the
        # coa.account.is_control column comment — has said it all
        # along: "Control accounts (AR, AP) receive postings only from
        # sub-ledger documents, not manual journals"; the audit's live
        # repro was the exact shape (a MANUAL CR to 2600 GST Output Tax
        # moved the GL GST liability with NO Box 6 movement — the
        # silent GL-to-F5 reconciliation break). The sanctioned paths
        # stay open: the document posting services post 1200/2600 by
        # design (their own source_type words), and the REVERSAL flow
        # (the §11c trigger verifies the pair) is exempt — the guard
        # keys on the MANUAL word ALONE.
        if effective_source_type == "MANUAL":
            # P265 (django-stubs 6.0.9 alignment): the list comprehension
            # over the payload dicts infers list[Any | None] (the .get()
            # default); the __in lookup wants the id type — the comprehension
            # is re-typed at the annotation (account_id is UUID | None; the
            # None rows are filtered out by the truthiness guard).
            _account_ids: list[UUID] = [
                line["account_id"]
                for line in lines
                if line.get("account_id")
            ]
            if _account_ids:
                # P217 (the 2026-12-15 audits' A3-M02/LSG-M08): the
                # plain is_system boolean over-blocked the seeded
                # equity class (3000/3200 — the sanctioned opening-
                # capital path). The guard narrows to the classes the
                # doctrine actually names: the AR/AP control pair
                # (is_control), the GST input/output family, and the
                # retained-earnings/current-year-earnings close family
                # — resolved by the seeded sub_type/code map, never the
                # bare is_system flag alone.
                from apps.journal.services.journal_service import (
                    _MANUAL_FORBIDDEN_ACCOUNT_CODES,
                )
                _flagged = list(
                    Account.objects.filter(
                        org_id=org_id,
                        id__in=_account_ids,
                    )
                    .filter(
                        Q(is_control=True)
                        | Q(code__in=_MANUAL_FORBIDDEN_ACCOUNT_CODES)
                    )
                    .values_list("code", "name")
                )
                if _flagged:
                    code, name = _flagged[0]
                    raise ValidationError(
                        f"Manual journal lines cannot post to the system "
                        f"control account {code} ({name}) — AR/AP and the "
                        "GST/retained-earnings families are subledger- and "
                        "system-managed (the coa.account is_control "
                        "doctrine: their GL movements ride the document "
                        "posting services and the tax computation, never "
                        "a manual entry). Post the entry to an operating "
                        "account instead, or use the sanctioned document "
                        "flows.",
                        code="system_control_account",
                    )

        if not fiscal_period_id:
            fiscal_period = JournalService._get_fiscal_period(org_id, entry_date)
            if not fiscal_period:
                raise ValidationError(f"No open fiscal period found for date {entry_date}.")
            fiscal_period_id = fiscal_period.id
        else:
            fiscal_period = JournalService._validate_fiscal_period(org_id, fiscal_period_id)

        # P14/H-3: a manual entry into a GST-filed period changes the
        # basis the filed F5 was computed from — refuse (the amendment
        # flow is the correction path, not back-posting).
        from apps.gst.services.period_lock import assert_not_gst_locked

        assert_not_gst_locked(org_id, entry_date, exclude_return_id)

        with transaction.atomic():
            # P19/BE-M2 (cont.): lock every referenced account up front,
            # in SORTED order — the per-line lock below serializes the
            # archive gate, but acquiring locks in user line order could
            # deadlock two concurrent entries posting to overlapping
            # account sets in opposite orders (AB-BA). Missing/garbage
            # ids pass through silently here; the per-line gates below
            # produce their typed errors.
            from django.core.exceptions import ValidationError as _DjangoVE

            for _pre_id in sorted(
                {str(line.get("account_id")) for line in lines if line.get("account_id")}
            ):
                # P32/BE-P32-H1: the deliberate pass-through (the
                # per-line gates below produce the typed errors).
                with suppress(Account.DoesNotExist, ValueError, TypeError, _DjangoVE):
                    Account.objects.select_for_update().only("id").get(id=_pre_id, org_id=org_id)

            entry_number = JournalService._get_next_entry_number(org_id)

            # P170: user_id None is the P10 caller-gate's business; the
            # model's FK write surface is str|UUID — the honest typed
            # local (the DB's NOT NULL is the last gate, by contract).
            # P170: the FK's STUB surface is str|UUID; the RUNTIME
            # surface accepts None (the DB's NOT NULL rejects it AFTER,
            # as the P10 contract names — a caller-gate concern, never
            # a typing lie). The Any-typed local is the honest bridge
            # over the stub gap, the value UNCHANGED.
            poster_id: Any = user_id
            journal_entry = JournalEntry.objects.create(
                org_id=org_id,
                fiscal_year_id=fiscal_period.fiscal_year.id,
                fiscal_period_id=fiscal_period_id,
                entry_number=entry_number,
                entry_date=entry_date,
                source_type=effective_source_type,
                narration=effective_narration,
                source_id=effective_source_id,
                posted_by_id=poster_id,
                posted_at=timezone.now(),
                reversal_of_entry_id=reversal_of_id,
            )

            # P96/A17: the base-currency accumulators — the per-line 4-dp
            # money() conversion of foreign-currency lines can leave the
            # base sums off the exact balance by up to n x 0.00005; the
            # residue posts as the explicit rounding line after the loop.
            sum_base_debit = Decimal("0")
            sum_base_credit = Decimal("0")

            for line_number, line_data in enumerate(lines, start=1):
                account_id = line_data.get("account_id")
                if not account_id:
                    raise ValidationError("Each line must have an account_id.")

                try:
                    # P19/BE-M2: the account row is locked (we are already
                    # inside the entry's atomic) — a plain SELECT does not
                    # conflict with archive_account()'s row lock, so lines
                    # could land on an account archived a moment earlier.
                    account = Account.objects.select_for_update().get(id=account_id, org_id=org_id)
                except Account.DoesNotExist as exc:
                    raise ResourceNotFound(f"Account {account_id} not found") from exc

                # P18/BE-M3: header accounts are groupings, not posting
                # targets (the schema's documented intent — "cannot post
                # to directly"); archived accounts vanish from the trial
                # balance (is_active=True filter) while their ledger lines
                # remain, silently unbalancing the TB/ledger reconciliation.
                if account.is_header:
                    raise ValidationError(
                        f"Account {account.code} ({account.name}) is a header "
                        "account — lines cannot be posted to it directly. "
                        "Post to one of its active child accounts."
                    )
                if not account.is_active:
                    raise ValidationError(
                        f"Account {account.code} ({account.name}) is inactive "
                        "(archived) — lines cannot be posted to it. Reactivate "
                        "the account or post to an active account."
                    )

                debit = money(line_data.get("debit", 0))
                credit = money(line_data.get("credit", 0))

                if debit == 0 and credit == 0:
                    raise ValidationError("Line must have either debit or credit amount.")

                # P82 (audit F-04): the FX posting basis threads through
                # the line dicts — currency defaults to SGD and the rate
                # to 1.0 (every pre-P82 caller's shape is byte-compatible),
                # and the base columns are the money()-rounded product
                # (the P16/L1 HALF_UP discipline). A foreign-currency
                # entry now balances in BOTH dimensions.
                line_currency = line_data.get("currency", "SGD")
                # P95/A07: the rate quantises at SIX decimals (the
                # NUMERIC(12,6) column's own resolution) — money()'s 4-dp
                # truncation diverged the GL base from the document basis
                # by up to S$23 per million on JPY-class rates (the
                # subledger carried the full 6-dp doc_rate).
                line_rate = rate(line_data.get("exchange_rate", 1))
                base_debit = money(debit * line_rate)
                base_credit = money(credit * line_rate)

                JournalLine.objects.create(
                    entry=journal_entry,
                    org_id=org_id,
                    account=account,
                    description=line_data.get("description", ""),
                    debit=debit,
                    credit=credit,
                    line_number=line_number,
                    currency=line_currency,
                    exchange_rate=line_rate,
                    base_debit=base_debit,
                    base_credit=base_credit,
                )
                # P96/A17: accumulate the base sums — the FX conversion
                # residue after the loop posts as the explicit rounding
                # line (the exact-balance contract's visible half).
                sum_base_debit += base_debit
                sum_base_credit += base_credit

            # P96/A17 (schema v1.2.7): the FX rounding line. The exact
            # base balance is closed by ONE visible line on the seeded
            # 6990 Rounding Difference account — posted in the org's base
            # currency at rate 1, described as the entry's FX rounding.
            # The pre-P96 trigger waved <= 0.0001 through silently and
            # REJECTED bigger residues at COMMIT (the audit's simulation:
            # max 0.0003 on multi-line FX postings); the residue is now
            # real, auditable posting data instead of a fudge factor.
            fx_residual = sum_base_debit - sum_base_credit
            if fx_residual != 0:
                rounding_account = JournalService._resolve_control_account(
                    org_id,
                    code="6990",
                    names=("Rounding Difference",),
                    label="FX Rounding Difference",
                    hint="The organisation's chart is missing the 6990 "
                    "Rounding Difference control account — re-run the CoA "
                    "seed (core.seed_default_chart_of_accounts).",
                )
                from apps.core.models import Organisation

                base_currency = (
                    Organisation.objects.filter(id=org_id)
                    .values_list("base_currency", flat=True)
                    .first()
                    or "SGD"
                )
                residual = abs(fx_residual)
                if fx_residual > 0:
                    # debits heavy -> the balancing line is a CREDIT
                    rounding_debit, rounding_credit = Decimal("0"), residual
                else:
                    rounding_debit, rounding_credit = residual, Decimal("0")
                JournalLine.objects.create(
                    entry=journal_entry,
                    org_id=org_id,
                    account=rounding_account,
                    description=f"FX rounding for {journal_entry.entry_number}",
                    debit=rounding_debit,
                    credit=rounding_credit,
                    line_number=len(lines) + 1,
                    currency=base_currency,
                    exchange_rate=Decimal("1.000000"),
                    base_debit=rounding_debit,
                    base_credit=rounding_credit,
                )

            # P20/BE-M5 + P21/BE-M3: the account_balance cache (5-min TTL,
            # seeded by balance GETs) is invalidated by postings — but the
            # delete must run on COMMIT, not inside the transaction: a
            # balance read in the delete->commit window re-seeds the
            # pre-posting value from the (still pre-commit) DB and it then
            # survives to TTL. In autocommit contexts on_commit fires
            # immediately.
            from django.core.cache import cache as _cache

            _touched_ids = sorted(
                {str(line.get("account_id")) for line in lines if line.get("account_id")}
            )

            def _invalidate_balance_cache(touched: list[str] = _touched_ids) -> None:
                for _touched_id in touched:
                    _cache.delete(f"account_balance:{_touched_id}")

            transaction.on_commit(_invalidate_balance_cache)

            # P21/BE-M2: manual journal entries shift the revenue/expense
            # totals the dashboard reads — the mutation contract (P5/H-3)
            # requires the dashboard invalidation here (approve/payments/
            # filings had it; manual entries did not). Registered on
            # commit (BE-M3); exception-guarded so a reporting import
            # failure can never fail a posting.
            def _invalidate_dashboard(org_id_arg: UUID = org_id) -> None:
                try:
                    from apps.reporting.services.dashboard_service import (
                        DashboardService,
                    )

                    DashboardService().invalidate_dashboard_cache(str(org_id_arg))
                except Exception:  # noqa: BLE001 — never fail a posting
                    import logging

                    logging.getLogger(__name__).exception(
                        "dashboard cache invalidation failed for org %s", org_id_arg
                    )

            transaction.on_commit(_invalidate_dashboard)

            return journal_entry

    @staticmethod
    def post_invoice(
        org_id: UUID, invoice: InvoiceDocument, user_id: UUID | None = None
    ) -> JournalEntry:
        """
        Create journal entry for approved invoice or purchase.

        Args:
            org_id: Organisation ID
            invoice: InvoiceDocument instance
            user_id: User ID

        Returns:
            Created JournalEntry instance
        """
        is_purchase = invoice.document_type in (
            "PURCHASE_INVOICE",
            "PURCHASE_CREDIT_NOTE",
            "PURCHASE_DEBIT_NOTE",
        )

        # P11/C-1: credit notes post REVERSED entries — a sales credit note
        # reduces what the customer owes (Cr AR, Dr revenue, Dr GST-output);
        # a purchase credit note reduces what we owe (Dr AP, Cr expense,
        # Cr GST-input). P158 (audit 1's L-08): the buyer's
        # PURCHASE_DEBIT_NOTE joins the netting set — the IRAS
        # "Invoicing Customers" confirmation: a debit note is issued "to
        # a supplier from whom credit is due" and "must show the same
        # details required for credit notes", so it posts the PCN's
        # exact legs. The SELLER's SALES_DEBIT_NOTE keeps invoice
        # direction (it increases the claim — the P11/C-1 doctrine
        # holds on the sales side). Before P11, every credit note posted
        # an invoice-shaped entry that INCREASED AR/revenue/GST — a
        # balanced entry, so nothing caught it.
        is_credit_note = invoice.document_type in (
            "SALES_CREDIT_NOTE",
            "PURCHASE_CREDIT_NOTE",
            "PURCHASE_DEBIT_NOTE",
        )

        if is_purchase:
            main_account = JournalService._get_ap_account(org_id)
        else:
            main_account = JournalService._get_ar_account(org_id)

        # P82 (audit report 2's F-04): the FX posting basis. The rate is
        # resolved ONCE at the document date (the IRAS consistent-source
        # doctrine) — SGD is 1.0 by definition; a foreign currency with
        # no resolvable rate fails CLOSED (a typed ValidationError
        # naming the currency and date; never the pre-P82 silent 1.0
        # that mixed currencies in the trial balance).
        from apps.core.services.exchange_rate_service import ExchangeRateService

        doc_currency = invoice.currency or "SGD"
        doc_rate = ExchangeRateService.resolve_rate(org_id, doc_currency, invoice.issue_date)

        # P106 (audit 1's H-01/H-02): the GST legs are split by the tax
        # code's claimability and reverse-charge flags. The pre-P106
        # posting summed EVERY line's GST into ONE GST-Input debit —
        # capitalising blocked/denied input tax (BL/TX-E) into a fake
        # IRAS receivable, and crediting AP for a self-assessed RC
        # amount the overseas supplier never charged, with NOTHING to
        # GST Output while F5 Box 6 carried it (the GL↔F5 divergence
        # the reconciliation invariant now pins).
        doc_lines = list(invoice.lines.select_related("tax_code").all())
        lines = []
        expense_revenue_accounts = {}
        # the sales-side total (unchanged: output tax is always payable)
        gst_amount = Decimal("0.00")
        # the purchase-side split
        claimable_gst = Decimal("0.00")  # Dr 1600 — the recoverable input tax
        rc_gst = Decimal("0.00")  # the FULL RC self-charge → Cr 2600
        rc_claimable_gst = Decimal("0.00")  # the Dr 1600 portion of the RC GST

        for line in doc_lines:
            account_id = line.account_id
            amount = line.line_amount
            line_gst = line.gst_amount or Decimal("0.00")

            if account_id not in expense_revenue_accounts:
                expense_revenue_accounts[account_id] = Decimal("0.00")
            expense_revenue_accounts[account_id] += amount

            gst_amount += line_gst

            if not is_purchase:
                continue  # the sales side posts output tax on the whole amount

            tax_code = line.tax_code
            if tax_code is not None and tax_code.is_reverse_charge:
                # IRAS reverse charge: the supplier charged NO GST; the
                # customer self-accounts BOTH sides. AP is NET only (the
                # main-account leg below subtracts the RC amount).
                rc_gst += line_gst
                if tax_code.is_claimable:
                    rc_claimable_gst += line_gst
                else:
                    # the non-claimable RC portion is a cost, not a credit
                    expense_revenue_accounts[account_id] += line_gst
            elif tax_code is not None and not tax_code.is_claimable:
                # Blocked/denied input tax is capitalised into the line's
                # expense/asset cost — never a receivable from IRAS.
                expense_revenue_accounts[account_id] += line_gst
            else:
                claimable_gst += line_gst

        total_with_gst = invoice.total_incl
        # P106/H-01: the RC self-charge is owed to IRAS, not to the
        # supplier — AP carries the net amount only.
        ap_amount = (total_with_gst - rc_gst) if is_purchase else total_with_gst

        # Main AR/AP line
        if is_purchase:
            # Liability increases (Credit) — unless it is a purchase
            # credit note, which reduces the liability (Debit)
            lines.append(
                {
                    "account_id": main_account.id,
                    "debit": ap_amount if is_credit_note else Decimal("0.00"),
                    "credit": Decimal("0.00") if is_credit_note else ap_amount,
                    "description": f"AP for {invoice.document_number}",
                    "currency": doc_currency,
                    "exchange_rate": doc_rate,
                }
            )
        else:
            # Asset increases (Debit) — unless it is a sales credit
            # note, which reduces the receivable (Credit)
            lines.append(
                {
                    "account_id": main_account.id,
                    "debit": Decimal("0.00") if is_credit_note else total_with_gst,
                    "credit": total_with_gst if is_credit_note else Decimal("0.00"),
                    "description": f"AR for {invoice.document_number}",
                    "currency": doc_currency,
                    "exchange_rate": doc_rate,
                }
            )

        # Expense/Revenue lines
        for account_id, amount in expense_revenue_accounts.items():
            if is_purchase:
                # Expense increases (Debit) — a purchase credit note
                # reverses it (Credit)
                lines.append(
                    {
                        "account_id": account_id,
                        "debit": Decimal("0.00") if is_credit_note else amount,
                        "credit": amount if is_credit_note else Decimal("0.00"),
                        "description": f"Expense for {invoice.document_number}",
                        "currency": doc_currency,
                        "exchange_rate": doc_rate,
                    }
                )
            else:
                # Revenue increases (Credit) — a sales credit note
                # reverses it (Debit)
                lines.append(
                    {
                        "account_id": account_id,
                        "debit": amount if is_credit_note else Decimal("0.00"),
                        "credit": Decimal("0.00") if is_credit_note else amount,
                        "description": f"Revenue for {invoice.document_number}",
                        "currency": doc_currency,
                        "exchange_rate": doc_rate,
                    }
                )

        # Tax lines
        if is_purchase:
            # P106/H-02: only the CLAIMABLE input tax debits 1600 (the
            # blocked/denied portion was capitalised into the expense
            # lines above); P106/H-01: the RC self-charge credits 2600
            # in FULL — the statutory Box 6 figure and the books must
            # agree for a reverse-charge business.
            input_tax = claimable_gst + rc_claimable_gst
            if input_tax > 0:
                gst_account = JournalService._get_gst_input_account(org_id)
                lines.append(
                    {
                        "account_id": gst_account.id,
                        "debit": Decimal("0.00") if is_credit_note else input_tax,
                        "credit": input_tax if is_credit_note else Decimal("0.00"),
                        "description": f"GST Input for {invoice.document_number}",
                        "currency": doc_currency,
                        "exchange_rate": doc_rate,
                    }
                )
            if rc_gst > 0:
                gst_account = JournalService._get_gst_output_account(org_id)
                lines.append(
                    {
                        "account_id": gst_account.id,
                        "debit": rc_gst if is_credit_note else Decimal("0.00"),
                        "credit": Decimal("0.00") if is_credit_note else rc_gst,
                        "description": f"RC self-charge for {invoice.document_number}",
                        "currency": doc_currency,
                        "exchange_rate": doc_rate,
                    }
                )
        elif gst_amount > 0:
            # Output tax (Liability increases - Credit); a sales credit
            # note reverses it (Debit)
            gst_account = JournalService._get_gst_output_account(org_id)
            lines.append(
                {
                    "account_id": gst_account.id,
                    "debit": gst_amount if is_credit_note else Decimal("0.00"),
                    "credit": Decimal("0.00") if is_credit_note else gst_amount,
                    "description": f"GST Output for {invoice.document_number}",
                    "currency": doc_currency,
                    "exchange_rate": doc_rate,
                }
            )

        # Determine source_type
        source_type = invoice.document_type

        journal_entry = JournalService.create_entry(
            org_id=org_id,
            entry_date=invoice.issue_date,
            source_type=source_type,
            narration=f"{invoice.document_type} {invoice.document_number}",
            lines=lines,
            source_id=invoice.id,
            user_id=user_id,
        )

        # P82 (audit F-04): stamp the document's own FX posting basis —
        # the resolved rate + the base_* reporting columns (pre-P82:
        # DEFAULT 0, never written by this path). The line-level
        # base_* amounts are stamped on the document's lines too, so
        # the subledger carries the same basis as the journal.
        invoice.exchange_rate = doc_rate
        invoice.base_subtotal = money((invoice.total_excl or Decimal("0.00")) * doc_rate)
        invoice.base_total_gst = money((invoice.gst_total or Decimal("0.00")) * doc_rate)
        invoice.base_total_amount = money((invoice.total_incl or Decimal("0.00")) * doc_rate)
        # P106: reuse the select_related list — the pre-P106 code re-queried
        # the lines here (two passes over the same rows; the N+1 discipline).
        for doc_line in doc_lines:
            if hasattr(doc_line, "base_line_amount"):
                doc_line.base_line_amount = money(doc_line.line_amount * doc_rate)
            if hasattr(doc_line, "base_gst_amount"):
                doc_line.base_gst_amount = money(
                    (doc_line.gst_amount or Decimal("0.00")) * doc_rate
                )
            if hasattr(doc_line, "base_total_amount"):
                doc_line.base_total_amount = money(
                    (doc_line.total_amount or Decimal("0.00")) * doc_rate
                )
            doc_line.save()

        invoice.journal_entry = journal_entry
        invoice.save()

        return journal_entry

    @staticmethod
    def create_reversal(
        org_id: UUID,
        original_entry_id: UUID,
        reversal_date: date,
        reason: str,
        user_id: UUID | None = None,
        exclude_return_id: UUID | None = None,
    ) -> JournalEntry:
        """
        Create reversal entry for a journal entry.

        Args:
            org_id: Organisation ID
            original_entry_id: Original journal entry ID
            reversal_date: Reversal date
            reason: Reversal reason
            user_id: User ID

        Returns:
            Created reversal JournalEntry instance
        """
        # P17/BE-H1: the original row is locked for the whole reversal and
        # re-checked — a second reversal of the same entry would post the
        # swap-side lines twice (every account misstated 2x) while the
        # trial balance stays balanced. The lock closes the concurrent
        # window; the is_reversed check closes the sequential one.
        with transaction.atomic():
            try:
                original = JournalEntry.objects.select_for_update().get(
                    id=original_entry_id, org_id=org_id
                )
            except JournalEntry.DoesNotExist as exc:
                raise ResourceNotFound(f"Journal entry {original_entry_id} not found") from exc
            if original.is_reversed:
                raise ValidationError(
                    f"Journal entry {original.entry_number} is already reversed; "
                    "a reversal of a reversal is not permitted."
                )

            reversal_lines = []
            for line in original.lines.all():
                reversal_lines.append(
                    {
                        "account_id": line.account_id,
                        "debit": line.credit,
                        "credit": line.debit,
                        "description": f"Reversal of {original.entry_number}: {line.description}",
                    }
                )

            # P13/B-11: both phases must be atomic together. create_entry owns
            # its block, but without an outer wrapper a failure in the marking
            # phase below would leave an orphan reversal next to an unmarked
            # original — permitting a SECOND reversal (double-count) from
            # Celery/shell callers outside a request transaction.
            reversal = JournalService.create_entry(
                org_id=org_id,
                entry_date=reversal_date,
                exclude_return_id=exclude_return_id,
                source_type="REVERSAL",
                narration=f"Reversal of {original.entry_number}: {reason}",
                lines=reversal_lines,
                user_id=user_id,
                # P95/A08: the reversal entry records which entry it
                # reverses — the reversal_of column existed for exactly
                # this but was never written; the §11c trigger's pair
                # verification (reversed_by must point at the entry whose
                # reversal_of_id is THIS entry) now matches.
                reversal_of_id=original.id,
            )

            # chk_reversal_consistency requires is_reversed and reversed_by_id to
            # flip together: (is_reversed = FALSE AND reversed_by_id IS NULL) OR
            # (is_reversed = TRUE AND reversed_by_id IS NOT NULL)
            original.is_reversed = True
            original.reversed_by = reversal
            original.save()

        return reversal

    @staticmethod
    def void_document_entry(
        org_id: UUID, invoice: InvoiceDocument, user_id: UUID | None = None
    ) -> JournalEntry | None:
        """
        Create reversal entry for voided invoice.

        Args:
            org_id: Organisation ID
            invoice: InvoiceDocument to void
            user_id: User ID

        Returns:
            Reversal JournalEntry or None if no entry exists
        """
        if not invoice.journal_entry_id:
            return None

        # The reversal must land in an OPEN fiscal period. Today is preferred
        # (IRAS: corrections in the current period), but when the current
        # period is closed (e.g. year-end) fall back to the original entry's
        # date — void_document() has already verified that period is open.
        original_entry = JournalService.get_entry(org_id, invoice.journal_entry_id)
        reversal_date = timezone.localdate()
        if not JournalService._get_fiscal_period(org_id, reversal_date):
            reversal_date = original_entry.entry_date

        return JournalService.create_reversal(
            org_id=org_id,
            original_entry_id=invoice.journal_entry_id,
            reversal_date=reversal_date,
            reason=f"Void of {invoice.document_number}",
            user_id=user_id,
        )

    @staticmethod
    def get_account_balance(org_id: UUID, account_id: UUID, date_to: date | None = None) -> Decimal:
        """
        Get running balance for an account.

        Args:
            org_id: Organisation ID
            account_id: Account ID
            date_to: Calculate balance up to this date

        Returns:
            Account balance
        """
        from django.db.models import Sum

        # H-01: the JournalLine FK is `entry` (db column entry_id), and no
        # `is_posted` field exists — posting is implied by row existence in
        # the immutable-entry design (rows are only written by create_entry).
        lines = JournalLine.objects.filter(entry__org_id=org_id, account_id=account_id)

        if date_to:
            lines = lines.filter(entry__entry_date__lte=date_to)

        # P236/V1 (LSG11-M01/LSG15-M04): the sums are the BASE-currency
        # columns — the P98/M-04 convention already live in
        # get_trial_balance (the schema's own contract: "Amounts in
        # BASE currency (SGD) — for reporting"); a foreign-currency
        # entry's balance is its SGD value at the entry-date rate, not
        # the transaction-currency amount. SGD-only books are
        # byte-identical (rate 1 ⇒ base == transaction per line).
        totals = lines.aggregate(total_debits=Sum("base_debit"), total_credits=Sum("base_credit"))

        debits = totals["total_debits"] or Decimal("0.00")
        credit_total = totals["total_credits"] or Decimal("0.00")

        return debits - credit_total

    @staticmethod
    def get_trial_balance(org_id: UUID, date_to: date | None = None) -> list[dict[str, Any]]:
        """
        Get trial balance.

        Args:
            org_id: Organisation ID
            date_to: Balance as of date

        Returns:
            List of account balances
        """
        from django.db.models import Sum

        # H-01: same FK fix as get_account_balance (`entry`, not
        # `journal_entry`; no `is_posted` predicate). Single grouped query
        # instead of one query per account (N+1 fix).
        # P98/M-04: the sums are the BASE-currency columns — the schema's
        # own contract ("Amounts in BASE currency (SGD) — for reporting");
        # the pre-P98 sums of `debit`/`credit` mixed TRANSACTION-currency
        # amounts once foreign-currency entries rode the book while the
        # report was labelled in the org's base currency. SGD-only books
        # are byte-identical (rate 1 ⇒ base == transaction per line).
        lines = JournalLine.objects.filter(entry__org_id=org_id).select_related("account")

        if date_to:
            lines = lines.filter(entry__entry_date__lte=date_to)

        totals = lines.values("account").annotate(
            total_debits=Sum("base_debit"), total_credits=Sum("base_credit")
        )

        totals_by_account = {row["account"]: row for row in totals}

        result = []
        for account in Account.objects.filter(org_id=org_id, is_active=True):
            row = totals_by_account.get(account.id)
            if row is None:
                continue  # accounts with no journal activity are not on the TB

            debits = row["total_debits"] or Decimal("0.00")
            credit_total = row["total_credits"] or Decimal("0.00")
            balance = debits - credit_total

            result.append(
                {
                    "account_id": str(account.id),
                    "account_code": account.code,
                    "account_name": account.name,
                    "account_type": account.account_type,
                    "total_debits": str(debits),
                    "total_credits": str(credit_total),
                    "balance": str(balance),
                }
            )

        return result

    @staticmethod
    def _get_next_entry_number(org_id: UUID) -> int:
        """
        Get next journal entry number.

        Args:
            org_id: Organisation ID

        Returns:
            Next entry number as integer (e.g., 42)
        """
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT core.get_next_document_number(%s, %s)", [str(org_id), "JOURNAL_ENTRY"]
            )
            fetched = cursor.fetchone()
        next_num: int = fetched[0] if fetched else 0

        return next_num

    @staticmethod
    def _get_fiscal_period(org_id: UUID, entry_date: date) -> FiscalPeriod | None:
        """
        Get open fiscal period for date.

        Args:
            org_id: Organisation ID
            entry_date: Entry date

        Returns:
            FiscalPeriod instance or None
        """
        try:
            return FiscalPeriod.objects.get(
                org_id=org_id, start_date__lte=entry_date, end_date__gte=entry_date, is_open=True
            )
        except FiscalPeriod.DoesNotExist:
            return None

    @staticmethod
    def _validate_fiscal_period(org_id: UUID, period_id: UUID) -> FiscalPeriod:
        """
        Validate fiscal period exists and is open.

        Args:
            org_id: Organisation ID
            period_id: Fiscal period ID

        Returns:
            FiscalPeriod instance

        Raises:
            ValidationError: If period is closed
            ResourceNotFound: If period doesn't exist
        """
        try:
            period = FiscalPeriod.objects.get(id=period_id, org_id=org_id)
            if not period.is_open:
                raise ValidationError(f"Fiscal period '{period.label}' is closed.")
            return period
        except FiscalPeriod.DoesNotExist as exc:
            raise ResourceNotFound(f"Fiscal period {period_id} not found") from exc

    @staticmethod
    def _resolve_control_account(
        org_id: UUID,
        *,
        code: str,
        names: tuple[str, ...],
        sub_type_code: str | None = None,
        label: str,
        hint: str,
    ) -> Account:
        """
        Resolve a control account EXACTLY and fail closed (P5/H-4).

        Order: exact code -> exact name -> account_sub_type code; header
        accounts are never eligible. The pre-P5 resolvers broad-matched
        whole account types with an unordered .first() — output tax landed
        on 2200 Accrued Expenses and AR could land on any asset. On a
        compliance path, an unknown GL account must raise, never guess.
        """
        base = Account.objects.filter(org_id=org_id, is_header=False, is_active=True)

        account = base.filter(code=code).first()
        if account:
            return account

        account = base.filter(name__in=names).first()
        if account:
            return account

        if sub_type_code:
            account = base.filter(account_sub_type__code=sub_type_code).first()
            if account:
                return account

        raise ValidationError(f"No {label} control account found (expected code {code}). {hint}")

    @staticmethod
    def _get_ar_account(org_id: UUID) -> Account:
        """Accounts Receivable: 1200, fail-closed (P5/H-4)."""
        return JournalService._resolve_control_account(
            org_id,
            code="1200",
            names=("Accounts Receivable",),
            sub_type_code="ACCOUNTS_RECEIVABLE",
            label="Accounts Receivable",
            hint="Please set up your Chart of Accounts.",
        )

    @staticmethod
    def _get_ap_account(org_id: UUID) -> Account:
        """Accounts Payable: 2100, fail-closed (P5/H-4)."""
        return JournalService._resolve_control_account(
            org_id,
            code="2100",
            names=("Accounts Payable",),
            sub_type_code="ACCOUNTS_PAYABLE",
            label="Accounts Payable",
            hint="Please set up your Chart of Accounts.",
        )

    @staticmethod
    def _get_gst_input_account(org_id: UUID) -> Account:
        """GST Input Tax: 1600 (seeded only for GST-registered orgs)."""
        return JournalService._resolve_control_account(
            org_id,
            code="1600",
            names=("GST Input Tax",),
            label="GST Input Tax",
            hint="Is the organisation GST-registered? Seed the GST control "
            "accounts (toggle GST registration or re-run the CoA seed).",
        )

    @staticmethod
    def _get_gst_output_account(org_id: UUID) -> Account:
        """GST Output Tax: 2600 (seeded only for GST-registered orgs)."""
        return JournalService._resolve_control_account(
            org_id,
            code="2600",
            names=("GST Output Tax",),
            label="GST Output Tax",
            hint="Is the organisation GST-registered? Seed the GST control "
            "accounts (toggle GST registration or re-run the CoA seed).",
        )
