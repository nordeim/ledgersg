"""
GST URL configuration.

Routes for tax codes, GST calculations, and GST returns.
"""

from django.urls import path

from .views import (
    GSTAllocationLinkCashView,
    GSTCalculateDocumentView,
    GSTCalculateView,
    GSTReturnAllocationsView,
    GSTReturnAmendView,
    GSTReturnCreateF8View,
    GSTReturnDeadlinesView,
    GSTReturnDeclareFinalView,
    GSTReturnDetailView,
    GSTReturnExtendF7DeadlineView,
    GSTReturnF7ProposalView,
    GSTReturnFileView,
    GSTReturnIncidentalExemptView,
    GSTReturnListCreateView,
    GSTReturnLPAProposalView,
    GSTReturnPayView,
    GSTReturnRequestF7View,
    GSTReturnRetainedAssetRowView,
    GSTReturnRetainedAssetsView,
    GSTReturnReviewView,
    GSTReturnSettlementView,
    GSTTurnoverSnapshotsView,
    GSTTurnoverStatusView,
    TaxCodeDetailView,
    TaxCodeIrasInfoView,
    TaxCodeListCreateView,
)

app_name = "gst"

urlpatterns = [
    # Tax codes
    path("tax-codes/", TaxCodeListCreateView.as_view(), name="tax-code-list-create"),
    path("tax-codes/iras-info/", TaxCodeIrasInfoView.as_view(), name="tax-code-iras-info"),
    path("tax-codes/<uuid:tax_code_id>/", TaxCodeDetailView.as_view(), name="tax-code-detail"),
    # GST calculations
    path("calculate/", GSTCalculateView.as_view(), name="gst-calculate"),
    path("calculate/document/", GSTCalculateDocumentView.as_view(), name="gst-calculate-document"),
    # GST returns
    path("returns/", GSTReturnListCreateView.as_view(), name="gst-return-list-create"),
    path("returns/deadlines/", GSTReturnDeadlinesView.as_view(), name="gst-return-deadlines"),
    # P232 (LSG9-M04): the F8 final return's PUBLIC creation — the
    # deregistration journey's own statutory step (the step-up-gated
    # route over the previously test-only create_f8_final service
    # seam; the uuid converter keeps this literal path from ever
    # matching the <uuid:return_id> patterns below).
    path(
        "returns/create-f8/",
        GSTReturnCreateF8View.as_view(),
        name="gst-return-create-f8",
    ),
    path("returns/<uuid:return_id>/", GSTReturnDetailView.as_view(), name="gst-return-detail"),
    path("returns/<uuid:return_id>/file/", GSTReturnFileView.as_view(), name="gst-return-file"),
    path("returns/<uuid:return_id>/amend/", GSTReturnAmendView.as_view(), name="gst-return-amend"),
    # P10/H-3: the review edge was service-real but unrouted — the F5
    # state machine could not be walked by any client.
    path(
        "returns/<uuid:return_id>/review/",
        GSTReturnReviewView.as_view(),
        name="gst-return-review",
    ),
    path(
        "returns/<uuid:return_id>/pay/",
        GSTReturnPayView.as_view(),
        name="gst-return-pay",
    ),
    # P239/M05-deeper (ADR-P239): the settlement-allocation ledger —
    # the append-only allocations (partial/over/refund/correction
    # states, the idempotency key) beside the one-shot pay seam, and
    # the liability/cash reconciliation read.
    path(
        "returns/<uuid:return_id>/allocations/",
        GSTReturnAllocationsView.as_view(),
        name="gst-return-allocations",
    ),
    # P245 (LSG16-M03's cash half): the allocation's cash-evidence
    # link — the member-level write beside the ledger's own rows.
    path(
        "returns/<uuid:return_id>/allocations/<uuid:allocation_id>/"
        "link-cash/",
        GSTAllocationLinkCashView.as_view(),
        name="gst-allocation-link-cash",
    ),
    path(
        "returns/<uuid:return_id>/settlement/",
        GSTReturnSettlementView.as_view(),
        name="gst-return-settlement",
    ),
    # P153/M-04: the F7 pair — the request (the P111 service seam, the
    # P153 routing fix) + the assistance view (the proposal read)
    path(
        "returns/<uuid:return_id>/request-f7/",
        GSTReturnRequestF7View.as_view(),
        name="gst-return-request-f7",
    ),
    path(
        "returns/<uuid:return_id>/f7-proposal/",
        GSTReturnF7ProposalView.as_view(),
        name="gst-return-f7-proposal",
    ),
    # P231/LSG9-M03: the IRAS officer's deadline extension — the
    # auditor exception to the F7 request's 14-day window (recorded
    # BEFORE filing, on an ACTIVE F7, with the evidence trail)
    path(
        "returns/<uuid:return_id>/extend-f7-deadline/",
        GSTReturnExtendF7DeadlineView.as_view(),
        name="gst-return-extend-f7-deadline",
    ),
    # P156/M-09 (audit 1): the partial-exemption completion pair — the
    # reg 29(3) incidental-exempt declaration (the DENOMINATOR
    # deduction, the formula's N2/N3) + the longer-period adjustment
    # proposal (the paras 8.9-8.10 recompute over the tax year)
    path(
        "returns/<uuid:return_id>/incidental-exempt/",
        GSTReturnIncidentalExemptView.as_view(),
        name="gst-return-incidental-exempt",
    ),
    path(
        "returns/<uuid:return_id>/lpa-proposal/",
        GSTReturnLPAProposalView.as_view(),
        name="gst-return-lpa-proposal",
    ),
    # P189/M-08 (audit 2): the F8 retained-asset schedule + the
    # final-return declarations — the completeness gap the disclosure
    # never covered (the open market value, the historical input-tax
    # fact, the going-concern exception; the explicit zero + exception
    # declarations with the filing-declaration evidence)
    path(
        "returns/<uuid:return_id>/retained-assets/",
        GSTReturnRetainedAssetsView.as_view(),
        name="gst-return-retained-assets",
    ),
    path(
        "returns/<uuid:return_id>/retained-assets/<uuid:asset_id>/",
        GSTReturnRetainedAssetRowView.as_view(),
        name="gst-return-retained-asset-row",
    ),
    path(
        "returns/<uuid:return_id>/declare-final/",
        GSTReturnDeclareFinalView.as_view(),
        name="gst-return-declare-final",
    ),
    # P155/M-07 (audit 2): the GST-registration turnover monitor —
    # the live status read (pure READ, the P144 doctrine) + the
    # snapshot record (CanFileGST; the DB audit trigger lands the row)
    path(
        "turnover-status/",
        GSTTurnoverStatusView.as_view(),
        name="gst-turnover-status",
    ),
    path(
        "turnover-snapshots/",
        GSTTurnoverSnapshotsView.as_view(),
        name="gst-turnover-snapshots",
    ),
]
