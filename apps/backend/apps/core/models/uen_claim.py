"""UENClaim model for LedgerSG.

Maps to core.uen_claim — the P240/M06-deeper claim-then-verify UEN
lifecycle (LSG11-M04 / LSG13-M04 / LSG14-M04 / LSG15-M08, the four
independent audit reports' global-UEN-uniqueness finding: "Introduce
claim-then-verify ownership, neutral unauthenticated errors,
time-limited reservations, and audited dispute/transfer handling.
Preserve duplicate protection without making it an existence
oracle.").

The lifecycle contract (docs/REMEDIATION_PLAN_2026-12-17_P240.md,
ADR-P240):

- one row per UEN claim against an organisation — PENDING is the
  TIME-LIMITED reservation (``expires_at`` — the settings key's
  window); VERIFIED is the standing one (the operator's evidence:
  ``evidence_reference`` + ``verified_by`` + ``verified_at``);
  EXPIRED / RELEASED / TRANSFERRED are the audited releases —
  terminal, their evidence retained;
- the reservation IS the org row's ``uen`` (the UNIQUE constraint
  and the neutral duplicate gate keep protecting by construction —
  a live reservation blocks, a released one cannot);
- ``supersedes_claim_id`` is the transfer chain: the successor claim
  names the claim it supersedes (the P239 reverses_allocation_id
  convention — the mistaken row's evidence is retained, its
  reservation drops);
- the lazy sweeper (``core.release_expired_uen_claims()``, SECURITY
  DEFINER) computes the effective expiry READ-ONLY (the P144/P241
  doctrine: the materialising sweep runs at the write seams; the
  read path never writes — the P243 doc-truth fix)
  position read — a LEGACY org (uen set, NO claim row) has nothing
  to sweep; the pre-rung holding stands (the P239 legacy-stamp
  doctrine).

The table carries the §17b THREE-policy RLS set (SELECT/INSERT/
UPDATE — NO DELETE: absence is the immutable-evidence backstop) and
the P133-class audit trigger. The model maps on ``models.Model``
(the P239 GSTSettlementAllocation precedent: an evidence row, not a
tenant CRUD entity).
"""

import uuid

from django.db import models


class UENClaim(models.Model):
    """One UEN reservation claim's lifecycle row — immutable evidence
    of who held the reservation, when it expired, and what evidence
    verified it."""

    STATUSES = [
        ("PENDING", "Pending verification"),
        ("VERIFIED", "Verified ownership"),
        ("EXPIRED", "Expired unverified"),
        ("RELEASED", "Released"),
        ("TRANSFERRED", "Transferred"),
    ]

    id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False, db_column="id"
    )
    org = models.ForeignKey(
        "Organisation",
        # P325/L-4: the UEN identity-claim evidence is STATUTORY-
        # RETENTION (the DDL rung v1.2.106 moves core.uen_claim's org
        # FK to RESTRICT; the ORM mirror keeps the collector honest).
        # PROTECT.
        on_delete=models.PROTECT,
        db_column="org_id",
        editable=False,
        related_name="uen_claims",
    )
    uen = models.CharField(
        db_column="uen",
        editable=False,
        max_length=20,
        help_text=(
            "the claimed UEN, normalised at the service (the P16 "
            "doctrine) — the reservation itself lives on the org row"
        ),
    )
    entity_name = models.CharField(
        db_column="entity_name",
        editable=False,
        max_length=255,
        help_text=(
            "the claimed entity's registered name — the evidence basis "
            "the operator verifies against"
        ),
    )
    status = models.CharField(
        db_column="status",
        editable=False,
        max_length=12,
        choices=STATUSES,
        default="PENDING",
        help_text=(
            "PENDING is the time-limited reservation (the lazy sweeper "
            "releases it past expires_at); VERIFIED the standing one; "
            "EXPIRED/RELEASED/TRANSFERRED are terminal releases"
        ),
    )
    evidence_reference = models.CharField(
        db_column="evidence_reference",
        editable=False,
        max_length=200,
        null=True,
        blank=True,
        help_text=(
            "the ownership evidence the operator verified against (the "
            "ACRA BizFile extract reference etc.) — verified ownership "
            "transfers only with evidence and audit"
        ),
    )
    claimed_by = models.ForeignKey(
        "AppUser",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        db_column="claimed_by",
        editable=False,
        related_name="uen_claims_filed",
    )
    verified_by = models.ForeignKey(
        "AppUser",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        db_column="verified_by",
        editable=False,
        related_name="uen_claims_verified",
    )
    claimed_at = models.DateTimeField(
        db_column="claimed_at", editable=False, auto_now_add=True
    )
    expires_at = models.DateTimeField(
        db_column="expires_at",
        editable=False,
        help_text="the time-limited reservation's window end (the PENDING state's own clock)",
    )
    verified_at = models.DateTimeField(
        db_column="verified_at", editable=False, null=True, blank=True
    )
    released_at = models.DateTimeField(
        db_column="released_at", editable=False, null=True, blank=True
    )
    supersedes_claim = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.DO_NOTHING,
        db_column="supersedes_claim_id",
        editable=False,
        related_name="successor_rows",
        help_text=(
            "the transfer chain — the claim this successor supersedes "
            "(it flips to TRANSFERRED in the same transaction)"
        ),
    )
    created_at = models.DateTimeField(
        db_column="created_at", editable=False, auto_now_add=True
    )
    updated_at = models.DateTimeField(
        db_column="updated_at", editable=False, auto_now=True
    )

    class Meta:
        managed = False
        db_table = 'core"."uen_claim'
        indexes = [
            models.Index(
                fields=["org", "status"],
                name="idx_uen_claim_org",
            ),
            models.Index(
                fields=["uen", "status"],
                name="idx_uen_claim_uen",
            ),
        ]

    def __str__(self) -> str:
        return (
            f"UENClaim(org={self.org_id}, {self.uen}, "
            f"status={self.status})"
        )
