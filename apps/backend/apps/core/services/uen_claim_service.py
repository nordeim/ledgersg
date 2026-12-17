"""P240 — the claim-then-verify UEN lifecycle service (the plan:
``docs/REMEDIATION_PLAN_2026-12-17_P240.md``, ADR-P240).

The four independent audit reports' finding (LSG11-M04 / LSG13-M04 /
LSG14-M04 / LSG15-M08): the UEN is globally unique before any
entity-ownership verification — a first registrant can squat a
legitimate entity's UEN forever, and "recovery requires operator
intervention with no auditable product path". The recommended fix:
"Introduce claim-then-verify ownership, neutral unauthenticated
errors, time-limited reservations, and audited dispute/transfer
handling. Preserve duplicate protection without making it an
existence oracle."

The design's load-bearing decision (ADR-P240): **the reservation IS
the org row's ``uen``** — the UNIQUE constraint and the P237 neutral
duplicate gate keep protecting by construction (a live reservation
blocks, a released one cannot). The ``core.uen_claim`` row carries
the WHO/WHEN/WHAT-EVIDENCE trail:

- ``claim_uen_for_new_org`` — the create seam (PENDING, the window
  from ``UEN_CLAIM_WINDOW_DAYS``);
- ``release_expired_claims`` — the lazy sweeper wrapper (the
  SECURITY DEFINER ``core.release_expired_uen_claims()``: the
  cross-boundary release must run under the app-role RLS server
  too). Called at the duplicate gate and the position read — the
  unverified reservation is TIME-LIMITED, and the freed UEN is
  re-claimable WITHOUT database edits (the acceptance evidence's own
  recovery line);
- ``get_uen_claim_position`` — the honest state read (NONE / LEGACY
  / PENDING / VERIFIED / EXPIRED / RELEASED / TRANSFERRED, the
  window's days remaining, the evidence, the releases);
- ``verify_uen_claim`` / ``transfer_uen_claim`` / ``release_claim``
  — the operator path (the mfa_unlock_totp_device convention: the
  operator shell is the recovery channel; NO HTTP surface for the
  privileged actions; every committed action emits its
  ``AuditEventLog`` row CRITICAL — the P126 doctrine: an unauditable
  privileged mutation does not happen);
- ``release_on_deactivation`` — LSG11-M04's own line ("Release the
  UEN on org deactivation");
- ``sync_claim_on_uen_change`` — the PATCH re-claim seam (the old
  claim RELEASES, the new UEN lands a fresh PENDING claim).

The LEGACY bridge (the P239 legacy-stamp doctrine): a pre-rung org
(uen set, NO claim row) reads LEGACY and is NEVER re-released by
the sweeper — it has no claim row to sweep. Every existing demo
substrate org and e2e journey rides it untouched.
"""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING, Any

from django.conf import settings
from django.db import connection, transaction
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, AuditEventLog, Organisation, UENClaim
from common.exceptions import ValidationError

if TYPE_CHECKING:
    import uuid

DEFAULT_WINDOW_DAYS = 14  # the P150 enrolment-grace convention, the repo's own grace vocabulary


def _window_days() -> int:
    """The configured reservation window (dev/testing default 14 days —
    the P150 enrolment-grace convention)."""
    raw = getattr(settings, "UEN_CLAIM_WINDOW_DAYS", DEFAULT_WINDOW_DAYS)
    try:
        return int(raw)
    except (TypeError, ValueError):
        return DEFAULT_WINDOW_DAYS


def release_expired_claims() -> int:
    """The lazy sweeper wrapper: every PENDING claim past its window
    flips to EXPIRED and its org's uen reservation releases. The
    SECURITY DEFINER function runs under both roles (the cross-boundary
    release); idempotent — a released claim never re-matches."""
    with connection.cursor() as cur:
        cur.execute("SELECT core.release_expired_uen_claims()")
        row = cur.fetchone()
    return int(row[0]) if row else 0


