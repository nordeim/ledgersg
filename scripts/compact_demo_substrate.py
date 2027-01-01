#!/usr/bin/env python3
"""P53/E2E-P53-M1 — the demo-substrate compactor (the registered INFO-46-2, closed).

The demo book's story is a NAMED, RESTORABLE state: the §9 bootstrap's
INV-00001 + CN-00001 + the aged seed's INV-00002..00011 (12 documents,
1635.00 raw / 1417.00 netted outstanding, ZERO payments — the canonical
story carries no cash side). Every e2e journey mints its fodder per run
(fresh-unique rows, the run-stability contract) and every mint is
SELF-SIGNED: the journeys' documents carry line descriptions that start
with "e2e"/"E2E" ("e2e P45 correction — returned goods", "E2E
payment-settlement invoice", "e2e pagination fodder", "e2e P41
converted-link journey", "e2e P51 marker outstanding stock", "e2e P40
journey row") while the canonical rows all start with "Demo substrate"
(the bootstrap's own descriptions). This tool resets the demo org to the
canonical story by that signature — no row-by-row allowlist to rot, and
future journeys that keep the signing convention are compacted
automatically.

The deletion set:
  (a) every document in the org with ANY line whose description starts
      with "e2e"/"E2E" (case-insensitive);
  (b) every payment in the org (the canonical story carries none — the
      voided probe payments already restored their documents'
      amount_paid, the P25 void contract; P58/BE-P58-H2: a payment
      that was NOT voided but allocated against a SURVIVING canonical
      document gets its amount_paid/status recomputed after the delete,
      exactly as PaymentService.void does);
  (c) the journal entries of both, plus their reversal partners (the
      void flows' original+reversal pairs). P58/BE-P58-C3: the closure
      now FOLLOWS the pointer — a collected original's reversal lives
      at original.reversed_by (JournalService.create_reversal sets only
      that side; reversal_of_entry is never populated) — and the delete
      runs in TWO PHASES because of chk_reversal_consistency (an entry
      with is_reversed=true must keep its reversed_by): the Django
      collector's SET_NULL phase runs BEFORE the delete phase of the
      same batch, so a single batch containing both sides of a pair
      would null the source's reversed_by mid-flight and violate the
      check. Phase 1 deletes the sources (is_reversed=true) while their
      partners still stand; phase 2 deletes the rest.

The FK-safe order (allocation.payment CASCADEs with its payment; the
payment-allocation document FK is RESTRICT, so no document may fall
while an allocation points at it; document lines CASCADE;
related_document/journal_entry/matched_payment are SET_NULL):
  payments -> documents -> journal entries (two phases), all inside one
  transaction.atomic() block. Idempotent by construction (a second run
  finds nothing). --dry-run prints the plan without touching anything.

Usage (from apps/backend, or anywhere with the venv's python):
  python3 scripts/compact_demo_substrate.py [--dry-run] [--email ...]
Env: DB_NAME/DB_USER/DB_PASSWORD/DB_HOST/DB_PORT (dev defaults), plus
     E2E_DEMO_EMAIL as the --email default.
"""
import argparse
import contextlib
import logging
import os
import re
import sys
from datetime import date
from typing import NamedTuple

# ---- the Django bootstrap (the dev settings + the dev DB defaults) ----
sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "apps", "backend")
)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
# P307/PR-4 FIX-5: the DB_* setdefault block is deleted — the
# development settings resolve the DB_* family through decouple
# exactly as the live app does (.env first-class; a genuinely
# exported OS env var still wins). The docstring's Env: lines stay
# as the override documentation.

import django  # noqa: E402

django.setup()
logging.disable(logging.CRITICAL)

from apps.core.models import (  # noqa: E402
    AppUser,
    BankTransaction,
    Contact,
    GSTReturn,
    InvoiceDocument,
    JournalEntry,
    Payment,
    PaymentAllocation,
    UserOrganisation,
)
from django.db import transaction  # noqa: E402


