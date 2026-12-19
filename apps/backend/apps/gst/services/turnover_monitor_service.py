"""P155 / audit 2's M-07 — the GST-registration turnover monitor;
P182 / audit 2's H-02 — the STATUTORY basis redesign (ADR-P182,
``docs/ADR-P182-registration-monitor-statutory-basis.md``).

The P155 design rode a rolling 365-day window with ``>=`` triggers and
a trailing-90-day annualisation x4 as the prospective WARNING driver.
Audit 2's H-02 (the standing register's head, the IRAS registration
page verified by the audit and re-cross-verified at P182): IRAS's
tests are the completed CALENDAR YEAR strictly ``more than`` S$1m
(the application window closing 30 January), capital-asset sales
EXCLUDED from registration turnover, and the prospective test is the
operator's own EVIDENCED expectation — never a platform
extrapolation. The P182 basis:

- ``_registration_turnover(org_id, start, end)`` — the monitor's own
  read: the sales-side Box 1 + Box 2 basis (the same tax-point /
  posting-type / status / sign / BCRS guards the F5 compute rides),
  joined to the COA so sales lines posted to FIXED_ASSET-sub-typed GL
  accounts (the seed chart's 1510/1520/1530 vocabulary) are identified
  as capital-asset sales. Returns the taxable total AND the
  capital-asset amount (the exclusion is disclosed, never silently
  dropped). The F5/F7 compute itself is UNTOUCHED — the return's own
  statute still carries the sale in Box 1/Box 6 (one sale, two
  statutes).
- ``compute_turnover(org_id, as_of)`` — the READ. The statutory basis
  is the completed calendar year preceding ``as_of``
  (``basis_year = as_of.year - 1``), capital-asset-excluded; the
  rolling 12-month run-rate and the trailing quarter's annualisation
  stay DISCLOSED INFORMATION (never a statutory driver); the
  prospective view is the operator's declared forecast (the P157
  policy key ``gst_registration_forecast`` — the amount, the REQUIRED
  evidence basis, the effective window), read through the same seam
  the MFA/classification policies ride.
- The alert mapping is the DDL's own vocabulary
  (``CHECK (alert_level IN ('NONE','WATCH','WARNING','CRITICAL'))``):

      CRITICAL — the statutory calendar-year turnover strictly > 1m
                  (the completed-CY evidence; the application window
                  closes 30 January of the following year — the alert
                  carries the deadline and the overdue state)
      WARNING  — the declared forecast strictly > 1m, effective at
                  as_of (the IRAS prospective test — evidenced)
      WATCH    — the rolling run-rate or the declared forecast >= 80%
                  (the audit's notify band — a courtesy notification,
                  never a statutory determination)
      NONE     — otherwise

  The comparisons ride the AMOUNTS, never the quantized pcts: a
  S$1,000,000.01 crossing quantizes to a displayed 100.00% — the
  pre-P182 pct-based comparison would have hidden the one-cent
  crossing (the strict-``>`` trap symmetric to the old ``>=`` trap).
- ``record_snapshot(org_id, as_of)`` — the upsert on the DDL's own
  ``UNIQUE(org_id, snapshot_date)``: a same-day re-record updates the
  row, never duplicates it. The v1.2.51 rung's two additive columns
  (``statutory_cy_revenue`` + ``forecast_amount``) land the statutory
  evidence alongside the informational run-rate. The DB trigger
  (``trg_audit_threshold_snapshot`` → ``audit.log_change()``) lands
  the audit row the remedy demands — no app-level emit.
- ``record_all_org_snapshots(as_of)`` — the monthly beat sweep over
  the monitor's target class: orgs with ``gst_registered = False``
  (UNCHANGED from P155/P174 — the definer-function org lister rides
  the RLS posture the P174/P177 seams pin).
"""

from __future__ import annotations

import logging
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import TYPE_CHECKING, cast

from apps.core.models import Organisation, ThresholdSnapshot

if TYPE_CHECKING:
    from uuid import UUID

logger = logging.getLogger("ledgersg.gst")

