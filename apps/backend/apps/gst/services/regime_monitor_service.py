"""P203 / the ADR-P202 execution contract — the RC and OVR assessors
and the regime-aware registration-liability dispatch.

The ADR (``docs/ADR-P202-RC-OVR-regime.md`` §2): the two regimes are
separate registration classes on the organisation, NEVER flavours of
the domestic S$1M registration the P182 monitor assesses — different
thresholds, different assessable bases, different return treatments.
The F5/F8 box arithmetic is UNTOUCHED (the regime only changes WHAT
feeds the boxes): the F5 compute already renders ``is_reverse_charge``
rows in the verified boxes (P95/A02 — the value in Box 1 + Box 14, the
self-accounted output tax in Box 6, the claimable input in Box 7; the
IRAS e-Tax Guide *GST: Reverse Charge* 10th ed. §11.1.1 mapping,
re-verified at the P203 gate: value → Box 1/Box 5/Box 14, output tax →
Box 6, input claim → Box 7, the unpaid-invoice recovery → Box 7 +
Box 11 §11.2).

The statutory basis (cited-then-coded, NEVER invented):

- **RC** — IRAS e-Tax Guide *GST: Reverse Charge* (10th ed.) §10.1.1:
  the imported services and LVG within the scope of reverse charge
  exceed **S$1M in a 12-month period**. The retrospective basis sums
  the calendar year (1 Jan - 31 Dec, §10.1.1(a) — the P182 completed-CY
  doctrine on a different basis read); the prospective basis is the
  operator's own evidenced expectation (§10.1.1(b) — the
  ``rc_imported_services_forecast`` key, the FORECAST_KEY shape).
  The assessable: the purchase-typed documents flagged
  ``IMPORTED_SERVICE``/``IMPORTED_LVG`` whose counterparty carries NO
  SG GST registration (the ADR §2's own counterparty test — a
  GST-registered supplier's sale is a local purchase, not an imported
  service).
- **OVR** — the OVR remote-services guide §2.1: the supplier belonging
  outside Singapore registers when its **global turnover exceeds
  S$1M** AND its **B2C supplies of remote services/LVG to customers
  belonging in Singapore exceed S$100K**. B2C is §3.2 verbatim ("a
  non-GST registered customer, which includes non-GST registered
  individuals and businesses") — the slice read tests the contact's
  own columns (``country='SG'`` + ``is_gst_registered=False``). The
  global figure is operator-DECLARED (the P182 refusal-to-invent
  doctrine — the platform never computes the number it cannot see);
  the declaration rides the ``ovr_global_turnover_declared`` key.

The windows mirror the P182 pair verbatim (the CY statutory read + the
rolling-12m disclosure + the operator-declared prospective), and the
alert mapping rides the DDL's own four-level vocabulary. The monitors
are READS (the P144 doctrine) — the snapshot rows stay the domestic
monitor's evidence store in this first cut (registered forward).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from apps.core.models import Organisation

if TYPE_CHECKING:
    import uuid

# ── the statutory constants (cited, never invented) ──────────────────────────

# IRAS e-Tax Guide *GST: Reverse Charge* (10th ed.) §10.1.1 — the
# imported services + LVG within the RC scope "exceed S$1 million in a
# 12-month period"
RC_THRESHOLD = Decimal("1000000")
# The OVR remote-services guide §2.1 — the B2C remote services/LVG to
# SG-belonging customers "exceed S$100,000" (with the global turnover
# exceeding S$1M)
OVR_B2C_THRESHOLD = Decimal("100000")
OVR_GLOBAL_THRESHOLD = Decimal("1000000")

# The assessable vocabularies (the v1.2.60 supply-class column's own
# words, split by side — the ADR §2's two flags)
RC_IMPORT_CLASSES = ("IMPORTED_SERVICE", "IMPORTED_LVG")
OVR_B2C_CLASSES = ("REMOTE_SERVICE", "LVG")

# The window mechanics (the P182 service's own pair)
ROLLING_WINDOW_DAYS = 365
WATCH_PCT = Decimal("80")

# The org policy keys (the FORECAST_KEY pattern — the operator's own
# declaration; validated through the registry)
RC_FORECAST_KEY = "rc_imported_services_forecast"
OVR_GLOBAL_KEY = "ovr_global_turnover_declared"

# The read's status guard (the F5 compute's own five-live-status
# posture — DRAFT rows never feed a statutory read)
_LIVE_STATUSES = ("APPROVED", "SENT", "PARTIALLY_PAID", "PAID", "OVERDUE")


def _quantized_pct(amount: Decimal, threshold: Decimal) -> Decimal:
    """amount/threshold × 100 at 2dp HALF_UP (the P182 discipline —
    DISPLAY ONLY; the level decisions compare the amounts so the
    one-cent crossing never hides)."""
    if threshold <= 0:  # pragma: no cover — the constants are positive
        return Decimal("0.00")
    return ((amount / threshold) * Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


def _money(value: Decimal) -> str:
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _imported_services_value(
    org_id: uuid.UUID, start: date, end: date
) -> Decimal:
    """The RC assessable over [start, end]: the purchase-typed
    documents carrying the imported classes, the counterparty NOT
    SG-GST-registered (the ADR §2's own test), summed on the line
    basis at the tax point (the P108 COALESCE the p182 read rides),
    the CREDIT_NOTE sign netting corrections down.

    PURCHASE_ORDER never counts (an order is not a supply); the
    five-live-status guard is the F5 compute's own posture.
    """
    from django.db import connection

    classes = ", ".join(f"'{c}'" for c in RC_IMPORT_CLASSES)
    statuses = ", ".join(f"'{s}'" for s in _LIVE_STATUSES)
    # S608-class documented false positive (the p182 read's own
    # precedent): the f-string interpolates ONLY the inlined constant
    # vocabularies (never a caller value); the org/window values flow
    # through the params list.
    query = f"""
        SELECT
            CASE WHEN d.document_type::text LIKE '%%CREDIT_NOTE'
                 THEN -1 ELSE 1 END AS sign,
            SUM(COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount))
                AS total_amount
        FROM invoicing.document_line dl
        JOIN invoicing.document d ON d.id = dl.document_id
        JOIN invoicing.contact c ON c.id = d.contact_id
        WHERE d.org_id = %s
            AND COALESCE(d.tax_point_date, d.document_date) BETWEEN %s AND %s
            AND d.status IN ({statuses})
            AND d.document_type IN
                ('PURCHASE_INVOICE', 'PURCHASE_CREDIT_NOTE',
                 'PURCHASE_DEBIT_NOTE')
            AND d.supply_class IN ({classes})
            AND c.is_gst_registered = FALSE
        GROUP BY 1
    """
    with connection.cursor() as cursor:
        cursor.execute(query, [str(org_id), start.isoformat(), end.isoformat()])
        rows = cursor.fetchall()
    return sum(
        ((total or Decimal("0")) * sign for sign, total in rows),
        Decimal("0"),
    )


def _b2c_remote_lvg_value(
    org_id: uuid.UUID, start: date, end: date
) -> Decimal:
    """The OVR B2C slice over [start, end]: the SALES-typed documents
    carrying the remote/LVG classes to SG-belonging NON-GST-registered
    contacts (the guide §3.2's own B2C test — "a non-GST registered
    customer, which includes non-GST registered individuals and
    businesses").

    SALES_QUOTE never counts; an SG-registered customer is B2B (the
    excluded arm); a non-SG contact does not belong in Singapore.
    """
    from django.db import connection

    classes = ", ".join(f"'{c}'" for c in OVR_B2C_CLASSES)
    statuses = ", ".join(f"'{s}'" for s in _LIVE_STATUSES)
    query = f"""
        SELECT
            CASE WHEN d.document_type::text LIKE '%%CREDIT_NOTE'
                 THEN -1 ELSE 1 END AS sign,
            SUM(COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount))
                AS total_amount
        FROM invoicing.document_line dl
        JOIN invoicing.document d ON d.id = dl.document_id
        JOIN invoicing.contact c ON c.id = d.contact_id
        WHERE d.org_id = %s
            AND COALESCE(d.tax_point_date, d.document_date) BETWEEN %s AND %s
            AND d.status IN ({statuses})
            AND d.document_type IN
                ('SALES_INVOICE', 'SALES_CREDIT_NOTE', 'SALES_DEBIT_NOTE')
            AND d.supply_class IN ({classes})
            AND c.country = 'SG'
            AND c.is_gst_registered = FALSE
        GROUP BY 1
    """
    with connection.cursor() as cursor:
        cursor.execute(query, [str(org_id), start.isoformat(), end.isoformat()])
        rows = cursor.fetchall()
    return sum(
        ((total or Decimal("0")) * sign for sign, total in rows),
        Decimal("0"),
    )


def _effective_declaration(
    org: Organisation, key: str, amount_field: str, as_of: date
) -> Decimal | None:
    """The operator's declared figure at ``as_of`` — the P182
    ``_effective_forecast`` doctrine: the declaration participates only
    while its effective window covers ``as_of``; the amount is the
    operator's own evidenced statement (never a platform
    extrapolation)."""
    from apps.core.services.org_policy_service import get_policy

    declared = get_policy(org, key)
    if declared is None:
        return None
    raw = declared.get(amount_field)
    if raw is None:
        return None
    # the narrow parse-catch set (the P182 forecast validator's own
    # exception trio — never a broad except: the p112 freeze holds)
    from decimal import InvalidOperation

    try:
        amount = Decimal(str(raw))
    except (InvalidOperation, TypeError, ValueError):
        return None
    try:
        eff_from = date.fromisoformat(str(declared.get("effective_from")))
        eff_to = date.fromisoformat(str(declared.get("effective_to")))
    except (TypeError, ValueError):
        return None
    if not (eff_from <= as_of <= eff_to):
        return None
    return amount


def compute_rc_liability(
    org_id: uuid.UUID, as_of: date | None = None
) -> dict[str, object]:
    """The RC class body: the §10.1.1 imported-services basis against
    the S$1M 12-month threshold — the completed-CY statutory read (the
    retrospective basis), the rolling-12m disclosure, and the
    operator-declared prospective (the WARNING driver)."""
    from django.utils import timezone

    if as_of is None:
        as_of = timezone.localdate()  # the P109 SGT-aligned clock
    org = Organisation.objects.get(id=org_id)

    basis_year = as_of.year - 1  # the completed calendar year
    cy_value = _imported_services_value(
        org_id, date(basis_year, 1, 1), date(basis_year, 12, 31)
    )
    rolling_value = _imported_services_value(
        org_id, as_of - timedelta(days=ROLLING_WINDOW_DAYS), as_of
    )
    declared = _effective_declaration(
        org, RC_FORECAST_KEY, "forecast_12m_amount", as_of
    )

    # the ladder (the P182 evaluate_alert_level's own arithmetic):
    # the amounts compare strictly — "exceed S$1 million" is the
    # guide's own word; the 80% band is the courtesy notification
    if cy_value > RC_THRESHOLD:
        alert_level = "CRITICAL"
    elif declared is not None and declared > RC_THRESHOLD:
        alert_level = "WARNING"
    else:
        watch_line = (WATCH_PCT / Decimal("100")) * RC_THRESHOLD
        if rolling_value >= watch_line or (
            declared is not None and declared >= watch_line
        ):
            alert_level = "WATCH"
        else:
            alert_level = "NONE"

    return {
        "registration_regime": "RC",
        "as_of": as_of.isoformat(),
        "statutory_basis": (
            f"the imported services and LVG within the reverse-charge "
            f"scope for the calendar year {basis_year} (1 Jan - 31 Dec), "
            "the strict > S$1M IRAS retrospective basis (the e-Tax Guide "
            "*GST: Reverse Charge* 10th ed. §10.1.1(a)); the prospective "
            "basis is the operator's own declared expectation (§10.1.1(b))"
        ),
        "basis_year": basis_year,
        "imported_services_cy": _money(cy_value),
        "imported_services_rolling_12m": _money(rolling_value),
        "threshold": str(RC_THRESHOLD),
        "retrospective_pct": str(_quantized_pct(cy_value, RC_THRESHOLD)),
        "rolling_pct": str(_quantized_pct(rolling_value, RC_THRESHOLD)),
        "prospective_pct": str(
            _quantized_pct(declared or Decimal("0"), RC_THRESHOLD)
        ),
        "declared_forecast": _declared_body(org, RC_FORECAST_KEY),
        "alert_level": alert_level,
        "monitored": not org.gst_registered,
    }


def _declared_body(org: Organisation, key: str) -> dict[str, object] | None:
    """The raw declaration dict for the response (the P182 body's own
    ``forecast`` shape — the operator's statement, disclosed
    verbatim)."""
    from apps.core.services.org_policy_service import get_policy

    declared = get_policy(org, key)
    if declared is None:
        return None
    return {
        "amount": str(declared.get(
            "forecast_12m_amount"
            if key == RC_FORECAST_KEY else "global_turnover_12m"
        )),
        "basis": declared.get("basis"),
        "effective_from": declared.get("effective_from"),
        "effective_to": declared.get("effective_to"),
    }


def compute_ovr_liability(
    org_id: uuid.UUID, as_of: date | None = None
) -> dict[str, object]:
    """The OVR class body: the §2.1 conjunctive test — the trailing
    B2C slice against S$100K (computed) AND the declared global
    turnover against S$1M (the operator's own declaration — the
    platform never invents the number it cannot see)."""
    from django.utils import timezone

    if as_of is None:
        as_of = timezone.localdate()  # the P109 SGT-aligned clock
    org = Organisation.objects.get(id=org_id)

    slice_12m = _b2c_remote_lvg_value(
        org_id, as_of - timedelta(days=ROLLING_WINDOW_DAYS), as_of
    )
    declared_global = _effective_declaration(
        org, OVR_GLOBAL_KEY, "global_turnover_12m", as_of
    )

    # the conjunctive ladder: BOTH §2.1 conditions must live for the
    # CRITICAL crossing — the global condition only ever via the
    # operator's declaration (the refusal-to-invent doctrine)
    if (
        slice_12m > OVR_B2C_THRESHOLD
        and declared_global is not None
        and declared_global > OVR_GLOBAL_THRESHOLD
    ):
        alert_level = "CRITICAL"
    else:
        slice_watch = (WATCH_PCT / Decimal("100")) * OVR_B2C_THRESHOLD
        global_watch = (WATCH_PCT / Decimal("100")) * OVR_GLOBAL_THRESHOLD
        if slice_12m >= slice_watch or (
            declared_global is not None and declared_global >= global_watch
        ):
            alert_level = "WATCH"
        else:
            alert_level = "NONE"

    return {
        "registration_regime": "OVR",
        "as_of": as_of.isoformat(),
        "statutory_basis": (
            "the overseas vendor registration test — the annual global "
            "turnover exceeding S$1M AND the B2C supplies of remote "
            "services and low-value goods to customers belonging in "
            "Singapore exceeding S$100K (the OVR remote-services guide "
            "§2.1); the B2C test is the §3.2 non-GST-registered SG "
            "customer; the global figure is the operator's declaration"
        ),
        "b2c_remote_lvg_12m": _money(slice_12m),
        "declared_global_turnover": (
            str(declared_global) if declared_global is not None else None
        ),
        "threshold": str(OVR_B2C_THRESHOLD),
        "global_threshold": str(OVR_GLOBAL_THRESHOLD),
        "b2c_pct": str(_quantized_pct(slice_12m, OVR_B2C_THRESHOLD)),
        "global_pct": str(
            _quantized_pct(
                declared_global or Decimal("0"), OVR_GLOBAL_THRESHOLD
            )
        ),
        "alert_level": alert_level,
        "monitored": not org.gst_registered,
    }


def compute_registration_liability(
    org_id: uuid.UUID, as_of: date | None = None
) -> dict[str, object]:
    """The regime-aware dispatch (the 3.99.10 additive contract).

    ``NONE``/``DOMESTIC`` answer today's ``compute_turnover`` body
    byte-identical PLUS the one new ``registration_regime`` key (the
    additive-first doctrine — an unregistered default org keeps the
    domestic monitor); ``RC``/``OVR`` answer their own class bodies —
    the banner renders the monitor for THE org's own class (the
    ADR §2: "the honest boundary collapses into a real surface").
    """
    from apps.gst.services.turnover_monitor_service import compute_turnover

    org = Organisation.objects.get(id=org_id)
    regime = org.gst_registration_regime
    if regime == "RC":
        return compute_rc_liability(org_id, as_of)
    if regime == "OVR":
        return compute_ovr_liability(org_id, as_of)
    # NONE / DOMESTIC — the domestic question (today's body + the key)
    return {**compute_turnover(org_id, as_of), "registration_regime": regime}