def resolve_org(email: str):
    """P58/BE-P58-M3: ONE org-resolution convention, shared with
    reset_substrate.py — default-membership-first, matching the API's
    my_organisations ordering, so the compactor and the reset gate can
    never disagree about which org is 'the demo org'.
    P342: the member list has kept deactivated orgs OFF itself since
    P263 — the resolution now filters ``is_active`` too, so a demo
    user whose DEFAULT membership points at a soft-deleted probe org
    (the pre-P341 harness-cleanup damage) still resolves the live book
    instead of compacting a dead one."""
    user = AppUser.objects.filter(email=email).first()
    if not user:
        raise SystemExit(f"no user for {email}")
    membership = (
        UserOrganisation.objects.filter(user=user, org__is_active=True)
        .select_related("org")
        .order_by("-is_default", "org__name")
        .first()
    )
    if not membership:
        raise SystemExit(f"user {email} has no organisation")
    return membership.org


def collect_fodder(org):
    """The signature-based deletion sets (documents, payments, bank
    transactions, non-canonical bank accounts, journal entries)."""
    docs = InvoiceDocument.objects.filter(
        org=org, lines__description__istartswith="e2e"
    ).distinct()
    payments = Payment.objects.filter(org=org)
    # P74/E2E-P74-M2: the imported statements join the collection. The
    # canonical story carries no cash side, and the statement-import e2e
    # spec mints a row per run — pre-P74 the compactor never collected
    # banking.bank_transaction, so every imported statement survived the
    # reset while the gate printed RESET OK (the truthful-empty
    # transactions surface never came back; the session-168 capture run
    # caught it waiting on transactions-empty after a RESET OK). ALL the
    # org's imported statements go — the canonical book is the product
    # decision the P53 compaction already made for payments (the demo
    # book's cash side is e2e-minted, never canonical).
    bank_txns = BankTransaction.objects.filter(org=org)
    # P75/TOOLING-P75-M2: the NON-canonical bank accounts join the
    # collection. The canonical story carries exactly ONE — the
    # bootstrap-minted "Demo Operating" on the 1100 GL (the P75 fix: the
    # p47/p48 probes' bank-account dependency, previously satisfied only
    # by un-reset e2e mints, is now DOCUMENTED CANONICAL STATE). Every
    # other account in the demo org is a stray mint (the banking e2e
    # spec's per-run "E2E Operating <runId>", the P44-era "E2E-P44-BANK",
    # any manual test account) — pre-P75 they accumulated forever (the
    # P74-registered gap, executed live: strays survived every RESET OK).
    # The FK order is the collector's own: payments fall first in the
    # delete phase (their bank_account RESTRICT), then the accounts.
    from apps.core.models import BankAccount

    canonical_bank_accounts = BankAccount.objects.filter(
        org=org, account_name="Demo Operating"
    )
    stray_bank_accounts = BankAccount.objects.filter(org=org).exclude(
        id__in=canonical_bank_accounts.values("id")
    )
    # P76/TOOLING-P76-M2: the STRAY CONTACTS join the collection. The
    # demo org's canonical contact set is the bootstrap's "Demo Trading
    # Pte Ltd" plus the e2e journeys' three documented marker contacts
    # ("E2E Picked Customer" [p10's picker helper], "E2E-P41-CONVERTED"
    # [quotes], "E2E-P45-ORIGINAL" [credit notes] — each find-or-create,
    # idempotent across runs). Every OTHER "E2E"-prefixed contact is a
    # stray mint (a deleted spec's marker, a manual test row — verified
    # live: a stray "E2E-STRAY" survived every RESET OK uncounted; the
    # pre-P76 compactor never touched invoicing.contact). The RESTRICT
    # web is respected: InvoiceDocument.contact and Payment.contact are
    # both RESTRICT, so ONLY contacts no document or payment references
    # are collectable — the marker contacts keep their rows while the
    # journeys' fodder docs still reference them (the p10 picker's
    # "E2E Picked Customer" and the void "E2E-P45-ORIGINAL" references
    # fall with the docs in this same atomic block, freeing later runs
    # to collect them when nothing references them). The name-prefix
    # signature discipline is the same as the fodder docs': only
    # "E2E"-prefixed rows are collectable, never a real book's contacts.
    canonical_contacts = Contact.objects.filter(
        org=org,
        name__in=[
            "Demo Trading Pte Ltd",
            "E2E Picked Customer",
            "E2E-P41-CONVERTED",
            "E2E-P45-ORIGINAL",
        ],
    )
    stray_contacts = Contact.objects.filter(org=org, name__istartswith="E2E").exclude(
        id__in=canonical_contacts.values("id")
    )
    # P342: the anonymisation journey's OUTPUT. The PDPA spec's probe
    # contacts are E2E-prefixed (collected above), but the erasure
    # journey renames its subject to "Anonymised <hash>" — an
    # irreversible, service-minted name no spec can prefix. In the
    # DEMO book an Anonymised row can only be that journey's residue
    # (a production book is not this tool's concern), so the net
    # catches it here.
    stray_contacts = stray_contacts | Contact.objects.filter(
        org=org, name__istartswith="Anonymised"
    )
    je_ids = set()
    for p in payments:
        if p.journal_entry_id:
            je_ids.add(p.journal_entry_id)
    for d in docs:
        if d.journal_entry_id:
            je_ids.add(d.journal_entry_id)
    # the reversal partners (the void flows' pairs) — collected until the
    # set closes (a partner's partner is already in the set).
    # P58/BE-P58-C3: the closure now FOLLOWS the pointer. The old query
    # was Q(reversed_by_id__in=ids) | Q(reversal_of_entry_id__in=ids) —
    # the first arm finds originals whose reversal is in the set, and the
    # second arm is DEAD (reversal_of_entry is never populated anywhere;
    # JournalService.create_reversal sets only original.reversed_by). The
    # reversal of a collected ORIGINAL lives at original.reversed_by —
    # query it directly (the ids__in subquery), so the partner is found
    # in the direction that actually occurs.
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
    # P342: the GST-return residue. Every e2e run mints returns (the
    # P108/P109 quiet months, the P150 throwaway, the harness legs) and
    # the next run's create for the same month answers the calm no-op
    # ("Created 0 return periods") — the residue class that made the
    # SECOND run against a book fail while the first passed. The
    # canonical set is exactly the bootstrap's step-5 F5: the fixed
    # 2026-01-01 MONTHLY row (bootstrap_demo_substrate_session40.sh).
    stray_returns = GSTReturn.objects.filter(org=org).exclude(
        period_start=date(2026, 1, 1)
    )
    return (
        docs,
        payments,
        bank_txns,
        stray_bank_accounts,
        stray_contacts,
        JournalEntry.objects.filter(org=org, id__in=je_ids),
        stray_returns,
    )