# The IRAS compulsory-registration threshold — the DDL's own default
# (``gst.threshold_snapshot.threshold_amount NUMERIC(12,4) DEFAULT
# 1000000.0000``, database_schema.sql:951). A named service constant
# (the P100 numbering doctrine); the test gate pins it to the DDL.
REGISTRATION_THRESHOLD = Decimal("1000000.0000")

# The informational run-rate window (12 months) and the disclosed
# trailing-quarter annualisation (x4) — INFORMATION ONLY since P182
# (never a statutory driver; a mid-year rolling crossing is the WATCH
# notify band at most).
ROLLING_WINDOW_DAYS = 365
PROSPECTIVE_WINDOW_DAYS = 90
PROSPECTIVE_ANNUALISATION = Decimal("4")

# The alert bands — the audit's own remedy ("notify-at-80% and
# alert-at-100%") mapped onto the DDL's four-level vocabulary. The
# statutory levels (CRITICAL/WARNING) compare the AMOUNTS strictly
# (IRAS's "more than"); the notify band is inclusive on the pcts.
WATCH_PCT = Decimal("80.00")
ALERT_PCT = Decimal("100.00")

# The application window: IRAS requires the registration application
# within 30 days of the calendar year's end — the window closes
# 30 January of the year following the crossed calendar year.
APPLICATION_DEADLINE_MONTH = 1
APPLICATION_DEADLINE_DAY = 30

# The capital-asset exclusion's own anchor: the COA sub-type that
# classifies the fixed-asset accounts (the seed chart's 1510 Office
# Equipment / 1520 Furniture & Fittings / 1530 Computer Equipment).
CAPITAL_ASSET_SUB_TYPE = "FIXED_ASSET"

# The posting document types — the same P11/H-3 guard the F5 compute
# rides (quotes and purchase orders never post).
_REGISTRATION_POSTING_TYPES = (
    "SALES_INVOICE",
    "SALES_CREDIT_NOTE",
    "SALES_DEBIT_NOTE",
    "PURCHASE_INVOICE",
    "PURCHASE_CREDIT_NOTE",
    "PURCHASE_DEBIT_NOTE",
)