def claim_uen_for_new_org(
    org: Organisation, user: AppUser | None, entity_name: str
) -> UENClaim:
    """The create seam: creating an org WITH a UEN claims the
    reservation — PENDING, time-limited. Rides INSIDE the create's
    atomic block AFTER the P14/C-1 tenant-context set_config (the RLS
    WITH CHECK needs app.current_org_id — the seed placement
    doctrine)."""
    return UENClaim.objects.create(
        org=org,
        uen=org.uen or "",
        entity_name=entity_name,
        status="PENDING",
        claimed_by=user,
        expires_at=dj_tz.now() + timedelta(days=_window_days()),
    )


def _latest_claim(org: Organisation) -> UENClaim | None:
    return (
        UENClaim.objects.filter(org=org)
        .order_by("-claimed_at", "-id")
        .first()
    )


def get_uen_claim_position(org: Organisation) -> dict[str, Any]:
    """The honest state read — the lifecycle's own single source for
    the API pair.

    P241 rider (the live-probe lesson, the P144 read-only doctrine):
    this read runs inside GETs, and a GET's request-spanning
    transaction is SET TRANSACTION READ ONLY — the sweeper's UPDATE
    statement REFUSES the moment it actually executes (the latent
    500 class: the pre-P241 read called the sweeper unconditionally,
    which only ever passed because no API test carried a stale
    claim). The read therefore WRITES NOTHING and COMPUTES the
    effective state: a PENDING claim past its window reads EXPIRED
    (days_remaining 0) with the row untouched — the materialising
    sweep + the uen release run at the WRITE seams (the duplicate
    gate, the create/PATCH seams, the operator shell), where the
    transaction is read-write."""
    org.refresh_from_db()
    claim = _latest_claim(org)
    if claim is None:
        if org.uen:
            # the LEGACY bridge — a pre-rung holding, disclosed, never
            # re-released by the sweeper (no claim row to sweep)
            return {
                "claim_id": None,
                "claim_status": "LEGACY",
                "uen": org.uen,
                "entity_name": None,
                "claimed_at": None,
                "expires_at": None,
                "days_remaining": None,
                "evidence_reference": None,
                "verified_at": None,
                "released_at": None,
                "window_days": _window_days(),
                "legacy_reservation": True,
            }
        return {
            "claim_id": None,
            "claim_status": "NONE",
            "uen": None,
            "entity_name": None,
            "claimed_at": None,
            "expires_at": None,
            "days_remaining": None,
            "evidence_reference": None,
            "verified_at": None,
            "released_at": None,
            "window_days": _window_days(),
            "legacy_reservation": False,
        }
    days_remaining: int | None = None
    effective_status = claim.status
    if claim.status == "PENDING" and claim.expires_at is not None:
        delta = claim.expires_at - dj_tz.now()
        if delta <= timedelta(0):
            # the effective expiry, COMPUTED — the read writes nothing
            # (the P144 doctrine); the materialising sweep and the uen
            # release run at the write seams.
            effective_status = "EXPIRED"
        else:
            days_remaining = max(delta.days, 0)
    return {
        "claim_id": claim.id,
        "claim_status": effective_status,
        "uen": org.uen,
        "claim_uen": claim.uen,
        "entity_name": claim.entity_name,
        "claimed_at": claim.claimed_at,
        "expires_at": claim.expires_at,
        "days_remaining": days_remaining,
        "evidence_reference": claim.evidence_reference,
        "verified_at": claim.verified_at,
        "released_at": claim.released_at,
        "window_days": _window_days(),
        "legacy_reservation": False,
    }


def _require_evidence(evidence_reference: str) -> str:
    cleaned = (evidence_reference or "").strip()
    if not cleaned:
        raise ValidationError(
            "Verified ownership requires evidence — supply the "
            "ownership evidence reference (the ACRA BizFile extract "
            "reference etc.) the operator verified against.",
            code="evidence_required",
        )
    return cleaned[:200]