def models_q_for_partners(ids):
    from django.db.models import Q

    return (
        # the C3 fix: the reversal OF a collected original (the direction
        # create_reversal actually populates — reversed_by on the source)
        Q(
            id__in=JournalEntry.objects.filter(id__in=ids)
            .exclude(reversed_by=None)
            .values("reversed_by_id")
        )
        # the original whose reversal is collected (kept from the old closure)
        | Q(reversed_by_id__in=ids)
        # the never-populated arm, kept for forward compatibility with any
        # future writer that sets reversal_of_entry
        | Q(reversal_of_entry_id__in=ids)
    )


def compact(org, dry_run: bool) -> int:
    docs, payments, bank_txns, stray_bank_accounts, stray_contacts, entries, stray_returns = (
        collect_fodder(org)
    )
    allocations = PaymentAllocation.objects.filter(payment__in=payments)
    lines = sum(d.lines.count() for d in docs)
    print(
        f"[compactor] org {org.name}: {docs.count()} fodder documents ({lines} lines) · "
        f"{payments.count()} payments ({allocations.count()} allocations) · "
        f"{bank_txns.count()} bank transactions · "
        f"{stray_bank_accounts.count()} stray bank accounts · "
        f"{stray_contacts.count()} stray contacts · "
        f"{entries.count()} journal entries · "
        f"{stray_returns.count()} stray GST returns"
    )
    for d in docs.order_by("document_number"):
        line = d.lines.first()
        print(
            f"[compactor]   - {d.document_number} {d.document_type} {d.status} "
            f"{d.total_incl} | {(line.description if line else '')[:52]}"
        )
    if dry_run:
        print("[compactor] DRY-RUN — nothing deleted")
        return 0

    # P58/BE-P58-H2: the SURVIVORS of the payment delete — documents the
    # doomed allocations point at that are NOT themselves fodder. Their
    # amount_paid/status must be recomputed after the delete (the ORM
    # cascade bypasses PaymentService.void's restoration arithmetic; a
    # canonical INV allocated by a non-voided e2e payment would stay
    # PARTIALLY_PAID with a stale amount_paid, and the dashboard's
    # netted outstanding would silently drift below 1417.00).
    fodder_doc_ids = set(docs.values_list("id", flat=True))
    affected_survivors = [
        doc_id
        for doc_id in allocations.values_list("document_id", flat=True)
        if doc_id and doc_id not in fodder_doc_ids
    ]

    with transaction.atomic():
        # (0) bank transactions FIRST (P74/E2E-P74-M2) — their
        #     matched_payment FK is ON DELETE SET NULL, so deleting them
        #     before the payments also spares the payment delete the
        #     SET_NULL rewrite; deleting payments first would work too
        #     (the FK nulls out either way), but this order keeps the
        #     cash-side reset in one place.
        deleted_bank_txns, _ = bank_txns.delete()
        # (1) payments — their allocations CASCADE, and no document
        #     falls while an allocation still points at it (RESTRICT)
        deleted_payments, _ = payments.delete()
        # (1b) the STRAY bank accounts (P75/TOOLING-P75-M2) — AFTER the
        #     payments (their bank_account FK is RESTRICT; the payments
        #     are gone) and BEFORE anything that might touch the GL
        #     accounts (their gl_account FK is PROTECT but points at
        #     seeded CoA rows that are never collected). The canonical
        #     "Demo Operating" account is excluded by the collection.
        deleted_stray_accounts, _ = stray_bank_accounts.delete()
        # (2) the fodder documents — their lines CASCADE,
        #     related_document/journal_entry SET_NULL on the survivors
        #     (none of the canonical rows reference fodder)
        deleted_docs, _ = docs.delete()
        # (2b) the STRAY contacts (P76/TOOLING-P76-M2) — AFTER the docs
        #      and payments (their contact FKs are RESTRICT; the
        #      referencing rows are gone by now, so the stray set's own
        #      no-reference filter sees the post-delete world). The
        #      canonical contacts (the bootstrap's row + the three e2e
        #      markers) are excluded by the collection.
        deleted_stray_contacts, _ = stray_contacts.delete()
        # (2c) the CANONICAL PROFILE restore (P77/TOOLING-P77-M1). The
        #      bootstrap mints the canonical contact's documented
        #      "truthful profile" (P50/TOOLING-P50-M4+M5: uen 519234567K
        #      · gst_reg_number M9123456X · peppol_id 0195:519234567K ·
        #      email billing@demotrading.example.sg), and the p11 e2e
        #      helper UNCONDITIONALLY PATCHes its own round-trip vector
        #      over the same row on every run (uen T08LL1234A et al —
        #      the edit-dialog prefill surface under test; the spec's
        #      PATCH stays BY DESIGN). Pre-P77 the reset left p11's
        #      values standing on the canonical row while the gate
        #      asserted the NAME SET only — the "canonical world" claim
        #      was false in fact on the profile surface (verified live:
        #      RESET OK printed while the row carried T08LL1234A). The
        #      restore rides the P75 "Demo Operating" precedent: the
        #      bootstrap's mint IS the canonical state; the reset
        #      restores it. Idempotent: an already-canonical row is a
        #      no-op. The fields the bootstrap mints are restored to
        #      the bootstrap's own shape; phone + postal_code (still
        #      unminted) reset to the model's blank default. (The row
        #      resolves HERE, in compact()'s scope — the collection's
        #      canonical_contacts lives in collect_fodder.) P234: this
        #      comment's pre-P129 sentence (the address among the
        #      unminted) contradicted the P129 restore below it —
        #      re-aimed.
        canonical_row = Contact.objects.filter(
            org=org, name="Demo Trading Pte Ltd"
        ).first()
        if canonical_row is not None:
            restored_profile = {
                "uen": "519234567K",
                "gst_reg_number": "M9123456X",
                "peppol_id": "0195:519234567K",
                "email": "billing@demotrading.example.sg",
                "phone": "",
                # P129: the bootstrap's canonical shape now mints the
                # address (the full tax-invoice gate above S$1,000) —
                # the restore carries it; phone + postal_code stay the
                # model blank (still unminted).
                "address_line_1": "1 Raffles Place",
                "postal_code": "",
            }
            profile_drift = {
                f: getattr(canonical_row, f)
                for f, v in restored_profile.items()
                if getattr(canonical_row, f) != v
            }
            if profile_drift:
                for f, v in restored_profile.items():
                    setattr(canonical_row, f, v)
                canonical_row.save(update_fields=list(restored_profile))
                print(
                    f"[compactor] canonical profile restored "
                    f"(drifted fields: {sorted(profile_drift)})"
                )
        # (3) the collected journal entries, in TWO PHASES
        #     (P58/BE-P58-C3 — the GC's proven dance): phase 1 deletes
        #     the sources (is_reversed=true) while their partners still
        #     stand — the collector's updates then only null the
        #     partners' references (harmless); phase 2 deletes the rest.
        #     A single batch would null a source's reversed_by
        #     mid-flight and violate chk_reversal_consistency
        #     (non-deferrable).
        #
        #     The ledger's immutability contract is a DB trigger
        #     (trg_journal_line_immutable, BEFORE DELETE OR UPDATE on
        #     journal.line: "Journal lines cannot be deleted. Create a
        #     reversal entry instead.") — the PRODUCT invariant for
        #     posted books. This tool resets a DEMO substrate, not a
        #     real ledger, so it disables that one guard surgically
        #     INSIDE the transaction and re-enables it before commit
        #     (ALTER TABLE is transactional: a failure anywhere rolls
        #     the guard back to armed). P154 (this session's live find):
        #     the P119 §11e rung added the HEADER guard too
        #     (trg_journal_entry_no_delete → journal.prevent_entry_deletion
        #     — a direct DELETE at trigger depth 1 is refused; the
        #     document-cascade deletes still pass at depth ≥ 2). The
        #     STRAY-entry path (entries not attached to fodder
        #     documents — the p53 probe's marker journeys) deletes at
        #     depth 1 and needs the same surgical disable as the lines;
        #     past sessions never met the class (their fodder entries
        #     were document-attached). The UPDATE-only entry guard
        #     (trg_journal_entry_immutable) stays armed — a DELETE
        #     passes it untouched. The audit triggers (trg_audit_*)
        #     stay armed and record the compaction itself.
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                'ALTER TABLE "journal"."line" DISABLE TRIGGER trg_journal_line_immutable'
            )
            # P154: the §11e header guard joins the surgical disable —
            # the stray-entry delete fires it at depth 1 (the design
            # allows only FK cascades); the re-arm rides the same
            # transactional block below.
            cursor.execute(
                'ALTER TABLE "journal"."entry" DISABLE TRIGGER trg_journal_entry_no_delete'
            )
        try:
            _, phase1 = entries.filter(is_reversed=True).delete()
            _, phase2 = entries.delete()
            deleted_entries = phase1.get(
                "core.JournalEntry", 0
            ) + phase2.get("core.JournalEntry", 0)
            # P58/BE-P58-H2: restore the survivors' amount_paid/status —
            # the same arithmetic PaymentService.void runs (the P16/L2
            # status ladder, evidence-aware on the InvoiceNow branch)
            for doc in InvoiceDocument.objects.filter(id__in=affected_survivors):
                from django.db.models import Sum

                remaining = (
                    PaymentAllocation.objects.filter(document=doc).aggregate(
                        s=Sum("allocated_amount")
                    )["s"]
                    or 0
                )
                doc.amount_paid = remaining
                if remaining <= 0:
                    doc.status = "SENT" if doc.invoicenow_sent_at else "APPROVED"
                elif remaining < doc.total_incl:
                    doc.status = "PARTIALLY_PAID"
                else:
                    doc.status = "PAID"
                doc.save()
        finally:
            with connection.cursor() as cursor:
                cursor.execute(
                    'ALTER TABLE "journal"."line" ENABLE TRIGGER trg_journal_line_immutable'
                )
                cursor.execute(
                    'ALTER TABLE "journal"."entry" ENABLE TRIGGER trg_journal_entry_no_delete'
                )

        # (4) the stray GST returns (P342) — their PROTECT dependents
        #     FIRST (the GC's own lesson), then the returns themselves.
        # P344: this phase owns its own import — the journal phase's
        # local (line ~413) happened to be in scope until now, a
        # coupling nobody could see from either phase alone.
        #     P343's census: THREE PROTECT FKs into core.GSTReturn —
        #     InvoiceNowCoverageDocument, GSTSettlementAllocation and
        #     RetainedAsset (the F8 rows — the P342 block missed it).
        #     The settlement ledger is also append-only by a DB trigger
        #     (trg_settlement_allocation_append_only, P239 — DELETE
        #     always refuses), so its clearing rides the SAME surgical
        #     in-transaction disable the journal phase uses: this tool
        #     resets a DEMO substrate, not a statutory ledger, and the
        #     re-arm rides the same transactional block (a failure
        #     anywhere rolls the guard back to armed). The canonical
        #     2026-01 F5 is excluded by the collection, so the
        #     bootstrap's step 5 keeps its row and the next run's
        #     quiet-month creates answer freshly again.
        from apps.core.models import GSTSettlementAllocation, RetainedAsset
        from django.db import connection

        try:
            from apps.peppol.models import InvoiceNowCoverageDocument
        except LookupError:  # pragma: no cover — the app is always installed
            InvoiceNowCoverageDocument = None  # type: ignore[assignment, misc]
        if InvoiceNowCoverageDocument is not None:
            InvoiceNowCoverageDocument.objects.filter(
                gst_return__in=stray_returns
            ).delete()
        RetainedAsset.objects.filter(return_obj__in=stray_returns).delete()
        with connection.cursor() as cursor:
            cursor.execute(
                "ALTER TABLE gst.settlement_allocation DISABLE TRIGGER "
                "trg_settlement_allocation_append_only"
            )
        try:
            GSTSettlementAllocation.objects.filter(
                gst_return__in=stray_returns
            ).delete()
        finally:
            with connection.cursor() as cursor:
                cursor.execute(
                    "ALTER TABLE gst.settlement_allocation ENABLE TRIGGER "
                    "trg_settlement_allocation_append_only"
                )
        # P343: a FILED stray return is itself guarded — the statutory
        # immutability trigger refuses its DELETE (real e2e residue IS
        # filed). The same demo-substrate doctrine: disable surgically
        # inside the transaction, re-arm before commit.
        with connection.cursor() as cursor:
            cursor.execute(
                "ALTER TABLE gst.return DISABLE TRIGGER "
                "trg_gst_return_statutory_immutable"
            )
        try:
            deleted_returns, _ = stray_returns.delete()
        finally:
            with connection.cursor() as cursor:
                cursor.execute(
                    "ALTER TABLE gst.return ENABLE TRIGGER "
                    "trg_gst_return_statutory_immutable"
                )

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
    #
    # P58/BE-P58-H3 — the sweep's own hardening: the host/port come from
    # the parsed REDIS_URL (the configured universe) with the local-dev
    # 127.0.0.1:6379 as the sweep companion — a dev stack whose Redis
    # lives on another host gets the CONFIGURED universe swept too, not
    # silently neither (the same no-op class P57 registered, one level
    # up). socket_timeout bounds a stalled Redis (LOADING) so the
    # compactor cannot hang post-commit; the clients are closed; and
    # the coa service's account_balance:{account_id} keys (300s TTL,
    # apps/coa/services.py) are swept alongside the dashboard key — the
    # ORM deletes bypass those invalidations just the same.
    #
    # P336/D3 (OPS-01): the configured universe's client carries the
    # REDIS_URL's OWN credentials (a `redis://:secret@host/db` URL was
    # swept unauthenticated — NOAUTH on every delete, the stale mirror
    # surviving); the loopback companion stays passwordless.
    sweep_cache_keys(org)
    # the after-state (the canonical contract)
    _final_report(
        org,
        deleted_docs,
        deleted_payments,
        deleted_bank_txns,
        deleted_stray_accounts,
        deleted_stray_contacts,
        deleted_entries,
        deleted_returns,
    )
    return 0


