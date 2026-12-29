"""
GSTReturn model for LedgerSG.

Maps to gst.return table.
"""

from django.db import models

from common.models import TenantModel


class GSTReturn(TenantModel):
    """GST Return (F5/F7/F8) model for IRAS filing."""

    # P282 (the ORM RESTRICT mirror): the P278 v1.2.92 rung flipped
    # this FK to ON DELETE RESTRICT at the DB level, but the ORM
    # declaration still cascaded — Django's collector deletes the
    # children first, in Python, so the DB guard never fired on any
    # Django-driven delete (LSG26-M05's privileged-erase scenario,
    # alive on the ORM path). The override mirrors the DB: an org
    # with live statutory records refuses deletion.
    org = models.ForeignKey(
        "core.Organisation",
        on_delete=models.PROTECT,
        db_column="org_id",
        editable=False,
        related_name="%(class)s_set",
    )

    RETURN_TYPES = [
        ("F5", "GST F5 (Standard)"),
        ("F7", "GST F7 (Correction)"),
        ("F8", "GST F8 (Final)"),
    ]

    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("COMPUTED", "Computed"),
        ("REVIEWED", "Reviewed"),
        ("FILED", "Filed"),
        ("AMENDED", "Amended"),
        # P232 (v1.2.74): the F7 request tombstone — an unfiled request
        # whose 14-day window is gone (IRAS deletes the request; the
        # tombstone preserves the revision history the statutory-record
        # doctrine demands — never a DELETE). Outside every ACTIVE set
        # (the uq_gst_return_f7_active partial unique) and every FILEABLE
        # set (FILEABLE_STATUSES) by construction.
        ("EXPIRED", "Expired"),
    ]

    return_type = models.CharField(
        max_length=5, choices=RETURN_TYPES, default="F5", db_column="return_type"
    )
    period_start = models.DateField(db_column="period_start")
    period_end = models.DateField(db_column="period_end")
    # P282 (the retention floor, v1.2.96): the DERIVED statutory
    # stamp (period_end + 5 years — the DB trigger owns it, never a
    # writable value) + the owner's legal hold (blocks even a
    # past-floor purge until released).
    retention_until = models.DateField(
        db_column="retention_until", null=True, editable=False
    )
    legal_hold = models.BooleanField(
        db_column="legal_hold", default=False, editable=False
    )
    filing_due_date = models.DateField(db_column="filing_due_date")

    # F5 Boxes 1-10
    box1_std_rated_supplies = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box1_std_rated_supplies"
    )
    box2_zero_rated_supplies = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box2_zero_rated_supplies"
    )
    box3_exempt_supplies = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box3_exempt_supplies"
    )
    box4_total_supplies = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box4_total_supplies"
    )
    box5_total_taxable_purchases = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box5_total_taxable_purchases"
    )
    box6_output_tax = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box6_output_tax"
    )
    box7_input_tax_claimable = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box7_input_tax_claimable"
    )
    box8_net_gst = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box8_net_gst"
    )
    box9_imports_under_schemes = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box9_imports_under_schemes"
    )
    box10_tourist_refund = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box10_tourist_refund"
    )

    # F5 Boxes 11-15
    box11_bad_debt_relief = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box11_bad_debt_relief"
    )
    box12_pre_reg_input_tax = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box12_pre_reg_input_tax"
    )
    box13_total_revenue = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box13_total_revenue"
    )
    box14_reverse_charge_supplies = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box14_reverse_charge_supplies"
    )
    box15_electronic_marketplace = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box15_electronic_marketplace"
    )

    # P99/A11 (v1.2.8): the current IRAS F5 form's Boxes 16-21 — the
    # low-value-goods / imported-goods half. 16/17/19/21 are MANUAL boxes
    # (captured at filing with override evidence); 18/20 are DERIVED
    # server-side (the DB CHECKs chk_box18_net / chk_box20_total enforce
    # the identities above DRAFT, exactly like box4/box8).
    box16_lvg_marketplace = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box16_lvg_marketplace"
    )
    box17_lvg_own_supply = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box17_lvg_own_supply"
    )
    box18_net_gst_copy = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box18_net_gst_copy"
    )
    box19_deferred_import_gst = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box19_deferred_import_gst"
    )
    box20_total_tax = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box20_total_tax"
    )
    # P151/H-02+M-02 (v1.2.40): the structured filing declaration —
    # the JSONB record written once at the FILED transition (the 21
    # boxes as filed, the computed snapshot with its SHA-256, the
    # structured overrides/amendments arrays, the myTax confirmation).
    # The human-readable `notes` line is RETAINED for display; this is
    # the query/hash surface — the statutory record's own receipt.
    # NULL = a pre-v1.2.40 filing (honestly: no declaration exists).
    filing_declaration = models.JSONField(
        null=True,
        blank=True,
        db_column="filing_declaration",
        help_text=(
            "the structured filing declaration (P151: the boxes as "
            "filed, the computed snapshot + its SHA-256, the overrides "
            "and amendments arrays, the myTax confirmation)"
        ),
    )

    box21_imports_under_scheme = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="box21_imports_under_scheme"
    )

    # P324/N-2 (v1.2.105): the immutable compute-time snapshot — the
    # full 21-box form + the apportionment block persisted AT THE
    # COMPUTE, before any review override writes the row. The filing
    # declaration's computed_snapshot/overrides/snapshot_sha256 build
    # from THIS (never the row the review already overwrote — the r5
    # audit's N-2: the statutory evidence recorded reviewed figures as
    # "computed" and hashed the wrong baseline). NULL = a pre-rung row
    # (the honest no-snapshot state; the declaration falls back to the
    # row-at-filing read with the snapshot_source disclosure).
    computed_boxes_snapshot = models.JSONField(
        null=True,
        blank=True,
        db_column="computed_boxes_snapshot",
        help_text=(
            "the immutable full-21-box compute-time snapshot + the "
            "apportionment block (P324/N-2 — the filing declaration's "
            "computed_baseline source)"
        ),
    )
    # P324/N-2 (v1.2.105): the review-stage override evidence — the
    # per-box records ({box, computed, reviewed, reviewer, reason, at})
    # written by review_return's boxes lane; the declaration's
    # overrides/override_divergence arrays build from THIS.
    review_evidence = models.JSONField(
        null=True,
        blank=True,
        db_column="review_evidence",
        help_text=(
            "the per-box review-stage override evidence records "
            "(P324/N-2 — the reviewer, the reason, the time, the "
            "computed-vs-reviewed pair per box)"
        ),
    )

    # P189/M-08 (v1.2.52): the F8's three explicit retained-asset
    # declarations — the operator's filing-declaration evidence (the
    # audit's "explicit zero/exception declarations"): the stated
    # total, the explicit ZERO declaration, the going-concern
    # EXCEPTION declaration. NULL = a pre-v1.2.52 F8 (no declaration
    # exists — the honest state, the P151 doctrine). Written only on
    # DRAFT/REVIEWED F8s; the FILED record is immutable.
    retained_asset_declaration = models.JSONField(
        null=True,
        blank=True,
        db_column="retained_asset_declaration",
        help_text=(
            "the F8's retained-asset declarations (P189: the stated "
            "total + the explicit zero + the going-concern exception)"
        ),
    )

    # P109 (v1.2.17): the partial-exemption apportionment block — the
    # stored workings the 2026-12-06 audits' M-02 asked for. Statutory
    # basis: IRAS e-Tax Guide "GST: Partial Exemption and Input Tax
    # Recovery" — residual input tax apportioned by the standard method
    # (taxable / total supplies), the ratio rounded to the nearest WHOLE
    # percent (para 7.2); the De Minimis rule (reg 28): exempt supplies
    # <= an average of $40,000 a month AND <= 5% of taxable+exempt
    # supplies -> all input tax claimable (the flag DISCLOSES only).
    residual_input_tax = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="residual_input_tax"
    )
    apportionment_rate = models.SmallIntegerField(
        null=True, blank=True, db_column="apportionment_rate"
    )
    apportioned_input_tax = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="apportioned_input_tax"
    )
    # P120 (audit 2 H-02): the FX-fallback disclosure — the count of
    # contributing rows read via the transaction-currency fallback
    # (unstamped base amounts). Disclosure only.
    legacy_fallback_rows = models.IntegerField(
        default=0, db_column="legacy_fallback_rows"
    )
    # P183 (v1.2.51, audit 2's H-03 / audit 1's AUD-06 — ADR-P183):
    # Box 13's basis moved to the P&L (the GL journal read on
    # REVENUE-typed accounts). The pre-P183 document-sum survives as
    # the disclosed reconciliation basis + the variance (the P120
    # legacy_fallback_rows disclosure pattern — a non-zero variance
    # WARNs, the filer never files a divergent figure blind).
    box13_document_basis = models.DecimalField(
        max_digits=19,
        decimal_places=4,
        default=0,
        db_column="box13_document_basis",
        help_text=(
            "the pre-P183 document-sum Box 13 (the sales-side supply-box "
            "aggregation — the disclosed reconciliation basis)"
        ),
    )
    box13_gl_variance = models.DecimalField(
        max_digits=19,
        decimal_places=4,
        default=0,
        db_column="box13_gl_variance",
        help_text=(
            "box13_total_revenue minus box13_document_basis (the "
            "disclosed divergence: journal-only revenue, non-REVENUE "
            "document lines, the tax-point/entry-date window difference)"
        ),
    )
    # P228 (W1, v1.2.71): the STORED out-of-scope figure — the compute's
    # own OOS accumulation, persisted (the legacy_fallback_rows
    # precedent). The P227 read-time derivation was FALSE on legacy
    # pre-P183 rows (the basis/variance pair landed as DEFAULT 0 with
    # no backfill — a legacy row derived its ENTIRE revenue as
    # out-of-scope, and the legacy/computed-pure-OS shapes are
    # stored-identical); legacy rows keep DEFAULT 0, computed rows
    # disclose the true figure.
    box13_out_of_scope = models.DecimalField(
        max_digits=19,
        decimal_places=4,
        default=0,
        db_column="box13_out_of_scope",
        help_text=(
            "the out-of-scope supplies figure (SALES-side, no F5 supply "
            "box — the LSG10-L03 reconciling item, stored at compute)"
        ),
    )
    de_minimis_satisfied = models.BooleanField(
        default=False, db_column="de_minimis_satisfied"
    )
    # P156 (v1.2.42, audit 1's M-09): the partial-exemption completion —
    # the regulation-33 numerator split (para 7.1(d)(i)), the Regulation
    # 35 Test flag (para 6.2), and the reg 29(3) incidental-exempt
    # declaration (the DENOMINATOR deduction, the formula's N2/N3).
    # Box 3 keeps EVERY exempt supply (the F5 box rule); these are the
    # stored workings the disclosure and the longer-period adjustment
    # read (paras 8.9-8.10).
    exempt_reg33_supplies = models.DecimalField(
        max_digits=19, decimal_places=4, default=0, db_column="exempt_reg33_supplies"
    )
    exempt_incidental_supplies = models.DecimalField(
        max_digits=19, decimal_places=4, default=0,
        db_column="exempt_incidental_supplies",
    )
    reg35_test_satisfied = models.BooleanField(
        default=False, db_column="reg35_test_satisfied"
    )

    # Status & Workflow
    status = models.CharField(
        max_length=20, default="DRAFT", db_column="status", choices=STATUS_CHOICES
    )
    computed_at = models.DateTimeField(null=True, blank=True, db_column="computed_at")
    # P149/Leg A (v1.2.38): the payment rung — the settlement evidence
    # on the FILED statutory record (one-shot; NULL = unpaid; the
    # lifecycle status is never mutated by a payment).
    paid_at = models.DateTimeField(null=True, blank=True, db_column="paid_at")
    payment_amount = models.DecimalField(
        max_digits=19, decimal_places=4, null=True, db_column="payment_amount"
    )
    payment_reference = models.CharField(
        max_length=100, null=True, blank=True, db_column="payment_reference"
    )
    reviewed_at = models.DateTimeField(null=True, blank=True, db_column="reviewed_at")
    reviewed_by = models.ForeignKey(
        "AppUser", null=True, blank=True, on_delete=models.SET_NULL, db_column="reviewed_by"
    )
    filed_at = models.DateTimeField(null=True, blank=True, db_column="filed_at")
    filed_by = models.ForeignKey(
        "AppUser",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        db_column="filed_by",
        related_name="filed_gst_returns",
    )
    # CRITICAL FIX: SQL has iras_confirmation, not filing_reference
    iras_confirmation = models.CharField(max_length=50, blank=True, db_column="iras_confirmation")
    notes = models.TextField(blank=True, db_column="notes")
    # P231 (v1.2.73): the F7 supersession lineage — the amendment-
    # request lifecycle's own triple (the LSG9-M03 redesign; the
    # design record: docs/ADR-P231-F7-supersession.md).
    # source_return: the FILED record this F7 corrects (an F5, F7 or
    # F8 — the period's latest filed record, myTax's own lineage
    # truth; NULL = a pre-rung row, the honest legacy state). The
    # successor-owned link keeps the statutory source row immutable
    # post-filing (the write-once doctrine).
    # requested_at: the request clock's anchor — the IRAS 14-day
    # expiry runs from the REQUEST, never the row's created_at.
    # revision_no: the period's F7 sequence (1-based, stamped under
    # the source row lock — the successive-supersession identity:
    # F5→F7→F7 produces revisions 1 and 2 as DISTINCT linked records).
    source_return = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        db_column="source_return_id",
        related_name="successor_requests",
    )
    requested_at = models.DateTimeField(
        null=True,
        blank=True,
        db_column="requested_at",
        help_text=(
            "the F7 amendment request's own clock anchor (the IRAS "
            "14-day filing window runs from the request — "
            "docs/ADR-P231-F7-supersession.md)"
        ),
    )
    revision_no = models.IntegerField(
        null=True,
        blank=True,
        db_column="revision_no",
        help_text=(
            "the period's F7 amendment sequence (1-based — the "
            "successive-supersession identity)"
        ),
    )

    class Meta:
        managed = False
        db_table = 'gst"."return'
