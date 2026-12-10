"""P155 / audit 2's M-07 — the GST-registration turnover monitor.

The gap (validated at source at ``ac594185``): ``gst.threshold_snapshot``
sat DDL-staged since the P124-P132 audit-coverage rungs — table, UNIQUE,
threshold default, alert vocabulary, its own DB audit trigger — with NO
model, service, view or task ever wired. A growing SMB could cross the
IRAS S$1M compulsory-registration liability unknowingly.

The design (NO schema rung — the DDL is the contract):

- ``compute_turnover(org_id, as_of)`` — the READ. The rolling 12-month
  taxable turnover is **Box 1 + Box 2** (standard-rated + zero-rated
  supplies — the IRAS taxable-turnover basis for registration), computed
  by the SAME audited F5 box aggregation the F7 proposal rides
  (``GSTCalculationService.get_f5_box_amounts`` — one implementation,
  one truth; the posting-type/status/sign/FX-base guards all ride).
  The PROSPECTIVE view is the trailing 90-day Box1+2 annualised × 4 —
  a disclosed run-rate basis, never an invented projection (the
  refusal-to-invent doctrine; the operator's own expectation stays
  theirs to declare).
- The alert mapping is the DDL's own vocabulary
  (``CHECK (alert_level IN ('NONE','WATCH','WARNING','CRITICAL'))``):

      CRITICAL — retrospective >= 100% (the liability crossed on actual
                  evidence — IRAS: register within 30 days)
      WARNING  — prospective >= 100% (the expected-liability rule)
      WATCH    — either >= 80% (the audit's notify band)
      NONE     — otherwise

- ``record_snapshot(org_id, as_of)`` — the upsert on the DDL's own
  ``UNIQUE(org_id, snapshot_date)``: a same-day re-record updates the
  row, never duplicates it. The DB trigger
  (``trg_audit_threshold_snapshot`` → ``audit.log_change()``) lands the
  audit row the remedy demands — no app-level emit.
- ``record_all_org_snapshots(as_of)`` — the monthly beat sweep over the
  monitor's target class: orgs with ``gst_registered = False`` (the
  table comment's own scope — "non-GST-registered businesses"). A
  registered org's row is information, not a monitor duty; the sweep
  never mints one.
"""

from __future__ import annotations

import logging
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from apps.core.models import Organisation, ThresholdSnapshot
from apps.gst.services.calculation_service import GSTCalculationService

if TYPE_CHECKING:
    from uuid import UUID

logger = logging.getLogger("ledgersg.gst")

# The IRAS compulsory-registration threshold — the DDL's own default
# (``gst.threshold_snapshot.threshold_amount NUMERIC(12,4) DEFAULT
# 1000000.0000``, database_schema.sql:951). A named service constant
# (the P100 numbering doctrine); the test gate pins it to the DDL.
REGISTRATION_THRESHOLD = Decimal("1000000.0000")

# The rolling window (12 months) and the prospective run-rate window
# (a quarter, annualised × 4). The IRAS retrospective basis.
ROLLING_WINDOW_DAYS = 365
PROSPECTIVE_WINDOW_DAYS = 90
PROSPECTIVE_ANNUALISATION = Decimal("4")

# The alert bands — the audit's own remedy ("notify-at-80% and
# alert-at-100%") mapped onto the DDL's four-level vocabulary.
WATCH_PCT = Decimal("80.00")
ALERT_PCT = Decimal("100.00")


