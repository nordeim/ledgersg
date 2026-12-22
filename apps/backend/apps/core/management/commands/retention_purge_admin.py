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
  the floor, the hold, the status; the two-phase ARCHIVE — P287,
  the export-before-purge guarantee made durable: the evidence is
  serialized from the live rows and STAGED to a unique
  ``return_<id>.json.<uuid>.staging`` sibling (fsynced, file +
  directory) BEFORE the delete transaction; the commit-time
  re-checks — the return row locked FOR UPDATE, the floor/hold/
  status and the child snapshot re-verified inside the delete
  transaction; the post-commit publish — the atomic never-
  overwrite link to ``return_<id>.json``); the children-first
  ordered delete; the CRITICAL audit row on every committed
  action (the archive path + the SHA-256 digest ride it — the
  manifest);
- ``--verify [--archive-dir <dir>]`` — the reconciliation
  protocol: every ``RETENTION_PURGE_APPLIED`` audit row vs the
  archive filesystem. An interrupted publish (a committed purge
  whose final file never landed) is COMPLETED from the surviving
  staging file — the resumable arm. A missing archive with no
  staging survivor, a digest mismatch (tamper/corruption), or a
  malformed manifest row is a nonzero CRITICAL. Orphan final
  files (no audit row) and leftover staging debris are NAMED for
  the operator — this protocol NEVER deletes anything;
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
import uuid
from argparse import ArgumentTypeError
from typing import TYPE_CHECKING, Any

from django.core.management.base import BaseCommand, CommandError

if TYPE_CHECKING:
    from argparse import ArgumentParser


def _uuid_arg(raw: str) -> str:
    """P288/A6 (SA-L1): --return parses as a UUID at the argparse
    boundary — a malformed value is the typed CommandError, never a
    Django UUIDField traceback deep in the service (and never a
    filesystem probe on an unvalidated string). The empty string is
    the "not provided" sentinel (argparse applies type= to the
    default too — call_command's parse path)."""
    if not raw:
        return raw
    try:
        return str(uuid.UUID(raw))
    except (ValueError, TypeError, AttributeError):
        raise ArgumentTypeError(
            f"{raw!r} is not a UUID — the purge/hold acts on ids, "
            "never on guesses"
        ) from None


