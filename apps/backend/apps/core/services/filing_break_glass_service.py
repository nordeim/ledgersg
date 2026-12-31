"""P241 — the sole-filer break-glass record service (the plan:
``docs/REMEDIATION_PLAN_2026-12-17_P241.md``, ADR-P241).

The four independent audit reports' finding (LSG11-M05 / LSG13-M05 /
LSG14-M02 / LSG15-M09): when strict four-eyes (the P208
``require_four_eyes_filing`` knob) is on and the org has only ONE
filing-capable member, today's only escape is the standing org-level
downgrade ("the org manager turns the policy off") — unaudited,
unexpiring, unreviewed. The recommended fix: "require an explicit
time-limited sole-filer break-glass record with expiry and
independent review."

The design's load-bearing decisions (ADR-P241):

- **the record is the per-incident evidence** — SEPARATE from the org
  policy row (the knob is the standing posture); ACTIVE is the
  TIME-LIMITED grant (``expires_at`` = now + the window), EXPIRED the
  lazy org-scoped sweep, REVOKED the operator's terminal cancellation;
- **the independent review is metadata, never a status** — the
  operator shell stamps ``reviewed_by``/``reviewed_at``/``review_note``
  (use-first-review-after: an ACTIVE record stays usable within its
  window; the org has no second reviewer BY CONSTRUCTION);
- **the lazy expiry rides the org-scoped SECURITY DEFINER sweeper**
  (``core.expire_stale_filing_break_glass`` — the P144 read-only
  doctrine: the GET position read cannot carry a direct UPDATE, while
  the SELECT-of-function form passes; org-parameterized, narrower
  than the P240 global sweep);
- **every committed action emits its critical ``AuditEventLog`` row**
  (the P126 doctrine): FILING_BREAK_GLASS_CREATED /
  FILING_BREAK_GLASS_USED / FILING_BREAK_GLASS_REVIEWED /
  FILING_BREAK_GLASS_REVOKED.

The functions:

- ``create_break_glass`` — the EXPLICIT act with the honesty gates
  (the knob must be ON, the org census must be the sole-filer shape,
  one live record per org, the reason required);
- ``get_break_glass_position`` — the honest state read (the lazy
  expiry materialises first);
- ``active_break_glass`` — the filing gate's grant read (the lazy
  expiry materialises first);
- ``emit_break_glass_used`` — the filing seam's accountability row
  (the statutory record names its break-glass evidence);
- ``review_break_glass`` / ``revoke_break_glass`` — the operator path
  (the mfa_unlock_totp_device / uen_claim_admin convention: the
  operator shell IS the independent-review channel; NO HTTP surface
  for the privileged actions).
"""

from __future__ import annotations

import uuid
from datetime import timedelta
from typing import TYPE_CHECKING, Any

from django.conf import settings
from django.db import IntegrityError, connection, transaction
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, AuditEventLog, FilingBreakGlass
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import GSTReturn, Organisation

# shorter than every 14-day grace in the repo: an emergency grant,
# never a standing policy
DEFAULT_WINDOW_DAYS = 7


def _window_days() -> int:
    """The configured emergency window (default 7 days — deliberately
    shorter than every 14-day grace in the repo)."""
    raw = getattr(
        settings, "FILING_BREAK_GLASS_WINDOW_DAYS", DEFAULT_WINDOW_DAYS
    )
    try:
        return int(raw)
    except (TypeError, ValueError):
        return DEFAULT_WINDOW_DAYS


def _expire_stale(org_id: uuid.UUID) -> int:
    """The lazy org-scoped sweep (the sweeper wrapper — the P144
    read-only doctrine's own demand: the GET position read cannot
    carry a direct UPDATE, while the SELECT-of-SECURITY-DEFINER form
    passes — the live-probe shape, the P240 sweeper precedent): every
    ACTIVE record of THIS org past its window flips to EXPIRED inside
    the SECURITY DEFINER ``core.expire_stale_filing_break_glass``
    (org-parameterized — narrower than the P240 global sweep;
    idempotent: a swept record never re-matches; the generic UPDATE
    rows land through the P133 audit trigger)."""
    with connection.cursor() as cur:
        # P253 (reports 3 L02 + 5 LSG18-L02's own named remedy): the
        # runtime UUID guard — the P240 typed signature is the
        # compile-time boundary; this assert is the runtime one at the
        # f-string SQL's interpolation point (defense-in-depth: a
        # future caller that builds the org_id from text cannot reach
        # the SQL literal).
        # P336/A8: a bare ``assert`` is stripped under ``python -O`` — the
        # runtime guard is an explicit raise (the typed boundary holds
        # on every interpreter flag).
        if not isinstance(org_id, uuid.UUID):
            raise TypeError(
                "the sweeper's org_id must be a server-side UUID object "
                "(the f-string SQL literal carries no caller text)"
            )
        # the P240 zero-params invocation shape (the simple-protocol
        # SELECT): the org_id is a server-side UUID object string —
        # never caller text — so the literal carries no injection
        # surface; the parameterised form rides the extended protocol
        # whose prepared-statement path the read-only savepoint
        # refuses (the live-probe difference: bare SELECT passes,
        # parameterised SELECT-of-UPDATE refuses under P144).
        cur.execute(
            f"SELECT core.expire_stale_filing_break_glass('{org_id!s}')"
        )
        row = cur.fetchone()
    return int(row[0]) if row else 0


