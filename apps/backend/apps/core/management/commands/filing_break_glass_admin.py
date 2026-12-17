"""P241/M07-deeper (ADR-P241) — the sole-filer break-glass record's
operator shell (the mfa_unlock_totp_device / uen_claim_admin
convention: the operator shell IS the independent-review channel the
reports demand — "independently reviewed" — with NO HTTP surface for
the privileged actions; the org has no second reviewer BY
CONSTRUCTION, and an attacker-reachable review/revocation endpoint is
the opposite of the record's purpose).

The actions (one per invocation, all dry-run by default):

- ``--review --record <uuid> --note <text> [--as-user <op>] [--commit]``
  — the INDEPENDENT review: the operator stamps
  reviewed_by/reviewed_at/review_note (metadata on the record, never a
  status — the review never mutates the grant; use-first-review-after);
- ``--revoke --record <uuid> [--reason <text>] [--as-user <op>]
  [--commit]`` — the accountability channel: ACTIVE → REVOKED (the
  grant dies going forward).

The conventions (the P209/P240 operator-shell doctrine):

- **dry-run by default** — ``--commit`` is the explicit write flag;
- **the audit row lands on every committed action** — the service
  seam emits the FILING_BREAK_GLASS_REVIEWED / REVOKED rows through
  AuditEventLog.emit CRITICAL (the P126 doctrine: an unauditable
  privileged mutation does not happen);
- **the operator identity is required for the commit** — the audit
  row records WHO reviewed/revoked (``--as-user``, the email or the
  UUID);
- **zero secret logging** — the report names the record id, the org,
  the status and the outcomes only;
- **the honest outcomes** — an unknown record or a typed refusal (a
  REVOKED row is never reviewable; an EXPIRED/REVOKED row is never
  revocable) is a nonzero-exit CommandError, never a silent no-op;
- **NO HTTP surface** — the member API pair only READS the posture
  and records the explicit emergency (POST
  /api/v1/{org_id}/filing-break-glass/); the privileged lifecycle
  actions are here.
"""

from __future__ import annotations

import uuid as uuid_module
from typing import TYPE_CHECKING, Any

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.core.models import AppUser, FilingBreakGlass
from apps.core.services import filing_break_glass_service
from common.exceptions import ValidationError

if TYPE_CHECKING:
    import argparse


class Command(BaseCommand):
    help = (
        "The sole-filer break-glass record's operator shell "
        "(P241/M07-deeper): independently review or revoke an "
        "emergency grant. Dry-run by default — pass --commit to land "
        "the write."
    )

    def add_arguments(self, parser: argparse.ArgumentParser) -> None:
        parser.add_argument(
            "--review", action="store_true", help="review a break-glass record"
        )
        parser.add_argument(
            "--revoke", action="store_true", help="revoke a live grant"
        )
        parser.add_argument(
            "--record", type=str, default="", help="the record UUID"
        )
        parser.add_argument(
            "--note", type=str, default="", help="the reviewer's note (audited)"
        )
        parser.add_argument(
            "--reason", type=str, default="", help="the revocation reason (audited)"
        )
        parser.add_argument(
            "--as-user", type=str, default="", help="the operator's account (email or UUID)"
        )
        parser.add_argument(
            "--commit", action="store_true", help="land the write (default: dry-run)"
        )

    def _operator(self, as_user: str) -> AppUser:
        """The operator identity is REQUIRED — the audit row records
        WHO reviewed/revoked (the independent-review doctrine: an
        anonymous review is no review)."""
        if not as_user:
            raise CommandError(
                "--as-user is required — the independent review/revocation "
                "must name its operator (the audit row records WHO acted)"
            )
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

    def _record_id(self, raw: str) -> uuid_module.UUID:
        try:
            return uuid_module.UUID(raw)
        except (TypeError, ValueError):
            raise CommandError(f"--record {raw!r} is not a UUID") from None

    @transaction.atomic
    def handle(self, *args: Any, **options: Any) -> None:
        review = bool(options["review"])
        revoke = bool(options["revoke"])
        chosen = sum(1 for flag in (review, revoke) if flag)
        if chosen != 1:
            raise CommandError(
                "exactly one action per invocation: --review or --revoke"
            )
        operator = self._operator(str(options["as_user"]))
        record_id = self._record_id(str(options["record"] or ""))
        note = str(options["note"] or "")
        reason = str(options["reason"] or "")
        commit = bool(options["commit"])

        try:
            record = FilingBreakGlass.objects.filter(pk=record_id).first()
            if record is None:
                raise CommandError(
                    f"no filing break-glass record exists with id {record_id}"
                )
            if review:
                self._review(record, operator, note, commit)
            else:
                self._revoke(record, operator, reason, commit)
        except ValidationError as exc:
            # the service's typed refusals are honest nonzero exits,
            # never silent no-ops (the P240 convention).
            raise CommandError(str(exc)) from exc

    def _review(
        self,
        record: FilingBreakGlass,
        operator: AppUser,
        note: str,
        commit: bool,
    ) -> None:
        if not commit:
            self.stdout.write(
                f"[dry-run] would review record {record.id} of org "
                f"{record.org_id} (status {record.status}) — note: "
                f"{note[:80]!r} as {operator.email}"
            )
            return
        reviewed = filing_break_glass_service.review_break_glass(
            record.id, operator=operator, note=note
        )
        self.stdout.write(
            f"REVIEWED — record {reviewed.id} of org {reviewed.org_id} "
            f"carries the independent review by {operator.email} at "
            f"{reviewed.reviewed_at}"
        )

    def _revoke(
        self,
        record: FilingBreakGlass,
        operator: AppUser,
        reason: str,
        commit: bool,
    ) -> None:
        if not commit:
            self.stdout.write(
                f"[dry-run] would revoke record {record.id} of org "
                f"{record.org_id} (status {record.status}) — reason: "
                f"{reason[:80]!r} as {operator.email}"
            )
            return
        revoked = filing_break_glass_service.revoke_break_glass(
            record.id, operator=operator, reason=reason
        )
        self.stdout.write(
            f"REVOKED — record {revoked.id} of org {revoked.org_id} is "
            f"terminal (revoked at {revoked.revoked_at} by "
            f"{operator.email}); the grant opens no gate going forward"
        )