# P288/A7: the in-flight grace window lives in the service
# (retention_service._STAGING_IN_FLIGHT_GRACE_SECONDS — one
# definition; the print below reads it from the imported module)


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
        group.add_argument(
            "--verify",
            action="store_true",
            help=(
                "the reconciliation protocol: every committed purge's "
                "audit row (the manifest) vs the archive filesystem — "
                "an interrupted publish is completed from the staging "
                "file, a missing/tampered archive is a nonzero CRITICAL, "
                "orphans and debris are named (never deleted). NOTE: "
                "--verify COMPLETES interrupted publishes and lands "
                "CRITICAL audit rows — a MUTATING reconciliation, "
                "never a read-only walk (it never deletes evidence — "
                "orphans and debris are only named; a staging sibling "
                "is reclaimed only after its publish is audited)"
            ),
        )
        parser.add_argument(
            "--return",
            type=_uuid_arg,
            default="",
            help="the return's UUID (parsed at the boundary)",
        )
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
                "--commit; optional for --verify, where it scopes the "
                "orphan/debris filesystem scan): the export-before-"
                "purge guarantee — the evidence (the return + every "
                "FK child: the coverage, the allocations, the retained "
                "assets, the reminder deliveries) is serialized and "
                "durably STAGED (fsynced) before the delete, then "
                "atomically published to return_<id>.json after the "
                "commit; no archive, no purge. RECOVERY NOTE (the "
                "P287 two-phase doctrine): a purge that fails or rolls "
                "back NEVER leaves the final name behind — at most a "
                "staging sibling (which never blocks a retry); a "
                "committed purge whose publish was interrupted is "
                "completed by --verify from the staging file. An "
                "archive without a purge beats a purge without an "
                "archive — and neither state is ever reconciled by "
                "deleting evidence."
            ),
        )
        parser.add_argument(
            "--as-user",
            type=str,
            default="",
            help="the operator identity (the email or the UUID) — "
            "required for every committed action",
        )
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
        user = AppUser.objects.filter(email=ident).first()
        # P288/A6 (SA-L1): the UUID arm VALIDATES before the id
        # filter — a ≥32-char non-UUID would otherwise surface as an
        # untyped UUIDField traceback instead of the typed refusal
        if user is None and len(ident) >= 32:
            try:
                uid = uuid.UUID(ident)
            except (ValueError, TypeError, AttributeError):
                uid = None
            if uid is not None:
                user = AppUser.objects.filter(id=uid).first()
        if user is None:
            raise CommandError(
                f"the operator identity {ident!r} does not resolve "
                "to an app_user — the audit row records a real actor."
            )
        return user

    def handle(self, **options: Any) -> None:
        from apps.core.services import retention_service

        if options["verify"]:
            from common.exceptions import LedgerSGException

            try:
                report = retention_service.verify_archives(
                    options["archive_dir"]
                )
            except LedgerSGException as exc:
                # P288/A3: the typed refusals (a nonexistent scan
                # dir) surface as the operator's CommandError
                raise CommandError(str(exc)) from exc
            for return_id in report["recovered"]:
                self.stdout.write(
                    self.style.SUCCESS(
                        f"RECOVERED: the purge of {return_id} whose "
                        "publish was interrupted — the archive is "
                        "published from the surviving staging file "
                        "(the RETENTION_PURGE_RECOVERED audit row "
                        "landed)"
                    )
                )
            for path in report["mismatched"]:
                self.stdout.write(
                    self.style.ERROR(
                        f"MISMATCHED: {path} does not digest to its "
                        "audit row's SHA-256 (tamper, corruption, or a "
                        "squatted symlink — the evidence must BE at "
                        "the named path, never reachable through a "
                        "link someone else owns)"
                    )
                )
            for path in report["missing"]:
                self.stdout.write(
                    self.style.ERROR(
                        f"MISSING: {path} — a committed purge whose "
                        "evidence is gone (no staging survivor)"
                    )
                )
            for row_id in report["malformed"]:
                self.stdout.write(
                    self.style.ERROR(
                        f"MALFORMED: audit row {row_id} carries no "
                        "absolute archive_path/archive_sha256 pair"
                    )
                )
            for target in report["errors"]:
                self.stdout.write(
                    self.style.ERROR(
                        f"UNVERIFIABLE: {target} — the row could not "
                        "be reconciled (a filesystem failure or an "
                        "unauditable recovery); re-run after the "
                        "obstruction clears"
                    )
                )
            for name in report["orphans"]:
                self.stdout.write(
                    self.style.WARNING(
                        f"ORPHAN: {name} has no RETENTION_PURGE_APPLIED "
                        "row (the pre-P287 rolled-back-purge debris "
                        "class) — named, never deleted; reconcile by "
                        "hand"
                    )
                )
            for name in report["in_flight"]:
                self.stdout.write(
                    self.style.NOTICE(
                        f"IN-FLIGHT: {name} is inside the "
                        f"{retention_service._STAGING_IN_FLIGHT_GRACE_SECONDS // 60}"
                        "-minute grace window — a purge may be RUNNING "
                        "(its Phase 1 evidence is this file; the age "
                        "may be UNREADABLE — the conservative bin); do "
                        "NOT reclaim it — re-run --verify after the "
                        "window if the row persists"
                    )
                )
            for name in report["debris"]:
                self.stdout.write(
                    self.style.WARNING(
                        f"DEBRIS: {name} is a leftover staging file "
                        "no manifest row needs and older than the "
                        "grace window — named, never deleted; "
                        "reclaim by hand"
                    )
                )
            # P294/C4: direct access — the key is unconditional
            # (verify_archives always sets it; the P292-era defensive
            # .get was the file's lone holdout against the sibling
            # arms' direct reads)
            for name in report["survivors"]:
                self.stdout.write(
                    self.style.NOTICE(
                        f"SURVIVOR: {name} is a verdict's kept "
                        "evidence (an arm abstained, or the "
                        "mismatched/errors verdict's own evidence "
                        "copy) — do NOT reclaim; re-run --verify "
                        "after the named error clears or the final "
                        "name is reconciled (the anchor-less shape "
                        "needs the manifest row's own hand-link — "
                        "re-running alone never clears it)"
                    )
                )
            self.stdout.write(
                f"{len(report['ok'])} ok · "
                f"{len(report['recovered'])} recovered · "
                f"{len(report['missing'])} missing · "
                f"{len(report['mismatched'])} mismatched · "
                f"{len(report['malformed'])} malformed · "
                f"{len(report['errors'])} unverifiable · "
                f"{len(report['orphans'])} orphans · "
                f"{len(report['in_flight'])} in-flight · "
                f"{len(report['survivors'])} survivors · "
                f"{len(report['debris'])} staging debris"
            )
            if (
                report["missing"]
                or report["mismatched"]
                or report["malformed"]
                or report["errors"]
            ):
                named = [
                    *[f"missing: {p}" for p in report["missing"]],
                    *[f"mismatched: {p}" for p in report["mismatched"]],
                    # P288/A8 (SA-Ia): the malformed row IDS join the
                    # exit message — a script parsing only the
                    # exception text sees every affected row
                    *[
                        f"malformed: audit row {rid}"
                        for rid in report["malformed"]
                    ],
                    *[f"unverifiable: {p}" for p in report["errors"]],
                ]
                raise CommandError(
                    "RETENTION-PURGE-VERIFY: "
                    f"{len(report['missing'])} missing · "
                    f"{len(report['mismatched'])} mismatched · "
                    f"{len(report['malformed'])} malformed · "
                    f"{len(report['errors'])} unverifiable — the audit "
                    "trail and the archive volume disagree; affected:\n"
                    + "\n".join(f"  {row}" for row in named)
                )
            return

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
            # P289/B2 (L-4) + P290/D2 (F-3) + P291/E3 (F-5): the
            # dry run is a FAITHFUL REHEARSAL of the commit's own
            # refusal classes — the id parse, the eligibility floor,
            # and (with --archive-dir given) the SHARED
            # _preflight_paths destination checks run read-only; a
            # green dry run WITH --archive-dir means the commit's
            # pre-flight would pass too. Without --archive-dir the
            # dry run stays green for the dir class (the id parse
            # and the eligibility floor still refuse — the
            # rehearsal's own honesty) but DISCLOSES the commit's
            # own refusal below. The operator identity stays the
            # commit's own gate (the dry run writes no audit row —
            # the p282 contract)
            try:
                would_land = retention_service.preview_purge(
                    options["return"],
                    archive_dir=options["archive_dir"] or "",
                )
            except LedgerSGException as exc:
                raise CommandError(str(exc)) from exc
            if would_land is not None:
                self.stdout.write(
                    f"DRY RUN: the archive would land at "
                    f"{would_land}"
                )
            else:
                self.stdout.write(
                    self.style.NOTICE(
                        "DRY RUN: the commit will refuse without "
                        "--archive-dir (the command's own "
                        "--archive-dir gate fires first; the "
                        "service's RETENTION-PURGE-ARCHIVE is the "
                        "layer beneath — the export-before-purge "
                        "guarantee is structural: no archive, no "
                        "purge)"
                    )
                )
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