def _configured_redis_url() -> str:
    """The configured cache universe, resolved the way the app
    resolves it (P307/PR-4 FIX-6): the Django settings'
    ``CACHES["default"]["LOCATION"]`` first (which itself resolves
    REDIS_URL through decouple — ``.env`` first-class, a genuinely
    exported OS env var still winning), the raw ``os.environ``
    REDIS_URL second, the loopback default last. The raw env read
    alone sees only the second lane — a spawned tool whose process
    env carries no REDIS_URL while the settings point elsewhere
    swept the WRONG universe."""
    try:
        from django.conf import settings as dj_settings

        location = dj_settings.CACHES["default"]["LOCATION"]
        if isinstance(location, str) and location:
            return location
    except Exception:  # noqa: S110 — the deliberate lane-fallback (env lane answers next), never a swallowed error
        pass
    return os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0")


class _SweepEndpoint(NamedTuple):
    """One cache universe the sweep opens, as ``(host, port, url)``.
    ``url`` is set for the CONFIGURED universe — its client is built by
    ``Redis.from_url``, so every option the URL carries rides (the
    credentials, the TLS family, a unix socket path). It is empty for
    the passwordless loopback companion, built plaintext."""

    host: str | None
    port: int | None
    url: str


def _sweep_url(url: str) -> str:
    """The configured URL with its own db selectors removed — the path db
    of a ``redis://``/``rediss://`` URL and the ``?db=`` option. redis-py
    lets the URL's db beat ``from_url``'s ``db=`` keyword ("querystring
    arguments always win"; the path db next), so a URL carrying one would
    pin BOTH sweep clients to it — db 0 unswept, the URL's db swept
    twice. Everything else (the credentials, the TLS options, a unix
    socket path) stays byte-identical."""
    from urllib.parse import urlparse

    parsed = urlparse(url)
    is_tcp_db = parsed.scheme != "unix" and re.fullmatch(r"/\d+", parsed.path)
    path = "" if is_tcp_db else parsed.path
    query = "&".join(
        part for part in parsed.query.split("&") if part.partition("=")[0] != "db"
    )
    # reassembled by hand: ``urlunparse`` collapses an EMPTY netloc to a
    # single slash (``unix:/path``), which redis-py refuses
    suffix = ("?" + query if query else "") + ("#" + parsed.fragment if parsed.fragment else "")
    return f"{parsed.scheme}://{parsed.netloc}{path}{suffix}"