def _quantized_pct(amount: Decimal, threshold: Decimal) -> Decimal:
    """amount/threshold × 100 at 2dp HALF_UP (the house discipline).

    DISPLAY ONLY since P182 — the level decisions compare the amounts
    (a S$1,000,000.01 crossing displays as 100.00%; a pct-based
    strict comparison would hide the one-cent crossing).
    """
    if threshold <= 0:  # pragma: no cover — the constant is positive
        return Decimal("0.00")
    return ((amount / threshold) * Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


def evaluate_alert_level(
    statutory_cy_taxable: Decimal,
    forecast_amount: Decimal | None,
    rolling_taxable: Decimal,
    threshold: Decimal = REGISTRATION_THRESHOLD,
) -> str:
    """The level for the three bases, per the DDL's vocabulary (P182).

    The amounts compare strictly (IRAS's "more than"): exactly
    S$1m never fires the statutory levels. The notify band rides the
    inclusive 80% line (the audit's own remedy). The declared forecast
    participates only when present (None = no effective declaration —
    the prospective test is the operator's own evidenced statement).
    """
    if statutory_cy_taxable > threshold:
        return "CRITICAL"
    if forecast_amount is not None and forecast_amount > threshold:
        return "WARNING"
    watch_line = (WATCH_PCT / Decimal("100")) * threshold
    if rolling_taxable >= watch_line or (
        forecast_amount is not None and forecast_amount >= watch_line
    ):
        return "WATCH"
    return "NONE"


def _registration_turnover(
    org_id: UUID, start: date, end: date
) -> tuple[Decimal, Decimal]:
    """The registration-basis read over [start, end].

    The sales-side Box 1 + Box 2 basis (standard-rated + zero-rated
    supplies — the IRAS taxable-turnover basis), the SAME tax-point /
    posting-type / status / sign / BCRS guards the F5 compute rides,
    joined to the COA so FIXED_ASSET-sub-typed sales lines are
    identified. Returns ``(taxable_total, capital_asset_amount)`` —
    the registration turnover is ``total - capital`` and the
    exclusion stays DISCLOSED (never silently dropped).

    The F5/F7 compute itself (``get_f5_box_amounts``) is untouched:
    a capital-asset sale still rides Box 1/Box 6 on the GST return
    (one sale, two statutes — the exclusion is registration-specific).
    """
    from django.db import connection

    placeholders = ", ".join(["%s"] * len(_REGISTRATION_POSTING_TYPES))
    # S608-class documented false positive (the F5 compute's own
    # precedent): the f-string interpolates ONLY the %s placeholder
    # list; every value flows through the params list.
    query = f"""
        SELECT
            CASE WHEN ast.code = '{CAPITAL_ASSET_SUB_TYPE}'
                 THEN 1 ELSE 0 END AS is_capital_asset,
            CASE WHEN d.document_type::text LIKE '%%CREDIT_NOTE'
                      OR d.document_type::text = 'PURCHASE_DEBIT_NOTE'
                 THEN -1 ELSE 1 END AS sign,
            SUM(COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)) AS total_amount
        FROM invoicing.document_line dl
        JOIN invoicing.document d ON d.id = dl.document_id
        JOIN gst.tax_code tc ON tc.id = dl.tax_code_id
        JOIN coa.account a ON a.id = dl.account_id
        LEFT JOIN coa.account_sub_type ast ON ast.id = a.account_sub_type_id
        WHERE d.org_id = %s
            AND COALESCE(d.tax_point_date, d.document_date) BETWEEN %s AND %s
            AND d.status IN ('APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE')
            AND d.document_type IN ({placeholders})
            AND d.document_type::text NOT LIKE 'PURCHASE%%'
            AND tc.f5_supply_box IN (1, 2)
            AND COALESCE(dl.is_bcrs_deposit, FALSE) = FALSE
        GROUP BY 1, 2
    """
    with connection.cursor() as cursor:
        cursor.execute(
            query,
            [str(org_id), start.isoformat(), end.isoformat(), *_REGISTRATION_POSTING_TYPES],
        )
        rows = cursor.fetchall()

    taxable_total = Decimal("0.00")
    capital_assets = Decimal("0.00")
    for is_capital, sign, total in rows:
        amount = (total or Decimal("0")) * sign
        taxable_total += amount
        if is_capital:
            capital_assets += amount
    return taxable_total, capital_assets


def _effective_forecast(org: Organisation, as_of: date) -> dict[str, object] | None:
    """The operator's declared forecast, read through the P157 policy
    seam — the prospective test's own evidence.

    A stored row participates only while ``as_of`` falls within its
    effective window; a malformed stored row is IGNORED (never a
    crash of the status read — the validator gate is the write side's
    own duty). Returns the payload's forecast object, or None.
    """
    from apps.core.services.org_policy_service import get_policy

    value = get_policy(org, "gst_registration_forecast")
    if not isinstance(value, dict):
        return None
    try:
        amount = Decimal(str(value["forecast_12m_amount"]))
        eff_from = date.fromisoformat(str(value["effective_from"]))
        eff_to = date.fromisoformat(str(value["effective_to"]))
        basis = str(value["basis"])
        declared_at = str(value.get("declared_at", ""))
    except (KeyError, InvalidOperation, TypeError, ValueError):
        logger.warning(
            "turnover_forecast: org=%s stored declaration malformed — ignored",
            org.id,
        )
        return None
    if not (eff_from <= as_of <= eff_to):
        return None
    if amount <= 0:
        return None
    return {
        "amount": str(amount),
        "pct": str(_quantized_pct(amount, REGISTRATION_THRESHOLD)),
        "basis": basis,
        "declared_at": declared_at,
        "effective_from": eff_from.isoformat(),
        "effective_to": eff_to.isoformat(),
    }


def compute_turnover(
    org_id: UUID, as_of: date | None = None
) -> dict[str, object]:
    """The live turnover status — a pure READ (the P144 doctrine).

    Returns the plain dict the status view and the snapshot recorder
    share: the statutory calendar-year basis (the completed CY
    preceding ``as_of``, capital-asset-excluded, the strict ``>``
    test, the 30-January application deadline and the overdue state),
    the declared evidenced forecast (the WARNING driver), the
    informational rolling run-rate + the disclosed trailing-quarter
    annualisation, and ``monitored`` (the org's registration posture —
    the monitor's target class is the unregistered org).
    """
    if as_of is None:
        from django.utils import timezone

        as_of = timezone.localdate()  # the P109 SGT-aligned clock

    org = Organisation.objects.get(id=org_id)

    basis_year = as_of.year - 1  # the completed calendar year
    cy_start = date(basis_year, 1, 1)
    cy_end = date(basis_year, 12, 31)
    rolling_start = as_of - timedelta(days=ROLLING_WINDOW_DAYS)
    prospective_start = as_of - timedelta(days=PROSPECTIVE_WINDOW_DAYS)

    cy_total, cy_capital = _registration_turnover(org_id, cy_start, cy_end)
    roll_total, roll_capital = _registration_turnover(
        org_id, rolling_start, as_of
    )
    quarter_total, quarter_capital = _registration_turnover(
        org_id, prospective_start, as_of
    )

    statutory_cy_taxable = cy_total - cy_capital
    rolling_taxable = roll_total - roll_capital
    prospective_annualized = (
        quarter_total - quarter_capital
    ) * PROSPECTIVE_ANNUALISATION

    forecast = _effective_forecast(org, as_of)
    forecast_amount = (
        Decimal(str(forecast["amount"])) if forecast is not None else None
    )

    alert_level = evaluate_alert_level(
        statutory_cy_taxable, forecast_amount, rolling_taxable
    )

    application_deadline: date | None = None
    overdue = False
    if alert_level == "CRITICAL":
        # the crossed calendar year's application window: within 30
        # days of the year's end — the window closes 30 January of
        # the following year; an as_of past it carries the overdue
        # state (the liability does not lapse — the deadline is
        # historical)
        application_deadline = date(
            basis_year + 1,
            APPLICATION_DEADLINE_MONTH,
            APPLICATION_DEADLINE_DAY,
        )
        overdue = as_of > application_deadline

    return {
        "as_of": as_of.isoformat(),
        "statutory_basis": (
            f"the completed calendar year {basis_year} (1 Jan - 31 Dec), "
            "capital-asset sales excluded, the strict > S$1M IRAS "
            "retrospective test; the application window closes 30 January"
        ),
        "basis_year": basis_year,
        "statutory_cy_taxable": str(
            statutory_cy_taxable.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        ),
        "capital_assets_excluded": str(cy_capital.quantize(Decimal("0.01"),
            rounding=ROUND_HALF_UP)),
        "rolling_12m_taxable": str(
            rolling_taxable.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        ),
        "rolling_pct": str(_quantized_pct(rolling_taxable, REGISTRATION_THRESHOLD)),
        "prospective_annualized": str(
            prospective_annualized.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        ),
        "prospective_basis": (
            f"trailing {PROSPECTIVE_WINDOW_DAYS}-day taxable turnover "
            f"annualised × {PROSPECTIVE_ANNUALISATION} — the disclosed "
            "run-rate, INFORMATIONAL ONLY since P182 (never a statutory "
            "basis; the prospective test is the operator's own declared "
            "evidenced forecast)"
        ),
        "threshold": str(REGISTRATION_THRESHOLD),
        "retrospective_pct": str(
            _quantized_pct(statutory_cy_taxable, REGISTRATION_THRESHOLD)
        ),
        "prospective_pct": str(
            _quantized_pct(forecast_amount or Decimal("0"), REGISTRATION_THRESHOLD)
        ),
        "forecast": forecast,
        "alert_level": alert_level,
        "application_deadline": (
            application_deadline.isoformat()
            if application_deadline is not None
            else None
        ),
        "overdue": overdue,
        "monitored": not org.gst_registered,
    }


def record_snapshot(
    org_id: UUID, as_of: date | None = None
) -> ThresholdSnapshot:
    """Record the day's snapshot — the upsert on UNIQUE(org_id,
    snapshot_date). The DB audit trigger lands the audit row.

    The v1.2.51 columns land the statutory evidence: the completed-CY
    basis amount + the declared forecast that drove the level (NULL
    when none), alongside the informational run-rate. The
    ``threshold_pct`` column carries the STATUTORY pct (its own
    "the retrospective basis" comment — the calendar year IS the
    retrospective basis now).

    The P204 regime evidence (v1.2.61): the row also records the
    org's regime class and the class monitors' figures — the RC
    completed-CY imported read, the OVR trailing-12-month B2C slice
    + the declared global figure — while the DOMESTIC columns keep
    their own reads for EVERY org (the domestic registration
    question stays live for RC/OVR orgs too — zero drift for every
    existing reader; ``alert_level`` keeps the domestic word).

    Returns the persisted ThresholdSnapshot row.
    """
    if as_of is None:
        from django.utils import timezone

        as_of = timezone.localdate()

    status = compute_turnover(org_id, as_of=as_of)

    # P204: the class evidence rides the org's own regime word (the
    # P203 dispatch's class bodies — lazy imports: the regime service
    # imports THIS module, never the reverse at module load).
    from apps.core.models import Organisation

    regime = Organisation.objects.get(id=org_id).gst_registration_regime
    rc_value = Decimal("0")
    ovr_value = Decimal("0")
    declared_global: Decimal | None = None
    regime_alert = "NONE"
    if regime == "RC":
        from apps.gst.services.regime_monitor_service import compute_rc_liability

        class_body = compute_rc_liability(org_id, as_of)
        rc_value = Decimal(str(class_body["imported_services_cy"]))
        regime_alert = str(class_body["alert_level"])
    elif regime == "OVR":
        from apps.gst.services.regime_monitor_service import compute_ovr_liability

        class_body = compute_ovr_liability(org_id, as_of)
        ovr_value = Decimal(str(class_body["b2c_remote_lvg_12m"]))
        declared = class_body["declared_global_turnover"]
        declared_global = (
            Decimal(str(declared)) if declared is not None else None
        )
        regime_alert = str(class_body["alert_level"])

    forecast_amount: Decimal | None = None
    if status["forecast"] is not None:
        # the status payload's own typed contract: a non-null forecast
        # is the dict the _effective_forecast seam built
        forecast_body = cast("dict[str, object]", status["forecast"])
        forecast_amount = Decimal(str(forecast_body["amount"]))

    snapshot, _created = ThresholdSnapshot.objects.update_or_create(
        org_id=org_id,
        snapshot_date=as_of,
        defaults={
            "rolling_12m_revenue": Decimal(str(status["rolling_12m_taxable"])),
            "statutory_cy_revenue": Decimal(str(status["statutory_cy_taxable"])),
            "forecast_amount": forecast_amount,
            "threshold_amount": Decimal(str(status["threshold"])),
            "threshold_pct": Decimal(str(status["retrospective_pct"])),
            # P265 (django-stubs 6.0.9 alignment): the status payload is
            # dict[str, object] — the alert is the str class_body built
            # (the same str() the regime arms above already apply)
            "alert_level": str(status["alert_level"]),
            # P204 (v1.2.61): the class evidence columns
            "registration_regime": regime,
            "rc_imported_services_value": rc_value,
            "ovr_b2c_remote_value": ovr_value,
            "ovr_global_turnover_declared": declared_global,
            "regime_alert_level": regime_alert,
        },
    )
    logger.info(
        "turnover_snapshot: org=%s date=%s level=%s statutory=%s pct=%s "
        "regime=%s regime_level=%s",
        org_id,
        as_of.isoformat(),
        status["alert_level"],
        status["statutory_cy_taxable"],
        status["retrospective_pct"],
        regime,
        regime_alert,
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