def _latest_record(org: Organisation) -> FilingBreakGlass | None:
    return (
        FilingBreakGlass.objects.filter(org=org)
        .order_by("-created_at", "-id")
        .first()
    )


def _filing_capable_count(org_id: uuid.UUID) -> int:
    """The sole-filer census (the P154 ``_org_can_file_count`` query
    shape, org-scoped, kept local — the core service never reaches
    into the gst app)."""
    from apps.core.models import Role, UserOrganisation

    return UserOrganisation.objects.filter(
        org_id=org_id,
        accepted_at__isnull=False,
        role__in=Role.objects.filter(can_file_gst=True),
    ).count()


@transaction.atomic
def create_break_glass(
    org: Organisation, user: AppUser | None, reason: str
) -> FilingBreakGlass:
    """The EXPLICIT act, with the honesty gates:

    - the strict four-eyes knob must be ON (typed
      ``break_glass_not_required`` — with the knob off there is no
      gate to break; the P154 count doctrine governs alone);
    - the org census must be the sole-filer shape (typed
      ``break_glass_second_filer_available`` — the second member IS
      the remedy; a break-glass can never defeat the count gate);
    - one live record per org (typed ``break_glass_already_active`` —
      a fresh emergency needs the old record expired or revoked);
    - the reason is required (typed ``break_glass_reason_required`` —
      the record is never a silent default).

    Lands ACTIVE with ``expires_at`` = now + the window and emits the
    critical FILING_BREAK_GLASS_CREATED row carrying the reason.
    """
    from apps.core.services.org_policy_service import four_eyes_filing_enabled

    if not four_eyes_filing_enabled(org.id):
        raise ValidationError(
            "No break-glass record is required — the "
            "require_four_eyes_filing policy is off for this "
            "organisation, and the count-based segregation gate alone "
            "governs. The record exists for the sole-filer "
            "strict-four-eyes shape only.",
            code="break_glass_not_required",
        )
    if _filing_capable_count(org.id) >= 2:
        raise ValidationError(
            "No break-glass record is available — the organisation "
            "has a second filing-capable member, and the honest "
            "remedy is a different person reviewing or filing. The "
            "break-glass record can never defeat the segregation "
            "gate where a second filer exists.",
            code="break_glass_second_filer_available",
        )
    cleaned = (reason or "").strip()
    if not cleaned:
        raise ValidationError(
            "The break-glass record requires a reason — the explicit "
            "act's own words (what the emergency is, why the sole "
            "filer must file now). A record without a justification "
            "is never a deliberate act.",
            code="break_glass_reason_required",
        )
    _expire_stale(org.id)  # a stale ACTIVE row never blocks a fresh emergency
    if (
        FilingBreakGlass.objects.filter(
            org=org, status="ACTIVE"
        ).exists()
    ):
        raise ValidationError(
            "A live break-glass record already stands for this "
            "organisation — one emergency grant at a time. Let it "
            "expire (its window ends on its own), or have the "
            "operator revoke it before recording a fresh emergency.",
            code="break_glass_already_active",
        )
    try:
        record = FilingBreakGlass.objects.create(
            org=org,
            reason=cleaned[:500],
            status="ACTIVE",
            created_by=user,
            expires_at=dj_tz.now() + timedelta(days=_window_days()),
        )
    except IntegrityError as exc:
        # P242/RB1: the v1.2.81 partial unique index
        # (uq_filing_break_glass_one_active) is the one-live-record
        # invariant's own DB backstop — the genuine race (two
        # transactions past the exists() gate, the second INSERT
        # blocked on the first's uncommitted entry until it commits)
        # surfaces HERE, and the typed-refusal doctrine converts it:
        # the race answers the SAME break_glass_already_active refusal
        # the gate answers, never a raw IntegrityError 500.
        # P243 (ADR-3): the catch is NARROWED to the one-active index's
        # own violation (the constraint's name — the P234 SQLSTATE
        # doctrine; any OTHER integrity error propagates honestly,
        # never the false break_glass_already_active translation the
        # 2026-12-18 audits' M03/M06 rows named).
        message = " ".join(
            str(part) for part in
            (getattr(exc, "pgerror", None), exc) if part
        )
        if "uq_filing_break_glass_one_active" not in message:
            raise
        raise ValidationError(
            "A live break-glass record already stands for this "
            "organisation — one emergency grant at a time. Let it "
            "expire (its window ends on its own), or have the "
            "operator revoke it before recording a fresh emergency.",
            code="break_glass_already_active",
        ) from exc
    _emit(
        record,
        "FILING_BREAK_GLASS_CREATED",
        user,
        {
            "reason": record.reason,
            "expires_at": (
                record.expires_at.isoformat()
                if record.expires_at
                else None
            ),
        },
    )
    return record