def _redis_sweep_endpoints():
    """The sweep's endpoints — one per cache universe (see
    ``_SweepEndpoint``): the configured REDIS_URL's universe (the URL
    with its db selectors removed) plus the local-dev default
    (deduplicated) with NO url — the passwordless plaintext companion.

    P336/D3 (the OPS-01 row): the sweep used to open every client with
    ``host=, port=, db=`` ONLY — a REDIS_URL of the
    ``redis://:secret@host:port/db`` shape (the repo's convention allows
    it) answered NOAUTH on every delete and the sweep logged
    "unreachable — skipped": the stale dashboard mirror survived the
    compaction. The credentials belong to the CONFIGURED universe alone
    — the loopback companion is the passwordless local-dev convention,
    and an AUTH against a passwordless Redis is itself refused ("ERR AUTH
    <password> called without any password configured").

    P338 (the register's C2): the SCHEME rode the tuple — a ``rediss://``
    (TLS) URL was swept with a plaintext client.

    F5 (the follow-up audit): ``urlparse`` + kwargs carried host, port,
    credentials and an ``ssl`` boolean — and DROPPED every other URL
    option: the TLS family (``ssl_ca_certs``, ``ssl_cert_reqs``,
    ``ssl_check_hostname`` — a private-CA ``rediss://`` URL failed
    verification) and the whole ``unix://`` form (no hostname: the
    configured universe was not swept at all). The configured client is
    built by redis-py's own ``Redis.from_url`` now; the endpoint carries
    the URL instead of a hand-decoded projection of it."""
    from urllib.parse import urlparse

    endpoints = []
    url = _configured_redis_url()
    try:
        parsed = urlparse(url)
        if parsed.scheme:
            port = parsed.port or (None if parsed.scheme == "unix" else 6379)
            endpoints.append(_SweepEndpoint(parsed.hostname, port, _sweep_url(url)))
    except ValueError:
        pass
    if ("127.0.0.1", 6379) not in [(ep.host, ep.port) for ep in endpoints]:
        endpoints.append(_SweepEndpoint("127.0.0.1", 6379, ""))
    return endpoints


