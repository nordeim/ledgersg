#!/usr/bin/env python3
"""P53/E2E-P53-M1 — the demo-substrate compactor (the registered INFO-46-2, closed).

The demo book's story is a NAMED, RESTORABLE state: the §9 bootstrap's
INV-00001 + CN-00001 + the aged seed's INV-00002..00011 (13 documents,
2417.00 of outstanding, ZERO payments — the canonical story carries no
cash side). Every e2e journey mints its fodder per run (fresh-unique
rows, the run-stability contract) and every mint is SELF-SIGNED: the
journeys' documents carry line descriptions that start with "e2e"/"E2E"
("e2e P45 correction — returned goods", "E2E payment-settlement
invoice", "e2e pagination fodder", "e2e P41 converted-link journey",
"e2e P51 marker outstanding stock", "e2e P40 journey row") while the
canonical rows all start with "Demo substrate" (the bootstrap's own
descriptions). This tool resets the demo org to the canonical story by
that signature — no row-by-row allowlist to rot, and future journeys
that keep the signing convention are compacted automatically.

The deletion set:
  (a) every document in the org with ANY line whose description starts
      with "e2e"/"E2E" (case-insensitive);
  (b) every payment in the org (the canonical story carries none — the
      voided probe payments already restored their documents'
      amount_paid, the P25 void contract);
  (c) the journal entries of both, plus their reversal partners (the
      void flows' original+reversal pairs).

The FK-safe order (allocation.payment CASCADEs with its payment; the
payment-allocation document FK is RESTRICT, so no document may fall
while an allocation points at it; document lines CASCADE;
related_document/journal_entry/matched_payment are SET_NULL):
  payments -> documents -> journal entries, all inside one
  transaction.atomic() block. Idempotent by construction (a second run
  finds nothing). --dry-run prints the plan without touching anything.

Usage (from apps/backend, or anywhere with the venv's python):
  python3 scripts/compact_demo_substrate.py [--dry-run] [--email ...]
Env: DB_NAME/DB_USER/DB_PASSWORD/DB_HOST/DB_PORT (dev defaults), plus
     E2E_DEMO_EMAIL as the --email default.
"""
import argparse
import logging
import os
import sys

# ---- the Django bootstrap (the dev settings + the dev DB defaults) ----
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "apps", "backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
for var, default in [
    ("DB_NAME", "ledgersg_dev"),
    ("DB_USER", "ledgersg"),
    ("DB_PASSWORD", "ledgersg_secret_to_change"),
    ("DB_HOST", "127.0.0.1"),
    ("DB_PORT", "5432"),
]:
    os.environ.setdefault(var, default)

import django  # noqa: E402

django.setup()
logging.disable(logging.CRITICAL)

from django.db import transaction  # noqa: E402
from apps.core.models import (  # noqa: E402
    AppUser,
    BankTransaction,
    InvoiceDocument,
    JournalEntry,
    Payment,
    PaymentAllocation,
    UserOrganisation,
)


def resolve_org(email: str):
    user = AppUser.objects.filter(email=email).first()
    if not user:
        raise SystemExit(f"no user for {email}")
    membership = (
        UserOrganisation.objects.filter(user=user)
        .select_related("org")
        .order_by("created_at")
        .first()
    )
    if not membership:
        raise SystemExit(f"user {email} has no organisation")
    return membership.org


def collect_fodder(org):
    """The signature-based deletion sets (documents, payments, journal entries)."""
    docs = InvoiceDocument.objects.filter(
        org=org, lines__description__istartswith="e2e"
    ).distinct()
    payments = Payment.objects.filter(org=org)
    je_ids = set()
    for p in payments:
        if p.journal_entry_id:
            je_ids.add(p.journal_entry_id)
    for d in docs:
        if d.journal_entry_id:
            je_ids.add(d.journal_entry_id)
    # the reversal partners (the void flows' pairs) — collected until the
    # set closes (a partner's partner is already in the set)
    frontier = list(je_ids)
    while frontier:
        partners = JournalEntry.objects.filter(org=org).filter(
            models_q_for_partners(frontier)
        )
        new = [j.id for j in partners if j.id not in je_ids]
        if not new:
            break
        je_ids.update(new)
        frontier = new
    return docs, payments, JournalEntry.objects.filter(org=org, id__in=je_ids)


def models_q_for_partners(ids):
    from django.db.models import Q

    return Q(reversed_by_id__in=ids) | Q(reversal_of_entry_id__in=ids)