def active_break_glass(org_id: uuid.UUID) -> FilingBreakGlass | None:
    """The filing gate's grant read: the org's live ACTIVE record, the
    lazy expiry materialising FIRST (an expired grant never opens the
    gate)."""
    _expire_stale(org_id)
    return (
        FilingBreakGlass.objects.filter(org_id=org_id, status="ACTIVE")
        .order_by("-created_at", "-id")
        .first()
    )


def get_break_glass_position(org: Organisation) -> dict[str, Any]:
    """The honest state read — the lifecycle's own single source for
    the API pair.

    THE P144 READ-ONLY DOCTRINE (the live-probe lesson): this read
    runs inside GETs, and a GET's request-spanning transaction is
    SET TRANSACTION READ ONLY — a direct UPDATE (or a sweeper whose
    UPDATE statement actually executes — the P240 latent 500
    class, caught live by this wave's probe) refuses. The read
    therefore WRITES NOTHING and COMPUTES the effective state: an
    ACTIVE record past its window reads EXPIRED (days_remaining 0)
    with the row untouched — the materialising flip runs at the
    WRITE seams (the create, the filing gate, the operator shell),
    where the transaction is read-write and the SECURITY DEFINER
    sweeper passes. The displayed state is always the honest one;
    the row is an implementation detail."""
    record = _latest_record(org)
    if record is None:
        return {
            "record_id": None,
            "record_status": "NONE",
            "reason": None,
            "created_by": None,
            "expires_at": None,
            "days_remaining": None,
            "reviewed_by": None,
            "reviewed_at": None,
            "review_note": None,
            "revoked_at": None,
            "window_days": _window_days(),
        }
    effective_status = record.status
    days_remaining: int | None = None
    if record.status == "ACTIVE" and record.expires_at is not None:
        delta = record.expires_at - dj_tz.now()
        if delta <= timedelta(0):
            # the effective expiry, COMPUTED — the read writes nothing
            # (the P144 doctrine); the materialising flip runs at the
            # write seams.
            effective_status = "EXPIRED"
        else:
            days_remaining = max(delta.days, 0)
    return {
        "record_id": record.id,
        "record_status": effective_status,
        "reason": record.reason,
        "created_by": record.created_by_id,
        "expires_at": record.expires_at,
        "days_remaining": days_remaining,
        "reviewed_by": record.reviewed_by_id,
        "reviewed_at": record.reviewed_at,
        "review_note": record.review_note,
        "revoked_at": record.revoked_at,
        "window_days": _window_days(),
    }


def emit_break_glass_used(
    record: FilingBreakGlass,
    filer_id: uuid.UUID | None,
    gst_return: GSTReturn,
) -> None:
    """The filing seam's accountability row: the statutory record
    NAMES its break-glass evidence (critical — the reports' own
    "audited" demand; the USED row lands in the filing's own
    transaction)."""
    AuditEventLog.emit(
        user_id=filer_id,
        action="FILING_BREAK_GLASS_USED",
        entity_schema="core",
        entity_table="filing_break_glass",
        entity_id=record.id,
        new_data={
            "record_id": str(record.id),
            "return_id": str(gst_return.id),
            "period_start": str(gst_return.period_start),
            "period_end": str(gst_return.period_end),
            "status": record.status,
        },
        critical=True,
    )