def _emit(
    claim: UENClaim,
    action: str,
    operator: AppUser | None,
    extra: dict[str, Any] | None = None,
) -> None:
    """The dedicated lifecycle audit row (critical — the P126
    doctrine: a privileged mutation that cannot be audited does not
    happen)."""
    new_data: dict[str, Any] = {
        "uen": claim.uen,
        "entity_name": claim.entity_name,
        "status": claim.status,
    }
    if claim.evidence_reference:
        new_data["evidence_reference"] = claim.evidence_reference
    if extra:
        new_data.update(extra)
    AuditEventLog.emit(
        user_id=operator.id if operator is not None else None,
        action=action,
        entity_schema="core",
        entity_table="uen_claim",
        entity_id=claim.id,
        new_data=new_data,
        critical=True,
    )


@transaction.atomic
def verify_uen_claim(
    claim_id: uuid.UUID, operator: AppUser, evidence_reference: str
) -> UENClaim:
    """The operator path: PENDING → VERIFIED with the evidence — the
    standing reservation (the sweeper never releases it)."""
    try:
        claim = UENClaim.objects.select_for_update().get(pk=claim_id)
    except UENClaim.DoesNotExist as exc:
        raise ValidationError(
            "No UEN claim exists with that identifier.",
            code="claim_not_found",
        ) from exc
    if claim.status != "PENDING":
        raise ValidationError(
            f"Only a PENDING claim can be verified — this claim is "
            f"{claim.status} (terminal states never resurrect).",
            code="claim_not_pending",
        )
    cleaned = _require_evidence(evidence_reference)
    claim.status = "VERIFIED"
    claim.evidence_reference = cleaned
    claim.verified_by = operator
    claim.verified_at = dj_tz.now()
    claim.save(update_fields=[
        "status", "evidence_reference", "verified_by", "verified_at", "updated_at",
    ])
    _emit(claim, "UEN_CLAIM_VERIFIED", operator)
    return claim


@transaction.atomic
def transfer_uen_claim(
    uen: str,
    target_org_id: uuid.UUID,
    operator: AppUser,
    evidence_reference: str,
) -> UENClaim:
    """The audited dispute/transfer: verified ownership transfers
    ONLY with evidence and audit. The holding claim flips to
    TRANSFERRED with its org's reservation released; the target
    org's successor claim lands VERIFIED with the evidence and the
    supersedes chain (the P239 reverses convention — the mistaken
    row's evidence is retained, its reservation drops)."""
    cleaned = _require_evidence(evidence_reference)
    normalised = (uen or "").strip().upper()
    if not normalised:
        raise ValidationError(
            "A UEN is required for a transfer.",
            code="uen_required",
        )
    release_expired_claims()  # the lazy expiry first — an expired hold is free, never transferred
    try:
        target = Organisation.objects.select_for_update().get(pk=target_org_id)
    except Organisation.DoesNotExist as exc:
        raise ValidationError(
            "No target organisation exists with that identifier.",
            code="org_not_found",
        ) from exc
    if target.uen:
        raise ValidationError(
            "The target organisation already holds a UEN reservation "
            f"({target.uen}) — an organisation carries one UEN; "
            "release it before transferring another.",
            code="target_holds_a_uen",
        )
    holder = Organisation.objects.select_for_update().filter(uen=normalised).first()
    if holder is None:
        raise ValidationError(
            "No standing reservation holds that UEN — nothing to "
            "transfer (a free UEN claims through the ordinary path).",
            code="uen_not_held",
        )
    old_claim = _latest_claim(holder)
    if old_claim is not None and old_claim.status not in ("PENDING", "VERIFIED"):
        old_claim = None  # a terminal claim row no longer holds anything
    if old_claim is not None:
        old_claim.status = "TRANSFERRED"
        old_claim.released_at = dj_tz.now()
        old_claim.save(update_fields=["status", "released_at", "updated_at"])
    holder.uen = None
    holder.save(update_fields=["uen", "updated_at"])
    successor = UENClaim.objects.create(
        org=target,
        uen=normalised,
        entity_name=target.legal_name or target.name,
        status="VERIFIED",
        evidence_reference=cleaned,
        claimed_by=operator,
        verified_by=operator,
        claimed_at=dj_tz.now(),
        expires_at=dj_tz.now() + timedelta(days=_window_days()),
        verified_at=dj_tz.now(),
        supersedes_claim=old_claim,
    )
    target.uen = normalised
    target.save(update_fields=["uen", "updated_at"])
    _emit(
        successor,
        "UEN_CLAIM_TRANSFERRED",
        operator,
        {
            "superseded_claim_id": str(old_claim.id) if old_claim else None,
            "previous_holder_org_id": str(holder.id),
            "target_org_id": str(target.id),
        },
    )
    return successor


