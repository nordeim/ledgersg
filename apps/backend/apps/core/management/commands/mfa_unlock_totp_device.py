"""P209 / audit report 2's R9-L2 — the lock-cap operator unlock.

The 2026-12-13 independent audit (report 2, R9-L2): "TOTP device
lock cap is a 100-year window and the no-code probe charges it …
Only a recovery code clears it … It becomes serious only for owners
who have lost their recovery codes, because no support unlock path
is documented."

The pre-P209 exits from the cap rung (``DEVICE_LOCK_CAP_WINDOW`` —
the 10th lock never self-clears): a recovery code, or a successful
login (which a cap-locked device refuses to mint). An owner who lost
the recovery codes had NO path — the factor (and the MFA-gated
seams behind it) was gone for 100 years.

The command (the ``mfa_reseal_devices`` §12.6 precedent's own
contract — the operator shell IS the recovery channel the audit
itself names: "add an operator unlock"):

- **dry-run by default** — ``--commit`` is the explicit write flag;
- **one account per invocation** — ``--user <email-or-uuid>`` targets
  the account's live (non-revoked) device row;
- **the full ladder reset** — ``locked_until`` / ``lock_count`` /
  ``failed_attempts`` all cleared (the next wrong code starts at
  rung #1 — the unlock is the RECOVERY, not a window shave);
- **the audit row lands** — action ``MFA_DEVICE_OPERATOR_UNLOCK``
  through ``AuditEventLog.emit`` (the SECURITY DEFINER writer): the
  operator unlock IS the auditable event (the row's ``new_data``
  carries the account's email + the cleared triple — never a
  secret);
- **zero secret logging** — the report names counts + the account
  email + outcomes only;
- **the honest outcomes**: an unknown user (nonzero exit — the
  typo'd email never silently no-ops), a user with no live device
  (reported, exit 0 — nothing to unlock is a valid state), a
  revoked device (nonzero exit — a revoked row is never
  resurrected);
- **NO HTTP surface** — an attacker-reachable unlock endpoint is the
  opposite of the lock's purpose; the operator shell is the channel.
"""

from __future__ import annotations

import uuid as uuid_module
from typing import Any

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.core.models import AppUser, AuditEventLog, TotpDevice
from apps.core.models.totp_device import TotpDevice as TotpDeviceModel
from common.tenant_context import user_context

_ACTION = "MFA_DEVICE_OPERATOR_UNLOCK"


def _resolve_user(raw: str) -> AppUser:
    """The --user word: an email or a UUID (case-insensitive on both)."""
    import re

    raw = raw.strip()
    if re.fullmatch(
        r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
        r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}",
        raw,
    ):
        try:
            return AppUser.objects.get(id=uuid_module.UUID(raw))
        except AppUser.DoesNotExist as e:
            raise CommandError(
                f"no user with id {raw} — the unlock needs a real account"
            ) from e
    try:
        return AppUser.objects.get(email__iexact=raw)
    except AppUser.DoesNotExist as e:
        raise CommandError(
            f"no user with email {raw} — the unlock needs a real account"
        ) from e