@transaction.atomic
def review_break_glass(
    record_id: uuid.UUID, operator: AppUser, note: str
) -> FilingBreakGlass:
    """The independent review: the operator stamps
    reviewed_by/reviewed_at/review_note — METADATA on the record,
    never a status (the review never mutates the grant; an ACTIVE
    record stays usable within its window — the use-first-review-after
    doctrine). A REVOKED record is terminal for review (the
    revocation itself is the review outcome — the revoking operator's
    identity rides the REVOKED audit row). The operator shell is a
    WRITE context — the materialising sweep runs here (the P144
    doctrine keeps it off the GET path)."""
    try:
        record = FilingBreakGlass.objects.select_for_update().get(
            pk=record_id
        )
    except FilingBreakGlass.DoesNotExist as exc:
        raise ValidationError(
            "No filing break-glass record exists with that identifier.",
            code="record_not_found",
        ) from exc
    _expire_stale(record.org_id)  # the write-context materialisation
    record.refresh_from_db()
    if record.status == "REVOKED":
        raise ValidationError(
            "Only an ACTIVE or EXPIRED record can be reviewed — this "
            "record is REVOKED (the revocation itself is the review "
            "outcome; terminal states never move).",
            code="break_glass_not_reviewable",
        )
    # P243 (ADR-3): the re-review immutability — the review evidence
    # never rewrites (the append-only doctrine the record itself
    # carries; the operator shell's repeated --review must not
    # silently overwrite the first reviewer's stamps).
    if record.reviewed_by_id is not None:
        raise ValidationError(
            "This break-glass record has already been reviewed — the "
            "review evidence is immutable (recorded by "
            f"{record.reviewed_by_id}); a re-review never rewrites it.",
            code="break_glass_already_reviewed",
        )
    # P243 (ADR-3): the self-review refusal — the emergency's own
    # creator never stamps the "independent" review (the five
    # 2026-12-18 audit reports' M05/M06 rows; the honest label is
    # "operator attestation", and an attestation by the creator is
    # not even that).
    if operator.id == record.created_by_id:
        raise ValidationError(
            "The break-glass creator cannot be its independent reviewer "
            "— the review requires a different person than the "
            "emergency's creator (select another operator with "
            "--as-user).",
            code="reviewer_same_as_creator",
        )
    record.reviewed_by = operator
    record.reviewed_at = dj_tz.now()
    record.review_note = (note or "").strip()[:500] or None
    record.save(update_fields=[
        "reviewed_by", "reviewed_at", "review_note", "updated_at",
    ])
    _emit(
        record,
        "FILING_BREAK_GLASS_REVIEWED",
        operator,
        {
            "reviewed_by": str(operator.id),
            "review_note": record.review_note,
            "status": record.status,
        },
    )
    return record


@transaction.atomic
def revoke_break_glass(
    record_id: uuid.UUID, operator: AppUser, reason: str
) -> FilingBreakGlass:
    """The accountability channel: ACTIVE → REVOKED (the grant dies
    going forward — a cancelled grant never re-opens). Terminal states
    never move; a stale ACTIVE record materialises its EXPIRED flip
    here first (the write-context sweep) and then refuses honestly —
    an expired grant needs no revocation."""
    try:
        record = FilingBreakGlass.objects.select_for_update().get(
            pk=record_id
        )
    except FilingBreakGlass.DoesNotExist as exc:
        raise ValidationError(
            "No filing break-glass record exists with that identifier.",
            code="record_not_found",
        ) from exc
    _expire_stale(record.org_id)  # the write-context materialisation
    record.refresh_from_db()
    if record.status != "ACTIVE":
        raise ValidationError(
            f"Only an ACTIVE record can be revoked — this record is "
            f"{record.status} (terminal states never move; an expired "
            f"grant is already dead, a revoked one already cancelled).",
            code="break_glass_not_revocable",
        )
    record.status = "REVOKED"
    record.revoked_at = dj_tz.now()
    record.save(update_fields=["status", "revoked_at", "updated_at"])
    _emit(
        record,
        "FILING_BREAK_GLASS_REVOKED",
        operator,
        {
            "revoked_by": str(operator.id),
            "reason": (reason or "").strip()[:200],
            "status": record.status,
        },
    )
    return record


def _emit(
    record: FilingBreakGlass,
    action: str,
    actor: AppUser | None,
    extra: dict[str, Any] | None = None,
) -> None:
    """The dedicated lifecycle audit row (critical — the P126
    doctrine: a privileged mutation that cannot be audited does not
    happen)."""
    new_data: dict[str, Any] = {
        "org_id": str(record.org_id),
        "status": record.status,
    }
    if extra:
        new_data.update(extra)
    AuditEventLog.emit(
        user_id=actor.id if actor is not None else None,
        action=action,
        entity_schema="core",
        entity_table="filing_break_glass",
        entity_id=record.id,
        new_data=new_data,
        critical=True,
    )
