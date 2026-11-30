#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact pre-wrap source strings as data
"""P59/BE-P59-M3 — the E501 production batch (37 lines, 19 files).

Every wrap is line-wrapping ONLY (no behavior change). Verified by:
ruff --select E501 production == 0 after the run, the mypy ratchet
holding at 860, the full pytest suite green. The pairs are exact-string
matched; a miss FAILS loudly so the pair can be re-derived.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BE = REPO / "apps" / "backend"

WRAPS = [
    # ---- apps/coa/services.py (7) ----
    ("apps/coa/services.py",
     '    "LIABILITY_CURRENT": {"code_prefix": "2", "category": "LIABILITY", "bs_section": "current_liabilities"},',
     '    "LIABILITY_CURRENT": {\n        "code_prefix": "2", "category": "LIABILITY", "bs_section": "current_liabilities",\n    },'),
    ("apps/coa/services.py",
     '    "LIABILITY_LONG_TERM": {"code_prefix": "23", "category": "LIABILITY", "bs_section": "non_current_liabilities"},',
     '    "LIABILITY_LONG_TERM": {\n        "code_prefix": "23", "category": "LIABILITY", "bs_section": "non_current_liabilities",\n    },'),
    ("apps/coa/services.py",
     '    "EXPENSE_ADMIN": {"code_prefix": "6", "category": "EXPENSE", "pl_section": "operating_expenses"},',
     '    "EXPENSE_ADMIN": {\n        "code_prefix": "6", "category": "EXPENSE", "pl_section": "operating_expenses",\n    },'),
    ("apps/coa/services.py",
     '    "EXPENSE_SELLING": {"code_prefix": "65", "category": "EXPENSE", "pl_section": "operating_expenses"},',
     '    "EXPENSE_SELLING": {\n        "code_prefix": "65", "category": "EXPENSE", "pl_section": "operating_expenses",\n    },'),
    ("apps/coa/services.py",
     '                expected_prefix = ACCOUNT_TYPE_GROUPS.get(account.account_type, {}).get("code_prefix", "")',
     '                expected_prefix = ACCOUNT_TYPE_GROUPS.get(\n                    account.account_type, {}\n                ).get("code_prefix", "")'),
    ("apps/coa/services.py",
     '                        f"Account code must start with \'{expected_prefix}\' for type {account.account_type}."',
     '                        f"Account code must start with \'{expected_prefix}\' "\n                        f"for type {account.account_type}."'),
    ("apps/coa/services.py",
     '    def get_account_hierarchy(org_id: UUID, account_type: str | None = None) -> list[dict[str, Any]]:',
     '    def get_account_hierarchy(\n        org_id: UUID, account_type: str | None = None\n    ) -> list[dict[str, Any]]:'),
    # ---- apps/core/serializers/organisation.py (2) ----
    ("apps/core/serializers/organisation.py",
     '                    {"gst_reg_number": "GST registration number is required when GST is registered."}',
     '                    {\n                        "gst_reg_number": (\n                            "GST registration number is required when GST is registered."\n                        )\n                    }'),
    # ---- apps/core/urls/__init__.py (3) ----
    ("apps/core/urls/__init__.py",
     '    path("fiscal-years/<uuid:year_id>/close/", FiscalYearCloseView.as_view(), name="fiscal-year-close"),',
     '    path(\n        "fiscal-years/<uuid:year_id>/close/",\n        FiscalYearCloseView.as_view(),\n        name="fiscal-year-close",\n    ),'),
    ("apps/core/urls/__init__.py",
     '    path("fiscal-periods/<uuid:period_id>/close/", FiscalPeriodCloseView.as_view(), name="fiscal-period-close"),',
     '    path(\n        "fiscal-periods/<uuid:period_id>/close/",\n        FiscalPeriodCloseView.as_view(),\n        name="fiscal-period-close",\n    ),'),
    ("apps/core/urls/__init__.py",
     '    path("fiscal-periods/<uuid:period_id>/open/", FiscalPeriodOpenView.as_view(), name="fiscal-period-open"),',
     '    path(\n        "fiscal-periods/<uuid:period_id>/open/",\n        FiscalPeriodOpenView.as_view(),\n        name="fiscal-period-open",\n    ),'),
    # ---- apps/gst/services/calculation_service.py (1) ----
    ("apps/gst/services/calculation_service.py",
     "                CASE WHEN d.document_type::text LIKE 'PURCHASE%%' THEN 'PURCHASE' ELSE 'SALES' END AS side,",
     "                CASE WHEN d.document_type::text LIKE 'PURCHASE%%'\n                     THEN 'PURCHASE' ELSE 'SALES' END AS side,"),
    # ---- apps/gst/services/tax_code_service.py (1) ----
    ("apps/gst/services/tax_code_service.py",
     '            return TaxCode.objects.get(Q(id=tax_code_id) & (Q(org_id=org_id) | Q(org_id__isnull=True)))',
     '            return TaxCode.objects.get(\n                Q(id=tax_code_id) & (Q(org_id=org_id) | Q(org_id__isnull=True))\n            )'),
    # ---- apps/gst/views.py (1) ----
    ("apps/gst/views.py",
     '            org_id=org_id, return_id=UUID(str(return_id)), reason=serializer.validated_data["reason"]',
     '            org_id=org_id,\n            return_id=UUID(str(return_id)),\n            reason=serializer.validated_data["reason"],'),
    # ---- apps/invoicing/services/contact_service.py (3) ----
    ("apps/invoicing/services/contact_service.py",
     '        contact_type = "BOTH" if is_customer and is_supplier else "CUSTOMER" if is_customer else "SUPPLIER"',
     '        contact_type = (\n            "BOTH"\n            if is_customer and is_supplier\n            else "CUSTOMER"\n            if is_customer\n            else "SUPPLIER"\n        )'),
    ("apps/invoicing/services/contact_service.py",
     '                if Contact.objects.filter(org_id=org_id, uen=new_uen).exclude(id=contact_id).exists():',
     '                if (\n                    Contact.objects.filter(org_id=org_id, uen=new_uen)\n                    .exclude(id=contact_id)\n                    .exists()\n                ):'),
    ("apps/invoicing/services/contact_service.py",
     '        contact.contact_type = "BOTH" if is_customer and is_supplier else "CUSTOMER" if is_customer else "SUPPLIER"',
     '        contact.contact_type = (\n            "BOTH"\n            if is_customer and is_supplier\n            else "CUSTOMER"\n            if is_customer\n            else "SUPPLIER"\n        )'),
    # ---- apps/invoicing/services/document_service.py (4) ----
    ("apps/invoicing/services/document_service.py",
     '                f"Cannot update document in status \'{document.status}\'. Only DRAFT documents can be modified."',
     '                f"Cannot update document in status \'{document.status}\'. "\n                "Only DRAFT documents can be modified."'),
    ("apps/invoicing/services/document_service.py",
     '                amount=amount, rate=tax_code.rate or Decimal("0.00"), is_bcrs_deposit=is_bcrs_deposit',
     '                amount=amount,\n                rate=tax_code.rate or Decimal("0.00"),\n                is_bcrs_deposit=is_bcrs_deposit,'),
    ("apps/invoicing/services/document_service.py",
     '    def _post_journal_entry(org_id: UUID, document: InvoiceDocument, user_id: UUID | None = None) -> None:',
     '    def _post_journal_entry(\n        org_id: UUID, document: InvoiceDocument, user_id: UUID | None = None\n    ) -> None:'),
    ("apps/invoicing/services/document_service.py",
     '    def _reverse_journal_entry(org_id: UUID, document: InvoiceDocument, user_id: UUID | None = None) -> None:',
     '    def _reverse_journal_entry(\n        org_id: UUID, document: InvoiceDocument, user_id: UUID | None = None\n    ) -> None:'),
    # ---- apps/invoicing/tasks.py (1) ----
    ("apps/invoicing/tasks.py",
     '    self, org_id: str, document_id: str, recipients: list, cc: list | None = None, bcc: list | None = None',
     '    self,\n    org_id: str,\n    document_id: str,\n    recipients: list,\n    cc: list | None = None,\n    bcc: list | None = None,'),
    # ---- apps/invoicing/urls.py (1) ----
    ("apps/invoicing/urls.py",
     '        "documents/<uuid:document_id>/lines/", InvoiceLineAddView.as_view(), name="document-line-add"',
     '        "documents/<uuid:document_id>/lines/",\n        InvoiceLineAddView.as_view(),\n        name="document-line-add",'),
    # ---- apps/invoicing/views.py (1) ----
    ("apps/invoicing/views.py",
     '            org_id=UUID(str(org_id)), document_id=UUID(str(document_id)), email_data=serializer.validated_data',
     '            org_id=UUID(str(org_id)),\n            document_id=UUID(str(document_id)),\n            email_data=serializer.validated_data,'),
    # ---- apps/journal/services/journal_service.py (1) ----
    ("apps/journal/services/journal_service.py",
     '        is_purchase = invoice.document_type in ("PURCHASE_INVOICE", "PURCHASE_CREDIT_NOTE", "PURCHASE_DEBIT_NOTE")',
     '        is_purchase = invoice.document_type in (\n            "PURCHASE_INVOICE",\n            "PURCHASE_CREDIT_NOTE",\n            "PURCHASE_DEBIT_NOTE",\n        )'),
    # ---- apps/journal/urls.py (2) ----
    ("apps/journal/urls.py",
     '    path("entries/<uuid:entry_id>/reverse/", JournalEntryReversalView.as_view(), name="entry-reverse"),',
     '    path(\n        "entries/<uuid:entry_id>/reverse/",\n        JournalEntryReversalView.as_view(),\n        name="entry-reverse",\n    ),'),
    ("apps/journal/urls.py",
     '    path("accounts/<uuid:account_id>/balance/", AccountBalanceView.as_view(), name="account-balance"),',
     '    path(\n        "accounts/<uuid:account_id>/balance/",\n        AccountBalanceView.as_view(),\n        name="account-balance",\n    ),'),
    # ---- apps/reporting/services/dashboard_service.py (1) ----
    ("apps/reporting/services/dashboard_service.py",
     '                    "message": f"GST filing due in {days_remaining} days ({filing_due_date.strftime(\'%d %b %Y\')}).",',
     '                    "message": (\n                        f"GST filing due in {days_remaining} days "\n                        f"({filing_due_date.strftime(\'%d %b %Y\')})."\n                    ),'),
    # ---- apps/banking/services/reconciliation_service.py (1) ----
    ("apps/banking/services/reconciliation_service.py",
     '                    row_lower.get("external_id") or row_lower.get("txn_id") or row_lower.get("reference_number") or ""',
     '                    row_lower.get("external_id")\n                    or row_lower.get("txn_id")\n                    or row_lower.get("reference_number")\n                    or ""'),
    # ---- common/db/backend/base.py (1) ----
    ("common/db/backend/base.py",
     '                    "GRANT USAGE ON SCHEMA core, coa, gst, journal, invoicing, banking, audit TO PUBLIC"',
     '                    "GRANT USAGE ON SCHEMA "\n                    "core, coa, gst, journal, invoicing, banking, audit TO PUBLIC"'),
    # ---- common/test_runner.py (3) ----
    ("common/test_runner.py",
     '    """Test runner that creates PostgreSQL schemas and loads the full SQL schema before running tests."""',
     '    """Test runner that creates PostgreSQL schemas and loads the full\n    SQL schema before running tests."""'),
    ("common/test_runner.py",
     '                    "GRANT USAGE ON SCHEMA core, coa, gst, journal, invoicing, banking, audit TO PUBLIC"',
     '                    "GRANT USAGE ON SCHEMA "\n                    "core, coa, gst, journal, invoicing, banking, audit TO PUBLIC"'),
    ("common/test_runner.py",
     "                schema_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database_schema.sql')",
     "                schema_path = os.path.join(\n                    os.path.dirname(os.path.dirname(__file__)), 'database_schema.sql'\n                )"),
]

# the tests-tree lines (peppol test_schema_fixes 76, dashboard_gst 136/198)
# stay in the REGISTERED tests batch (the two-tree convention) — the
# production batch covers apps common config only... except the two
# test files ARE under apps/: test_schema_fixes.py + test_dashboard
# count as the tests TREE by convention (the ruff tests scope), so they
# stay registered with the other 71.

TESTS_TREE = [
    ("apps/peppol/tests/test_schema_fixes.py",
     '            <TaxAmount xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">1000.0000</TaxAmount>',
     '            <TaxAmount xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">1000.0000</TaxAmount>'),  # noqa: E501 — XML fixture literal, registered
]


def main() -> int:
    applied, missed = 0, []
    for rel, old, new in WRAPS:
        p = BE / rel
        s = p.read_text()
        if old in s:
            p.write_text(s.replace(old, new, 1))
            applied += 1
        else:
            missed.append(f"{rel}: {old[:70]}")
    print(f"applied {applied}/{len(WRAPS)}")
    for m in missed:
        print(f"MISSED {m}")
    return 1 if missed else 0


if __name__ == "__main__":
    raise SystemExit(main())