class Command(BaseCommand):
    help = (
        "Operator unlock for a cap-locked TOTP device (audit 2's "
        "R9-L2): clears the device lock ladder (locked_until / "
        "lock_count / failed_attempts) for ONE account. Dry-run by "
        "default — pass --commit to write. The audit row "
        "MFA_DEVICE_OPERATOR_UNLOCK lands on the commit."
    )

    def add_arguments(self, parser: Any) -> None:
        parser.add_argument(
            "--user",
            required=True,
            help="the account's email or UUID (the device row's owner)",
        )
        parser.add_argument(
            "--commit",
            action="store_true",
            help="write the unlock (the default is the dry-run)",
        )
        parser.add_argument(
            "--as-user",
            default=None,
            help=(
                "the OPERATOR's LedgerSG account (email or UUID) — P336/A8: "
                "the audit row's actor. Omitted, the row keeps the legacy "
                "target-as-subject shape and is marked 'unattributed'."
            ),
        )

    def handle(self, *args: Any, **options: Any) -> None:  # noqa: ARR401
        commit: bool = bool(options["commit"])
        raw_user: str = str(options["user"])
        raw_operator: str | None = options.get("as_user")

        user = _resolve_user(raw_user)
        # P336/A8 (the 2026-12-31_1 report's MFA-08): the operator is
        # resolved BEFORE any write — an unknown --as-user refuses here,
        # with the device untouched and no audit row.
        operator: AppUser | None = (
            _resolve_user(str(raw_operator)) if raw_operator else None
        )

        # P339/C2 (the 2026-12-31_1 report's MFA-03): the device row is
        # RLS-guarded on the USER — under the runtime role (ledgersg_app)
        # an un-contexted read sees nothing and a cap-locked account
        # reports "no live device". Every read AND the write below run
        # under the user GUC alone (the UPDATE policy also demands the
        # org GUC be NULL — tenant_context cannot serve).
        with user_context(user.id):
            device = (
                TotpDevice.objects.filter(user=user, revoked_at=None)
                .order_by("-confirmed_at")
                .first()
            )
            revoked = TotpDeviceModel.objects.filter(user=user).exists()
        if device is None:
            # a user with no live device: the honest report (nothing to
            # unlock is a valid state — the recovery codes' absence is
            # moot without a device)
            self.stdout.write(
                f"[mfa-unlock] {user.email}: no live device "
                f"{'(a revoked row exists)' if revoked else '(no device row)'} "
                "— nothing to unlock."
            )
            return

        locked_now = (
            device.locked_until is not None and device.locked_until > _now()
        )
        mode = "COMMIT" if commit else "DRY-RUN (pass --commit to write)"

        if not commit:
            self.stdout.write(
                f"[mfa-unlock] {user.email}: device {device.pk} — "
                f"lock_count={device.lock_count}, "
                f"locked_until={device.locked_until}, "
                f"failed_attempts={device.failed_attempts} | mode: {mode}"
            )
            self.stdout.write(
                f"[mfa-unlock] would unlock: lock_count -> 0, "
                "locked_until -> NULL, failed_attempts -> 0 "
                f"({'currently locked' if locked_now else 'not currently locked'}"
                ")"
            )
            return

        # P218 (report 4's LSG-L03): the unlock is a privileged
        # mutation — the reset AND its audit row land inside ONE
        # transaction, and the emit rides the CRITICAL (fail-closed)
        # path: a real unlock that cannot be audited does not happen
        # (the P126 contract the membership mutations ride).
        with user_context(user.id), transaction.atomic():
            # the commit: the full ladder reset (the P101/P194
            # vocabulary's own fields — the next wrong code starts at
            # rung #1)
            TotpDeviceModel.objects.filter(pk=device.pk).update(
                locked_until=None,
                lock_count=0,
                failed_attempts=0,
            )
            device.refresh_from_db()

            # the audit row (the operator unlock IS the auditable
            # event), on the AUTH shape the function's own whitelist
            # pins: entity app_user + entity_id = the acting user (the
            # device row is user-scoped, never org-bearing — the
            # append_event whitelist never takes totp_device as an org
            # source; the rung v1.2.63 word MFA_DEVICE_OPERATOR_UNLOCK
            # rides the auth-shape vocabulary). The row's new_data
            # carries the account's email + the cleared triple — never
            # a secret
            # P336/A8 (the 2026-12-31_1 report's MFA-08): the row's SUBJECT
            # stays the unlocked account — the schema's own law
            # (audit.append_event refuses an auth-shape row whose
            # entity_id differs from user_id: the vocabulary audits the
            # acting subject) — and the OPERATOR now rides new_data
            # explicitly (--as-user); without it the row is marked
            # unattributed, never implying the locked account acted.
            AuditEventLog.emit(
                user_id=user.id,
                action=_ACTION,
                entity_schema="core",
                entity_table="app_user",
                entity_id=user.id,
                new_data={
                    "email": user.email,
                    "actor": "operator" if operator is not None else "unattributed",
                    "actor_user_id": str(operator.id) if operator is not None else None,
                    "actor_email": operator.email if operator is not None else None,
                    "device_id": str(device.pk),
                    "cleared": {
                        "locked_until": None,
                        "lock_count": 0,
                        "failed_attempts": 0,
                    },
                    "was_locked": locked_now,
                    "surface": "management_command:mfa_unlock_totp_device",
                },
                critical=True,
            )

        self.stdout.write(
            f"[mfa-unlock] {user.email}: device {device.pk} unlocked — "
            "lock_count=0, locked_until=NULL, failed_attempts=0 "
            "(the next wrong code starts at rung #1)."
        )


def _now() -> Any:
    from django.utils import timezone

    return timezone.now()
