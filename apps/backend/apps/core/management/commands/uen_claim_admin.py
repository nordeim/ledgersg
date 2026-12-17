"""P240/M06-deeper (ADR-P240) — the UEN claim lifecycle's operator
shell (the mfa_unlock_totp_device convention: the operator shell IS
the recovery channel the audit names — "complete ownership
verification with the operator" — with NO HTTP surface for the
privileged actions; an attacker-reachable verify/transfer endpoint
is the opposite of the lifecycle's purpose).

The actions (one per invocation, all dry-run by default):

- ``--verify --claim <uuid> --evidence <ref> [--commit]`` — a PENDING
  claim flips to VERIFIED with the evidence (the standing
  reservation: the sweeper never releases it);
- ``--transfer --uen <uen> --to-org <uuid> --evidence <ref>
  [--commit]`` — the audited dispute/transfer: the holding claim
  flips to TRANSFERRED with its org's reservation released, the
  target org's successor claim lands VERIFIED with the evidence and
  the supersedes chain (verified ownership transfers ONLY with
  evidence and audit);
- ``--release --claim <uuid> [--reason <text>] [--commit]`` — the
  explicit operator release (a live claim returns its reservation
  to the pool).

The conventions (the P209 operator-unlock doctrine):

- **dry-run by default** — ``--commit`` is the explicit write flag;
- **the audit row lands on every committed action** — the service
  seam emits the UEN_CLAIM_VERIFIED / UEN_CLAIM_TRANSFERRED /
  UEN_CLAIM_RELEASED row through AuditEventLog.emit CRITICAL (the
  P126 doctrine: an unauditable privileged mutation does not
  happen);
- **zero secret logging** — the report names the claim id, the UEN,
  the entity name and the outcomes only;
- **the honest outcomes** — an unknown claim/org or a typed refusal
  (a terminal state, missing evidence, a free UEN, a target that
  already holds a UEN) is a nonzero-exit CommandError, never a
  silent no-op;
- **NO HTTP surface** — the member API pair only READS the position
  (GET /api/v1/{org_id}/uen-claim/); every lifecycle mutation is
  here.
"""

from __future__ import annotations

import uuid as uuid_module
from typing import TYPE_CHECKING, Any

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.core.models import AppUser, UENClaim
from apps.core.services import uen_claim_service
from common.exceptions import ValidationError

if TYPE_CHECKING:
    import argparse