@transaction.atomic
def release_claim(
    claim_id: uuid.UUID, operator: AppUser | None, reason: str
) -> UENClaim:
    """The explicit operator release: a live (PENDING/VERIFIED) claim
    returns its reservation to the pool (audited, terminal)."""
    try:
        claim = UENClaim.objects.select_for_update().get(pk=claim_id)
    except UENClaim.DoesNotExist as exc:
        raise ValidationError(
            "No UEN claim exists with that identifier.",
            code="claim_not_found",
        ) from exc
    if claim.status not in ("PENDING", "VERIFIED"):
        raise ValidationError(
            f"Only a live (PENDING/VERIFIED) claim can release — this "
            f"claim is {claim.status} (terminal states never move).",
            code="claim_not_releasable",
        )
    claim.status = "RELEASED"
    claim.released_at = dj_tz.now()
    claim.save(update_fields=["status", "released_at", "updated_at"])
    Organisation.objects.filter(pk=claim.org_id, uen=claim.uen).update(uen=None)
    _emit(claim, "UEN_CLAIM_RELEASED", operator, {"reason": (reason or "")[:200]})
    return claim


@transaction.atomic
def release_on_deactivation(
    org: Organisation, actor_id: uuid.UUID | None
) -> None:
    """LSG11-M04's own line: 'Release the UEN on org deactivation' —
    a deactivated org is not operating; its live claim RELEASES and
    the reservation returns to the pool (a LEGACY org has no claim
    row — its uen clears with the same audited org-row UPDATE)."""
    claim = _latest_claim(org)
    if claim is not None and claim.status in ("PENDING", "VERIFIED"):
        claim.status = "RELEASED"
        claim.released_at = dj_tz.now()
        claim.save(update_fields=["status", "released_at", "updated_at"])
        operator = (
            AppUser.objects.filter(pk=actor_id).first()
            if actor_id is not None
            else None
        )
        _emit(
            claim,
            "UEN_CLAIM_RELEASED",
            operator,
            {"reason": "organisation deactivation"},
        )
    if org.uen:
        Organisation.objects.filter(pk=org.pk, uen=org.uen).update(uen=None)
        org.uen = None


@transaction.atomic
def sync_claim_on_uen_change(
    org: Organisation,
    old_uen: str | None,
    new_uen: str | None,
    actor_id: uuid.UUID | None,
) -> None:
    """The PATCH re-claim seam: a uen change relinquishes the old
    claim (RELEASES) and claims the new UEN (a fresh PENDING claim —
    the re-claim rides the same window). A uen clear is the same
    relinquish with no successor."""
    claim = _latest_claim(org)
    if (
        claim is not None
        and claim.status in ("PENDING", "VERIFIED")
        and (old_uen is None or claim.uen == (old_uen or "").strip().upper())
    ):
        claim.status = "RELEASED"
        claim.released_at = dj_tz.now()
        claim.save(update_fields=["status", "released_at", "updated_at"])
        operator = (
            AppUser.objects.filter(pk=actor_id).first()
            if actor_id is not None
            else None
        )
        _emit(
            claim,
            "UEN_CLAIM_RELEASED",
            operator,
            {"reason": "uen relinquished on update"},
        )
    normalised_new = (new_uen or "").strip().upper() or None
    if normalised_new:
        operator = (
            AppUser.objects.filter(pk=actor_id).first()
            if actor_id is not None
            else None
        )
        UENClaim.objects.create(
            org=org,
            uen=normalised_new,
            entity_name=org.legal_name or org.name,
            status="PENDING",
            claimed_by=operator,
            expires_at=dj_tz.now() + timedelta(days=_window_days()),
        )