def _redis_sweep_targets():
    """The (host, port) pairs to sweep: the configured REDIS_URL's host
    plus the local-dev default (deduplicated)."""
    return [(ep.host, ep.port) for ep in _redis_sweep_endpoints()]


def sweep_cache_keys(org) -> None:
    try:
        import redis as redis_lib
    except ImportError:
        print(
            "[compactor] WARNING — redis-py unavailable: the raw cross-universe "
            "dashboard-cache sweep skipped (the configured-universe delete above ran)"
        )
        return

    # the dashboard key + every account-balance key of the org's accounts
    from apps.core.models import Account

    keys = [f":1:dashboard:{org.id}"]
    for account_id in Account.objects.filter(org=org).values_list("id", flat=True):
        keys.append(f":1:account_balance:{account_id}")

    for endpoint in _redis_sweep_endpoints():
        for db_num in (0, 1):
            client = None
            try:
                if endpoint.url:
                    # F5: redis-py's own URL decoding — the configured
                    # universe's credentials, TLS options and socket
                    # path all ride the URL (never a hand-decoded
                    # projection that drops the TLS family)
                    client = redis_lib.Redis.from_url(
                        endpoint.url,
                        db=db_num,
                        socket_connect_timeout=2,
                        socket_timeout=2,
                    )
                else:
                    # the loopback companion: the passwordless local-dev
                    # convention, plaintext (P336/D3 + P338/C2 unchanged)
                    client = redis_lib.Redis(
                        host=endpoint.host,
                        port=endpoint.port,
                        db=db_num,
                        username=None,
                        password=None,
                        ssl=False,
                        socket_connect_timeout=2,
                        socket_timeout=2,
                    )
                deleted = client.delete(*keys)
                print(
                    f"[compactor] raw cache keys ({len(keys)}) deleted at "
                    f"{endpoint.host}:{endpoint.port} db {db_num}: {deleted}"
                )
            except Exception as exc:  # per-universe, best-effort, logged
                print(
                    f"[compactor] redis {endpoint.host}:{endpoint.port} db {db_num} "
                    f"unreachable — skipped ({exc})"
                )
            finally:
                if client is not None:
                    # best-effort close: a redis client that was never
                    # reachable has nothing to release (the sweep already
                    # logged the unreachable universe above)
                    with contextlib.suppress(Exception):
                        client.close()


