"""P197 — the generic email-outbox drain command (the P185
``mfa_reseal_devices`` shape: dry-run by default, ``--commit`` to
write, bounded, observable).

The command is the outbox's recovery + retry surface:

- **the crash recovery** — a crashed worker's unstamped lease expires
  after 15 minutes and this pass re-claims it (the P186 doctrine);
- **the bounded retry** — a row under the ``RETRY_CAP`` (3) re-enters
  the claim; the terminal FAILED never re-enters;
- **the RLS-respecting drain** — the §17b policy scopes the claim to
  the caller's namespace: the auth-namespace rows (org_id NULL — the
  verification/reset/breach kinds) answer the NULL-GUC pass, and the
  org-scoped rows (invitation/filing-reminder/invoice) answer the
  per-org windows (the reminder sweep's own
  ``core.list_organisation_ids(FALSE)`` + ``tenant_context`` shape —
  a bare NULL-GUC worker sees ZERO org rows under the SELECT policy);
- **the INVOICE exemption** — the invoice kind never enters the
  generic claim (the PDF attachment is task-owned; the row is the
  evidence, never the generic transport's payload).

Exit code: non-zero when the pass ended with terminal failures (the
operator's surfaced signal — the P185 fail-closed accounting).
"""

from __future__ import annotations

import sys
from typing import Any

from django.core.management.base import BaseCommand
from django.db import connection

from apps.core.services.email_outbox_service import dispatch_pending


class Command(BaseCommand):
    help = (
        "Drain the generic email outbox (P197, the standing register's "
        "dispatcher row): claim + send the PENDING rows, re-claim expired "
        "crashed-worker leases, and surface the terminal FAILED. Dry-run by "
        "default — pass --commit to write. The pass covers the "
        "auth-namespace rows AND every org's window (the RLS-respecting "
        "drain)."
    )

    def add_arguments(self, parser: Any) -> None:
        parser.add_argument(
            "--commit",
            action="store_true",
            help="dispatch the claimed rows (the default is the dry-run report)",
        )
        parser.add_argument(
            "--batch-size",
            type=int,
            default=100,
            help="rows per claim pass (default 100)",
        )

    def _pending_count(self) -> int:
        from apps.core.models import EmailOutbox

        return EmailOutbox.objects.filter(
            status=EmailOutbox.STATUS_PENDING
        ).count()

    def handle(self, *args: Any, **options: Any) -> None:
        commit = bool(options["commit"])
        batch = int(options["batch_size"])
        pending_before = self._pending_count()

        if not commit:
            self.stdout.write(
                f"[email-outbox] dry-run: {pending_before} PENDING row(s) "
                "in this namespace set — pass --commit to dispatch"
            )
            return

        totals: dict[str, int] = {}
        passes: list[tuple[str, dict[str, int]]] = []

        # pass 1: the auth-namespace rows (org_id NULL — the NULL GUC)
        counts = dispatch_pending(batch)
        passes.append(("auth-namespace", counts))

        # pass 2: every org's window (the reminder sweep's own shape —
        # the NULL-GUC worker sees ZERO org rows under the SELECT policy)
        from common.tenant_context import tenant_context

        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM core.list_organisation_ids(FALSE)")
            org_ids = [row[0] for row in cursor.fetchall()]
        for org_id in org_ids:
            with tenant_context(str(org_id)):
                org_counts = dispatch_pending(batch)
            if org_counts["claimed"]:
                passes.append((f"org {org_id}", org_counts))

        for _, counts in passes:
            for key, value in counts.items():
                totals[key] = totals.get(key, 0) + value

        self.stdout.write(
            f"[email-outbox] commit: {len(passes)} pass(es) over "
            f"{len(org_ids) + 1} namespace(s): {totals.get('claimed', 0)} "
            f"claimed, {totals.get('sent', 0)} sent, "
            f"{totals.get('failed', 0)} failed-retry, "
            f"{totals.get('terminal', 0)} terminal-FAILED"
        )

        if totals.get("terminal", 0):
            self.stderr.write(
                "[email-outbox] terminal FAILED rows surfaced — inspect "
                "core.email_outbox.last_error and re-queue or dismiss"
            )
            sys.exit(1)