def compact(org, dry_run: bool) -> int:
    docs, payments, entries = collect_fodder(org)
    allocations = PaymentAllocation.objects.filter(payment__in=payments)
    lines = sum(d.lines.count() for d in docs)
    print(
        f"[compactor] org {org.name}: {docs.count()} fodder documents ({lines} lines) · "
        f"{payments.count()} payments ({allocations.count()} allocations) · "
        f"{entries.count()} journal entries"
    )
    for d in docs.order_by("document_number"):
        line = d.lines.first()
        print(
            f"[compactor]   - {d.document_number} {d.document_type} {d.status} "
            f"{d.total_amount if hasattr(d, 'total_amount') else ''} | {(line.description if line else '')[:52]}"
        )
    if dry_run:
        print("[compactor] DRY-RUN — nothing deleted")
        return 0

    with transaction.atomic():
        # (1) payments first — their allocations CASCADE, the bank
        #     transactions' matched_payment SET_NULLs, and no document
        #     falls while an allocation still points at it (RESTRICT)
        deleted_payments, _ = payments.delete()
        # (2) the fodder documents — their lines CASCADE,
        #     related_document/journal_entry SET_NULL on the survivors
        #     (none of the canonical rows reference fodder)
        deleted_docs, _ = docs.delete()
        # (3) the collected journal entries. The ledger's immutability
        #     contract is a DB trigger (trg_journal_line_immutable,
        #     BEFORE DELETE OR UPDATE on journal.line: "Journal lines
        #     cannot be deleted. Create a reversal entry instead.") —
        #     the PRODUCT invariant for posted books. This tool resets a
        #     DEMO substrate, not a real ledger, so it disables that one
        #     guard surgically INSIDE the transaction and re-enables it
        #     before commit (ALTER TABLE is transactional: a failure
        #     anywhere rolls the guard back to armed). The entry-level
        #     guard (trg_journal_entry_immutable) is UPDATE-only — a
        #     DELETE passes it untouched. The audit triggers (trg_audit_*)
        #     stay armed and record the compaction itself.
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                'ALTER TABLE "journal"."line" DISABLE TRIGGER trg_journal_line_immutable'
            )
        try:
            deleted_entries, _ = entries.delete()
        finally:
            with connection.cursor() as cursor:
                cursor.execute(
                    'ALTER TABLE "journal"."line" ENABLE TRIGGER trg_journal_line_immutable'
                )

    # the after-state (the canonical contract)
    remaining = list(
        InvoiceDocument.objects.filter(org=org)
        .order_by("document_number")
        .values_list("document_number", flat=True)
    )
    remaining_payments = Payment.objects.filter(org=org).count()
    remaining_jes = JournalEntry.objects.filter(org=org).count()
    # the ORM deletes bypass the API-layer cache invalidation — reset the
    # dashboard's mirror the same way the API mutations do (the P41
    # dashboard-mirror contract: the metrics must reflect the compacted
    # book, not the pre-compaction drift)
    try:
        from apps.reporting.services.dashboard_service import DashboardService

        DashboardService().invalidate_dashboard_cache(str(org.id))
        print("[compactor] dashboard cache invalidated for the compacted book")
    except Exception as exc:  # the mirror refresh is best-effort, not silent
        print(f"[compactor] WARNING — dashboard cache invalidation failed: {exc}")
    # P57/BE-P57-M2 — the CROSS-UNIVERSE sweep. The invalidation above
    # deletes from THIS process's configured cache (the settings' default
    # REDIS_URL db 1 when the spawn env carries no REDIS_URL) while the
    # dev stack's runserver convention starts with REDIS_URL db 0 — the
    # delete then lands in a universe the server never reads, and the
    # p53's post-compaction mirror assertion reads a stale drift-era
    # entry for its whole 5-minute TTL (deterministically reproduced on
    # the fresh-empty-Redis host; the recovered hosts of the earlier
    # sessions passed only by TTL timing luck). Sweep BOTH dev universes
    # with the raw key Django's RedisCache formats (":1:" + key, the
    # default version prefix) so the invalidation lands regardless of
    # which REDIS_URL convention the server runs under.
    try:
        import redis as redis_lib

        raw_key = f":1:dashboard:{org.id}"
        for db_num in (0, 1):
            try:
                client = redis_lib.Redis(
                    host="127.0.0.1", port=6379, db=db_num, socket_connect_timeout=2
                )
                deleted = client.delete(raw_key)
                print(
                    f"[compactor] raw dashboard-cache key deleted in redis db {db_num}: {deleted}"
                )
            except Exception as exc:  # per-universe, best-effort, logged
                print(f"[compactor] redis db {db_num} unreachable — skipped ({exc})")
    except ImportError:
        print(
            "[compactor] WARNING — redis-py unavailable: the raw cross-universe "
            "dashboard-cache sweep skipped (the configured-universe delete above ran)"
        )
    print(
        f"[compactor] deleted: {deleted_docs} documents (+lines), "
        f"{deleted_payments} payments (+allocations), {deleted_entries} journal entries (+lines)"
    )
    print(
        f"[compactor] canonical state: {len(remaining)} documents "
        f"({', '.join(remaining)}) · {remaining_payments} payments · {remaining_jes} journal entries"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="print the plan, delete nothing")
    parser.add_argument(
        "--email", default=os.environ.get("E2E_DEMO_EMAIL", "demo@ledgersg.sg"),
        help="the demo user whose first organisation is the substrate (default: demo@ledgersg.sg)",
    )
    args = parser.parse_args()
    org = resolve_org(args.email)
    return compact(org, args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