def _final_report(
    org,
    deleted_docs,
    deleted_payments,
    deleted_bank_txns,
    deleted_stray_accounts,
    deleted_stray_contacts,
    deleted_entries,
    deleted_returns,
) -> None:
    """The after-state report (the canonical contract) — kept as its own
    helper so compact() reads as: collect -> delete -> recompute -> sweep
    -> report."""
    from apps.core.models import BankAccount

    remaining = list(
        InvoiceDocument.objects.filter(org=org)
        .order_by("document_number")
        .values_list("document_number", flat=True)
    )
    remaining_payments = Payment.objects.filter(org=org).count()
    remaining_bank_txns = BankTransaction.objects.filter(org=org).count()
    remaining_bank_accounts = BankAccount.objects.filter(org=org).count()
    remaining_contacts = Contact.objects.filter(org=org).count()
    remaining_jes = JournalEntry.objects.filter(org=org).count()
    print(
        f"[compactor] deleted: {deleted_docs} documents (+lines), "
        f"{deleted_payments} payments (+allocations), "
        f"{deleted_bank_txns} bank transactions, "
        f"{deleted_stray_accounts} stray bank accounts, "
        f"{deleted_stray_contacts} stray contacts, "
        f"{deleted_entries} journal entries (+lines), "
        f"{deleted_returns} stray GST returns"
    )
    print(
        f"[compactor] canonical state: {len(remaining)} documents "
        f"({', '.join(remaining)}) · {remaining_payments} payments "
        f"· {remaining_bank_txns} bank transactions "
        f"· {remaining_bank_accounts} bank account(s) "
        f"· {remaining_contacts} contact(s) "
        f"· {remaining_jes} journal entries "
        f"· {GSTReturn.objects.filter(org=org).count()} GST return(s)"
    )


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