def _quantized_pct(amount: Decimal, threshold: Decimal) -> Decimal:
    """amount/threshold × 100 at 2dp HALF_UP (the house discipline)."""
    if threshold <= 0:  # pragma: no cover — the constant is positive
        return Decimal("0.00")
    return ((amount / threshold) * Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


def evaluate_alert_level(
    retrospective_pct: Decimal, prospective_pct: Decimal
) -> str:
    """The level for a computed pair, per the DDL's vocabulary.

    The retrospective basis outranks: actual evidence of the crossed
    threshold is the compulsory-registration trigger itself (CRITICAL);
    the projected crossing is the earlier-warning band (WARNING).
    """
    if retrospective_pct >= ALERT_PCT:
        return "CRITICAL"
    if prospective_pct >= ALERT_PCT:
        return "WARNING"
    if retrospective_pct >= WATCH_PCT or prospective_pct >= WATCH_PCT:
        return "WATCH"
    return "NONE"


def _window_amount(org_id: UUID, start: date, end: date) -> Decimal:
    """Box 1 + Box 2 over [start, end] — the taxable-supplies basis.

    The box compute returns the money values as 2-dp STRINGS (its own
    payload contract); the Decimal() cast is the seam (the P153 F7
    proposal's own read pattern).
    """
    boxes = GSTCalculationService.get_f5_box_amounts(
        org_id, start.isoformat(), end.isoformat()
    )
    return Decimal(boxes["box1"]) + Decimal(boxes["box2"])


def compute_turnover(org_id: UUID, as_of: date | None = None) -> dict[str, str | bool]:
    """The live turnover status — a pure READ (the P144 doctrine).

    Returns the plain dict the status view and the snapshot recorder
    share: both pcts, both views, the level, and ``monitored`` (the
    org's registration posture — the monitor's target class is the
    unregistered org; the DDL comment's own scope).
    """
    if as_of is None:
        from django.utils import timezone

        as_of = timezone.localdate()  # the P109 SGT-aligned clock

    org = Organisation.objects.get(id=org_id)

    rolling_start = as_of - timedelta(days=ROLLING_WINDOW_DAYS)
    prospective_start = as_of - timedelta(days=PROSPECTIVE_WINDOW_DAYS)

    rolling_12m = _window_amount(org_id, rolling_start, as_of)
    prospective_run = _window_amount(org_id, prospective_start, as_of)
    prospective_annualized = prospective_run * PROSPECTIVE_ANNUALISATION

    retrospective_pct = _quantized_pct(rolling_12m, REGISTRATION_THRESHOLD)
    prospective_pct = _quantized_pct(
        prospective_annualized, REGISTRATION_THRESHOLD
    )

    return {
        "as_of": as_of.isoformat(),
        "rolling_12m_taxable": str(rolling_12m.quantize(Decimal("0.01"))),
        "prospective_annualized": str(
            prospective_annualized.quantize(Decimal("0.01"))
        ),
        "prospective_basis": (
            f"trailing {PROSPECTIVE_WINDOW_DAYS}-day taxable turnover "
            f"annualised × {PROSPECTIVE_ANNUALISATION} (the disclosed "
            "run-rate basis — the operator's own IRAS expectation stays "
            "theirs to declare)"
        ),
        "threshold": str(REGISTRATION_THRESHOLD),
        "retrospective_pct": str(retrospective_pct),
        "prospective_pct": str(prospective_pct),
        "alert_level": evaluate_alert_level(
            retrospective_pct, prospective_pct
        ),
        "monitored": not org.gst_registered,
    }


def record_snapshot(
    org_id: UUID, as_of: date | None = None
) -> ThresholdSnapshot:
    """Record the day's snapshot — the upsert on UNIQUE(org_id,
    snapshot_date). The DB audit trigger lands the audit row.

    Returns the persisted ThresholdSnapshot row.
    """
    if as_of is None:
        from django.utils import timezone

        as_of = timezone.localdate()

    status = compute_turnover(org_id, as_of=as_of)

    snapshot, _created = ThresholdSnapshot.objects.update_or_create(
        org_id=org_id,
        snapshot_date=as_of,
        defaults={
            "rolling_12m_revenue": Decimal(status["rolling_12m_taxable"]),
            "threshold_amount": Decimal(status["threshold"]),
            "threshold_pct": Decimal(status["retrospective_pct"]),
            "alert_level": status["alert_level"],
        },
    )
    logger.info(
        "turnover_snapshot: org=%s date=%s level=%s pct=%s",
        org_id,
        as_of.isoformat(),
        status["alert_level"],
        status["retrospective_pct"],
    )
    return snapshot


def record_all_org_snapshots(as_of: date | None = None) -> int:
    """The beat sweep: snapshot every NON-registered org (the monitor's
    target class — the registered org's registration question is
    answered). Idempotent via the upsert; returns the recorded count
    for the beat log.
    """
    if as_of is None:
        from django.utils import timezone

        as_of = timezone.localdate()

    # P174: the org list rides the SECURITY DEFINER
    # core.list_organisation_ids(p_unregistered_only => TRUE) -- the
    # NULL-GUC worker's own ORM iteration sees ZERO orgs under the RLS
    # SELECT policy (how the M-07 snapshot cadence silently died in
    # the app-role deployment shape); the monitor's own
    # unregistered+active filter rides the lister's parameters (the
    # caller cannot apply it -- it cannot see orgs), and each snapshot
    # runs inside its org's tenant_context (the RLS-bound F5 read +
    # the snapshot INSERT both need it on a real worker).
    from django.db import connection

    from common.tenant_context import tenant_context

    recorded = 0
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM core.list_organisation_ids(TRUE, TRUE)"
        )
        org_ids = [row[0] for row in cursor.fetchall()]
    for org_id in org_ids:
        with tenant_context(str(org_id)):
            record_snapshot(org_id, as_of=as_of)
        recorded += 1
    logger.info("turnover_sweep: recorded=%s date=%s", recorded, as_of)
    return recorded
