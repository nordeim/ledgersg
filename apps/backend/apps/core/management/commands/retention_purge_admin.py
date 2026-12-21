"""P282 Wave C — the retention policy's operator shell (report 2's
LSG26-M05: "a separately authorised purge only after the retention
floor and legal-hold checks"; the mfa_unlock_totp_device /
filing_break_glass_admin convention: the operator shell IS the
authorisation channel — NO HTTP surface for the privileged
actions; the member API never purges).

The actions (one per invocation, all dry-run by default):

- ``--list`` — the purge-eligible inventory: the FILED/AMENDED
  returns PAST their five-year retention floor and NOT on legal
  hold;
- ``--purge --return <uuid> --archive-dir <dir> --as-user <op>
  [--commit]`` — the single-return authorised purge (the checks —
  the floor, the hold, the status; the ARCHIVE — the
  export-before-purge guarantee, P283: the evidence is serialized
  to ``return_<id>.json`` in the named directory BEFORE any
  delete, no archive no purge; the children-first ordered delete;
  the CRITICAL audit row on every committed action — the archive
  path + the SHA-256 digest ride it);
- ``--hold --return <uuid> [--release] --as-user <op> [--commit]``
  — the legal hold's own toggle (the owner's administrative
  action: a held return is never purgeable until released; the
  toggle never touches the evidence).

The conventions (the P209/P240 operator-shell doctrine): dry-run by
default (``--commit`` is the explicit write flag); the audit row
lands on every committed action (``AuditEventLog.emit`` CRITICAL —
the P126 doctrine); the operator identity is required for the
commit; zero secret logging; the honest outcomes (an unknown return
or a typed refusal is a nonzero-exit CommandError, never a silent
no-op).
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from django.core.management.base import BaseCommand, CommandError

if TYPE_CHECKING:
    from argparse import ArgumentParser


class Command(BaseCommand):
    help = (
        "The retention policy's operator shell (P282, LSG26-M05): "
        "the authorised post-floor purge + the legal-hold toggle — "
        "dry-run by default, audited on every commit."
    )

    def add_arguments(
        self, parser: ArgumentParser
    ) -> None:
        group = parser.add_mutually_exclusive_group(required=True)
        group.add_argument(
            "--list",
            action="store_true",
            help="the purge-eligible inventory (past floor, not held)",
        )
        group.add_argument(
            "--purge",
            action="store_true",
            help="the single-return authorised purge (needs --return)",
        )
        group.add_argument(
            "--hold",
            action="store_true",
            help="the legal-hold toggle (needs --return)",
        )
        parser.add_argument("--return", type=str, default="")
        parser.add_argument(
            "--release",
            action="store_true",
            help="with --hold: release the hold (default: set it)",
        )
        parser.add_argument(
            "--archive-dir",
            type=str,
            default="",
            help=(
                "the archive destination (REQUIRED for --purge "
                "--commit): the export-before-purge guarantee — the "
                "evidence (the return + every FK child: the "
                "coverage, the allocations, the retained assets, "
                "the reminder deliveries) is serialized to "
                "return_<id>.json before the delete; no archive, no "
                "purge. RECOVERY NOTE: if the purge's transaction "
                "rolls back AFTER the file write (a guard refusal, "
                "a crash), the stale archive of a return that was "
                "never purged remains — a faithful snapshot of live "
                "evidence (harmless), and the retry's "
                "never-overwritten refusal names the recovery: "
                "remove the stale file, re-run (the safe direction "
                "is deliberate — an archive without a purge beats a "
                "purge without an archive)."
            ),
        )
        parser.add_argument("--as-user", type=str, default="")
        parser.add_argument(
            "--commit",
            action="store_true",
            help="the explicit write flag (the default is the dry run)",
        )

    def _resolve_user(self, ident: str) -> Any:
        from apps.core.models import AppUser

        if not ident:
            raise CommandError(
                "--as-user is required for every committed action — "
                "the audit row records WHO purged/held (the email "
                "or the UUID)."
            )
        user = AppUser.objects.filter(email=ident).first() or (
            AppUser.objects.filter(id=ident).first()
            if len(ident) >= 32
            else None
        )
        if user is None:
            raise CommandError(
                f"the operator identity {ident!r} does not resolve "
                "to an app_user — the audit row records a real actor."
            )
        return user

    def handle(self, **options: Any) -> None:
        from apps.core.services import retention_service

        if options["list"]:
            rows = retention_service.purge_eligible_returns()
            self.stdout.write(
                f"{len(rows)} purge-eligible return(s): past the "
                "five-year floor, not on legal hold"
            )
            for row in rows:
                self.stdout.write(json.dumps(row))
            return

        if not options["return"]:
            raise CommandError(
                "--purge/--hold needs --return <uuid> — the purge "
                "acts one return at a time, never a bulk sweep."
            )
        from common.exceptions import LedgerSGException

        if options["purge"]:
            if options["commit"]:
                if not options["archive_dir"]:
                    raise CommandError(
                        "--archive-dir is REQUIRED for --purge "
                        "--commit — the export-before-purge guarantee "
                        "is structural: the evidence is serialized "
                        "to return_<id>.json in the named directory "
                        "before the delete (no archive, no purge)."
                    )
                user = self._resolve_user(options["as_user"])
                try:
                    retention_service.purge_return(
                        options["return"],
                        as_user=user,
                        archive_dir=options["archive_dir"],
                    )
                except LedgerSGException as exc:
                    # the service's own typed refusals carry the
                    # operator's precise reason; anything else is a
                    # crash, never a muffled row
                    raise CommandError(str(exc)) from exc
                self.stdout.write(
                    self.style.SUCCESS(
                        f"RETENTION_PURGE_APPLIED: the return "
                        f"{options['return']} is purged (the archive "
                        "landed in "
                        f"{options['archive_dir']}/return_"
                        f"{options['return']}.json; the CRITICAL "
                        "audit row carries the path + the SHA-256 "
                        "digest)"
                    )
                )
                return
            self.stdout.write(
                f"DRY RUN: the purge of {options['return']} would "
                "run the checks (the floor, the hold, the status), "
                "write the archive to the --archive-dir, the "
                "children-first delete and the CRITICAL audit row "
                "— pass --commit to apply."
            )
            return

        # --hold
        held = not options["release"]
        if options["commit"]:
            user = self._resolve_user(options["as_user"])
            try:
                ret = retention_service.set_legal_hold(
                    options["return"], as_user=user, held=held
                )
            except LedgerSGException as exc:
                raise CommandError(str(exc)) from exc
            self.stdout.write(
                self.style.SUCCESS(
                    f"RETENTION_LEGAL_HOLD_"
                    f"{'SET' if held else 'RELEASED'}: the return "
                    f"{ret.id} ({ret.period_start}..{ret.period_end}) "
                    "— the CRITICAL audit row landed"
                )
            )
            return
        self.stdout.write(
            f"DRY RUN: the legal hold of {options['return']} would "
            f"be {'SET' if held else 'RELEASED'} (the CRITICAL audit "
            "row lands on the commit) — pass --commit to apply."
        )
