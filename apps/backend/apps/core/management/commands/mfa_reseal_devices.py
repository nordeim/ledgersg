"""P185 / audit 2's M-02 — the MFA key-rotation reseal completion.

The 2026-12-11 independent audit (report 2, M-02): "MFA key rotation
lacks a reviewed reseal-completion mechanism … The previous key is
decrypt-only; ``seal()`` returns an ``enc:`` input unchanged. Existing
TOTP rows therefore stay on the old key unless another lifecycle
rewrites them. Operators can be trapped between retaining the old key
and losing device availability."

The pre-P185 rotation story was the DEPLOYMENT §12.9 runbook's
"devices re-seal lazily as users re-verify" sentence — a completion
mechanism that never completes for dormant users, and unsetting
``MFA_ENCRYPTION_KEY_PREVIOUS`` bricked their devices
(``mfa_secret_undecryptable``).

The command (the §12.6 AP-key runbook's own shape):

- **dry-run by default** — ``--commit`` is the explicit write flag;
  the dry-run reports the would-reseal count and changes NOTHING;
- **bounded** — ``--batch-size N`` (default 100) rows per batch with
  ``--sleep S`` (default 0.5s) between batches (the live-DB yield);
- **resumable** — each row's envelope write is its own committed
  atomic unit; a killed run leaves a consistent mixed state the
  re-run completes (the idempotent no-op contract);
- **verify-before-write** — the dual-read unseal is re-sealed in
  memory and the round-trip re-unsealed under the PRIMARY before the
  stored envelope is replaced (never writing a bad envelope);
- **fail-closed accounting** — a row that cannot be unsealed under
  the key pair (a third unknown key) is REPORTED (row id + outcome,
  never the secret), the healthy rows still re-seal, and the command
  exits non-zero (the operator fixes the row and re-runs);
- **zero secret logging** — the report names counts + row ids +
  outcomes only; the secret value never appears in any output.
"""

from __future__ import annotations

import time
from typing import Any

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.core.models import TotpDevice
from common.exceptions import ValidationError
from common.mfa_crypto import seal, unseal


class Command(BaseCommand):
    help = (
        "Re-seal live TOTP device rows under the PRIMARY MFA key during a "
        "key rotation (audit 2's M-02): run under the rotation window "
        "(MFA_ENCRYPTION_KEY = NEW, MFA_ENCRYPTION_KEY_PREVIOUS = OLD); "
        "dry-run by default — pass --commit to write. Idempotent: a "
        "second run reports 'already on the primary' rows and re-seals "
        "nothing."
    )

    def add_arguments(self, parser: Any) -> None:
        parser.add_argument(
            "--commit",
            action="store_true",
            help="write the re-sealed envelopes (the default is the dry-run)",
        )
        parser.add_argument(
            "--batch-size",
            type=int,
            default=100,
            help="rows per batch (default 100)",
        )
        parser.add_argument(
            "--sleep",
            type=float,
            default=0.5,
            help="seconds between batches (default 0.5 — the live-DB yield)",
        )

    def handle(self, *args: Any, **options: Any) -> None:  # noqa: ARR401
        commit: bool = bool(options["commit"])
        batch_size: int = max(1, int(options["batch_size"]))
        sleep_s: float = max(0.0, float(options["sleep"]))

        # the window's own precondition: a PRIMARY key must be set (the
        # E098 boot gate's own first clause — never reseal into nothing)
        from django.conf import settings

        primary = getattr(settings, "MFA_ENCRYPTION_KEY", "") or ""
        if not primary:
            raise CommandError(
                "MFA_ENCRYPTION_KEY is not set — the rotation window is "
                "incomplete (set the NEW primary key first; the E098 "
                "boot gate's own first clause)."
            )

        qs = TotpDevice.objects.filter(revoked_at=None).order_by("pk")
        total = qs.count()
        resealed = 0
        already_primary = 0
        failed = 0
        failed_ids: list[str] = []

        self.stdout.write(
            f"[mfa-reseal] live devices: {total} | mode: "
            f"{'COMMIT' if commit else 'DRY-RUN (pass --commit to write)'}"
        )

        offset = 0
        while True:
            batch = list(qs[offset : offset + batch_size])  # noqa: E203
            if not batch:
                break
            for device in batch:
                outcome = self._reseal_one(device, primary, commit)
                if outcome == "resealed":
                    resealed += 1
                elif outcome == "already-primary":
                    already_primary += 1
                else:  # failed — reported, never silently left
                    failed += 1
                    failed_ids.append(str(device.pk))
            offset += len(batch)
            if offset < total and sleep_s:
                time.sleep(sleep_s)

        # the report (counts + ids only — never a secret)
        if commit:
            self.stdout.write(
                f"[mfa-reseal] re-sealed: {resealed} | "
                f"already on the primary: {already_primary} | "
                f"failed: {failed}"
            )
        else:
            self.stdout.write(
                f"[mfa-reseal] would re-seal: {resealed} | "
                f"already on the primary: {already_primary} | "
                f"failed (unsealable under the key pair): {failed}"
            )
        if failed_ids:
            self.stdout.write(
                "[mfa-reseal] failed rows (fix the key window and "
                f"re-run): {', '.join(failed_ids)}"
            )
            raise CommandError(
                f"{failed} row(s) could not be re-sealed — see the failed "
                "row ids above (the resumable shape: the healthy rows "
                "have been re-sealed; fix the failed rows and re-run)."
            )

    def _reseal_one(
        self, device: TotpDevice, primary_key: str, commit: bool
    ) -> str:
        """One row's outcome: 'resealed' | 'already-primary' | 'failed'.

        The dual-read unseal (PRIMARY then PREVIOUS) recovers the
        secret; the verify-before-write round-trip re-unseals the
        candidate envelope under the PRIMARY alone before the write.
        Each row's write is its own committed atomic unit (resumable);
        the secret value never leaves this function.
        """
        from cryptography.fernet import Fernet, InvalidToken

        stored = device.secret
        # the fast path: the row already decrypts under the PRIMARY
        try:
            plaintext = unseal(stored)
        except ValidationError:
            return "failed"
        # already on the primary? unseal() tries the primary FIRST — a
        # row that decrypts under the primary alone is done (probe
        # directly so the PREVIOUS key is never needed for the check)
        token = stored[len("enc:") :].encode() if stored.startswith("enc:") else b""
        try:
            Fernet(primary_key.encode()).decrypt(token)
        except InvalidToken:
            pass  # the rotation window's row — reseal below
        else:
            return "already-primary"
        if not commit:
            return "resealed"  # the dry-run's would-reseal count
        # the verify-before-write round-trip: the candidate envelope
        # must decrypt under the PRIMARY alone BEFORE the stored row
        # is replaced (never writing a bad envelope)
        candidate = seal(plaintext)
        candidate_token = candidate[len("enc:") :].encode()
        try:
            Fernet(primary_key.encode()).decrypt(candidate_token)
        except InvalidToken as exc:  # pragma: no cover — the belt-and-braces arm
            raise CommandError(
                f"the re-seal round-trip failed for row {device.pk} — "
                "the candidate envelope did not decrypt under the "
                "primary (no write happened)"
            ) from exc
        with transaction.atomic():
            TotpDevice.objects.filter(pk=device.pk).update(secret=candidate)
        return "resealed"