class Command(BaseCommand):
    help = (
        "The UEN claim lifecycle's operator shell (P240/M06-deeper): "
        "verify, transfer or release a claim-then-verify reservation. "
        "Dry-run by default — pass --commit to land the write."
    )

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        parser.add_argument("--verify", action="store_true", help="verify a PENDING claim")
        parser.add_argument("--transfer", action="store_true", help="transfer a held UEN")
        parser.add_argument("--release", action="store_true", help="release a live claim")
        parser.add_argument("--claim", type=str, default="", help="the claim UUID (verify/release)")
        parser.add_argument("--uen", type=str, default="", help="the transferred UEN")
        parser.add_argument("--to-org", type=str, default="", help="the target organisation UUID")
        parser.add_argument(
            "--evidence", type=str, default="", help="the ownership evidence reference"
        )
        parser.add_argument("--reason", type=str, default="", help="the release reason (audited)")
        parser.add_argument(
            "--as-user", type=str, default="", help="the operator's account (email or UUID)"
        )
        parser.add_argument(
            "--commit", action="store_true", help="land the write (default: dry-run)"
        )

    def _operator(self, as_user: str) -> AppUser | None:
        if not as_user:
            return None
        queryset = AppUser.objects.all()
        try:
            parsed = uuid_module.UUID(as_user)
        except ValueError:
            operator = queryset.filter(email=as_user).first()
        else:
            operator = queryset.filter(pk=parsed).first()
        if operator is None:
            raise CommandError(f"no account matches --as-user {as_user!r}")
        return operator

    @transaction.atomic
    def handle(self, *args: Any, **options: Any) -> None:
        verify = bool(options["verify"])
        transfer = bool(options["transfer"])
        release = bool(options["release"])
        chosen = sum(1 for flag in (verify, transfer, release) if flag)
        if chosen != 1:
            raise CommandError(
                "exactly one action per invocation: --verify, --transfer or --release"
            )
        operator = self._operator(str(options["as_user"]))
        evidence = str(options["evidence"] or "")
        reason = str(options["reason"] or "")
        commit = bool(options["commit"])
        claim_arg = str(options["claim"] or "")
        uen_arg = str(options["uen"] or "").strip().upper()
        to_org_arg = str(options["to_org"] or "")

        if verify:
            self._verify(claim_arg, evidence, operator, commit)
        elif transfer:
            self._transfer(uen_arg, to_org_arg, evidence, operator, commit)
        else:
            self._release(claim_arg, reason, operator, commit)

    def _verify(
        self,
        claim_arg: str,
        evidence: str,
        operator: AppUser | None,
        commit: bool,
    ) -> None:
        if not claim_arg:
            raise CommandError("--verify requires --claim <uuid>")
        try:
            claim_id = uuid_module.UUID(claim_arg)
        except ValueError as exc:
            raise CommandError(f"--claim is not a UUID: {claim_arg!r}") from exc
        claim = UENClaim.objects.filter(pk=claim_id).first()
        if claim is None:
            raise CommandError(f"no UEN claim exists with id {claim_id}")
        self.stdout.write(
            f"[dry-run] claim {claim.id}: {claim.uen} for "
            f"{claim.entity_name!r} — status {claim.status}"
        )
        if not commit:
            self.stdout.write("[dry-run] verify would flip PENDING → VERIFIED; pass --commit")
            return
        if operator is None:
            raise CommandError("--verify --commit requires --as-user (the operator account)")
        try:
            verified = uen_claim_service.verify_uen_claim(claim.id, operator, evidence)
        except ValidationError as exc:
            raise CommandError(f"refused ({exc.code}): {exc.message}") from exc
        self.stdout.write(
            self.style.SUCCESS(
                f"VERIFIED — claim {verified.id}: {verified.uen} for "
                f"{verified.entity_name!r} (evidence {verified.evidence_reference!r}); "
                "the audit row landed"
            )
        )

    def _transfer(
        self,
        uen_arg: str,
        to_org_arg: str,
        evidence: str,
        operator: AppUser | None,
        commit: bool,
    ) -> None:
        if not uen_arg:
            raise CommandError("--transfer requires --uen <uen>")
        if not to_org_arg:
            raise CommandError("--transfer requires --to-org <uuid>")
        try:
            target_org_id = uuid_module.UUID(to_org_arg)
        except ValueError as exc:
            raise CommandError(f"--to-org is not a UUID: {to_org_arg!r}") from exc
        uen_claim_service.release_expired_claims()  # the honest pre-read: an expired hold is free
        from apps.core.models import Organisation

        holder = Organisation.objects.filter(uen=uen_arg).first()
        target = Organisation.objects.filter(pk=target_org_id).first()
        self.stdout.write(
            f"[dry-run] transfer {uen_arg}: holder="
            f"{holder.id if holder else None}, target="
            f"{target.id if target else None}"
        )
        if not commit:
            self.stdout.write("[dry-run] transfer would flip/land the claims; pass --commit")
            return
        if operator is None:
            raise CommandError("--transfer --commit requires --as-user (the operator account)")
        try:
            successor = uen_claim_service.transfer_uen_claim(
                uen_arg, target_org_id, operator, evidence
            )
        except ValidationError as exc:
            raise CommandError(f"refused ({exc.code}): {exc.message}") from exc
        self.stdout.write(
            self.style.SUCCESS(
                f"TRANSFERRED — {successor.uen} now held by org {successor.org_id} "
                f"(claim {successor.id}, evidence {successor.evidence_reference!r}, "
                f"supersedes {successor.supersedes_claim_id}); the audit row landed"
            )
        )

    def _release(
        self,
        claim_arg: str,
        reason: str,
        operator: AppUser | None,
        commit: bool,
    ) -> None:
        if not claim_arg:
            raise CommandError("--release requires --claim <uuid>")
        try:
            claim_id = uuid_module.UUID(claim_arg)
        except ValueError as exc:
            raise CommandError(f"--claim is not a UUID: {claim_arg!r}") from exc
        claim = UENClaim.objects.filter(pk=claim_id).first()
        if claim is None:
            raise CommandError(f"no UEN claim exists with id {claim_id}")
        self.stdout.write(
            f"[dry-run] claim {claim.id}: {claim.uen} for "
            f"{claim.entity_name!r} — status {claim.status}"
        )
        if not commit:
            self.stdout.write("[dry-run] release would flip the claim to RELEASED; pass --commit")
            return
        try:
            released = uen_claim_service.release_claim(claim.id, operator, reason)
        except ValidationError as exc:
            raise CommandError(f"refused ({exc.code}): {exc.message}") from exc
        self.stdout.write(
            self.style.SUCCESS(
                f"RELEASED — claim {released.id}: {released.uen} returned to the pool; "
                "the audit row landed"
            )
        )
