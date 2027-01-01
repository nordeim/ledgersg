#!/usr/bin/env python3
"""P54/E2E-P54-M1 — the probe-org GC (the registered INFO-53-1, closed).

The probes that mint scratch state to prove contracts (the p50/p51/p52
standing gates' per-run users + orgs) accumulate that state forever:
measured on the base tree — 33 probe users + 33 probe orgs (67% of the
DB's users), carrying 1234 documents, 300 journal entries, 38 contacts.
Every mint is SELF-SIGNED: the probes register their users as
p5?-probe-<tag>-<Date.now()>@ledgersg.example.sg and their orgs as
"P50/P51/P52 Probe s? Pte Ltd" — the email domain announces the mint
exactly as the e2e journeys' line descriptions announce theirs (the
P53 compactor's convention, applied at the second layer).

This tool collects the probe substrate by that signature: every user
whose email ends with @ledgersg.example.sg, their orgs, and everything
org-scoped beneath them (documents + lines, contacts, journal entries
+ lines, payments + allocations, bank accounts, sequences, fiscal
periods, roles, memberships, audit rows — the Django collector's
dependency order handles the RESTRICT/PROTECT web: payments before
contacts, memberships before roles, bank accounts before accounts).
The ledger's line-immutability trigger (trg_journal_line_immutable —
"Journal lines cannot be deleted. Create a reversal entry instead.",
the product invariant for posted books) is surgically disabled ONLY
inside the atomic block and re-armed before commit, exactly as the
P53 compactor learned; a failure anywhere rolls the guard back to
armed. The demo user, the demo org, and every non-probe user are
outside the signature by construction.

Modes:
  --report   count the probe set, delete nothing (the probe's
             measurement mode): "REPORT <users> <orgs> <docs> <jes>"
  --dry-run  print the deletion plan, delete nothing
  (default)  collect: "DELETED <users> <orgs> <docs> <jes>" + the
             post-state; idempotent by construction (a second run
             finds nothing)

Usage (from apps/backend, or anywhere with the venv's python):
  python3 scripts/gc_probe_orgs.py [--report|--dry-run] [--min-age-days N]
Env: DB_NAME/DB_USER/DB_PASSWORD/DB_HOST/DB_PORT (dev defaults).
"""
import argparse
import logging
import os
import sys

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
    InvoiceDocument,
    JournalEntry,
    UserOrganisation,
)
from django.db import transaction  # noqa: E402

PROBE_EMAIL_SUFFIX = "@ledgersg.example.sg"

# P75/TOOLING-P75-M1 — the SECOND collection criterion: the rls_smoke's
# historical mints. The pre-P75 rls_smoke registered its users as
# rls_smoke_<hex>@example.com — a domain the suffix criterion can never
# safely collect broadly (a REAL user may legitimately register
# @example.com), so the pair is the tool's own unique signature: the
# rls_smoke_ PREFIX (no human signs up as rls_smoke_<8-hex>@example.com)
# AND the @example.com domain (the pre-P75 mint shape). The rls_smoke
# itself now mints under the probe convention domain (its P75 fix), so
# this criterion exists to collect the ACCUMULATED pre-P75 universes —
# verified live: a "RLS Smoke Org" survived every make substrate-reset
# while the RESET OK line printed "probe set 0/0" (false in fact).
RLS_SMOKE_PREFIX = "rls_smoke_"
RLS_SMOKE_LEGACY_DOMAIN = "@example.com"

# P76/TOOLING-P76-M1 — the THIRD collection criterion: the p10 e2e
# spec's accumulated pre-P76 universes. The spec (the live-gated
# self-serve journey, apps/web/e2e/p10.spec.ts) registered its scratch
# users as e2e-p10-<stamp>@ledgersg.sg — the DEMO user's own domain,
# which the suffix criterion can never safely collect broadly (a REAL
# user may legitimately hold @ledgersg.sg — it is the demo account's
# domain). The pair is the spec's own unique signature: the e2e-p10-
# PREFIX (a 13-digit-stamp local part; no human signs up that way) AND
# the @ledgersg.sg domain (the pre-P76 mint shape). The spec itself now
# mints under the probe convention domain (its P76 fix), so this
# criterion exists to collect the ACCUMULATED pre-P76 universes —
# verified live: FOUR "E2E P10 Org" rows (99-row COAs + sequences +
# roles each, minted by the P75/P76 sessions' own e2e:full runs) stood
# through every make substrate-reset while the RESET OK line printed
# "probe set 0 users / 0 orgs" — false in fact.
E2E_P10_PREFIX = "e2e-p10-"
E2E_P10_LEGACY_DOMAIN = "@ledgersg.sg"


def probe_users_qs(min_age_days: float = 0):
    # P75/TOOLING-P75-M1: the UNION of the two probe signatures — the
    # convention domain AND the rls_smoke's legacy prefix+domain pair
    # (the accumulated pre-P75 universes; see RLS_SMOKE_PREFIX above).
    # P76/TOOLING-P76-M1: the UNION gains the p10 e2e spec's legacy
    # prefix+domain pair (the accumulated pre-P76 universes; see
    # E2E_P10_PREFIX above) — three signatures, one probe set.
    from django.db.models import Q

    qs = AppUser.objects.filter(
        Q(email__iendswith=PROBE_EMAIL_SUFFIX)
        | Q(
            email__istartswith=RLS_SMOKE_PREFIX,
            email__iendswith=RLS_SMOKE_LEGACY_DOMAIN,
        )
        | Q(
            email__istartswith=E2E_P10_PREFIX,
            email__iendswith=E2E_P10_LEGACY_DOMAIN,
        )
    )
    if min_age_days:
        from datetime import timedelta

        from django.utils import timezone

        cutoff = timezone.now() - timedelta(days=min_age_days)
        qs = qs.filter(created_at__lt=cutoff)
    return qs


def collect_targets(min_age_days: float):
    users = list(probe_users_qs(min_age_days))
    org_ids = set(
        UserOrganisation.objects.filter(user__in=users).values_list("org_id", flat=True)
    )
    docs = InvoiceDocument.objects.filter(org_id__in=org_ids).count()
    jes = JournalEntry.objects.filter(org_id__in=org_ids).count()
    return users, org_ids, docs, jes


def blast_radius_report(users, org_ids):
    """P58/BE-P58-M2 — the GC's blast-radius guards.

    The GC's collection used to be purely user-membership-derived: every
    org a probe user belongs to was collected wholesale. Two hazards,
    guarded here (both abort the run BEFORE anything is deleted):

    (1) the SHARED-ORG hazard: a probe user invited into a shared org
        (the demo org included) would take that org's memberships, roles,
        and the org itself with the sweep. Guard: every org in the set
        must have a member set composed ENTIRELY of probe users.

    (2) the POSTED-BY hazard: AppUser.delete() cascades
        JournalEntry.posted_by (CASCADE) — a probe user who posted a JE
        in an org OUTSIDE the collected set would take that org's JE
        with them. Guard: no collected user may have posted outside the
        collected orgs.

    Returns a list of violation strings (empty = safe to proceed)."""
    from apps.core.models import UserOrganisation

    violations = []
    user_ids = [u.id for u in users]
    for org_id in org_ids:
        non_probe_members = (
            UserOrganisation.objects.filter(org_id=org_id)
            .exclude(user_id__in=user_ids)
            .select_related("user")
        )
        for membership in non_probe_members:
            violations.append(
                f"org {org_id} has a NON-PROBE member ({membership.user.email}) — "
                "a shared org the GC must never collect"
            )
    stragglers = (
        JournalEntry.objects.filter(posted_by_id__in=user_ids)
        .exclude(org_id__in=org_ids)
        .select_related("org")
    )
    for je in stragglers[:10]:
        violations.append(
            f"probe user posted JE {je.entry_number} in org {je.org.name} "
            "(outside the collected set) — the user delete would cascade it away"
        )
    if stragglers.count() > 10:
        violations.append(f"... and {stragglers.count() - 10} more posted-outside JEs")
    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--report", action="store_true", help="count the probe set, delete nothing")
    mode.add_argument("--dry-run", action="store_true", help="print the plan, delete nothing")
    parser.add_argument(
        "--min-age-days", type=float, default=0.0,
        help="collect only probe mints older than N days (default: all)",
    )
    args = parser.parse_args()

    users, org_ids, docs, jes = collect_targets(args.min_age_days)
    print(
        f"[gc] probe set: {len(users)} users ({PROBE_EMAIL_SUFFIX} mints), "
        f"{len(org_ids)} orgs, {docs} documents, {jes} journal entries"
    )
    for u in users[:10]:
        print(f"[gc]   - {u.email} (created {str(u.created_at)[:16]})")
    if len(users) > 10:
        print(f"[gc]   ... and {len(users) - 10} more")

    if args.report:
        print(
            f"REPORT {len(users)} users {len(org_ids)} orgs "
            f"{docs} documents {jes} journal-entries"
        )
        return 0
    if args.dry_run:
        print("[gc] DRY-RUN — nothing deleted")
        return 0

    # P58/BE-P58-M2: the blast-radius guards run BEFORE any delete — a
    # shared org or a posted-outside JE aborts the whole run (the GC is a
    # dev tool, but its blast radius must be enforced by the code, not by
    # the convention that probes only ever mint isolated orgs).
    violations = blast_radius_report(users, org_ids)
    if violations:
        for v in violations:
            print(f"[gc] BLAST-RADIUS REFUSED — {v}")
        print(
            "GC ABORT — the collection crosses a shared org or a posted-outside "
            "journal entry; nothing was deleted (inspect and mint the probe set "
            "isolated, or clear the shared membership manually)"
        )
        return 1

    from apps.core.models import Organisation, Role

    orgs = Organisation.objects.filter(id__in=org_ids)
    with transaction.atomic():
        from django.db import connection

        # the ledger's immutability guards, bypassed surgically inside
        # the atomic block and re-armed before commit (the P53
        # compactor's convention: ALTER TABLE is transactional, a
        # failure rolls the guard back to armed). P233: the ENTRY-level
        # no-delete guard joins the pair — the P119 statutory-record
        # layer added trg_journal_entry_no_delete (a direct
        # journal.entry DELETE refuses: "a correction is a reversal
        # entry, never a delete") but the GC's explicit
        # JournalEntry deletes are exactly that class; the latent
        # defect surfaced live at P233 (the first GC run since P119
        # over an entries-bearing probe set — the accumulated pile
        # proved no collection had run in between)
        with connection.cursor() as cursor:
            cursor.execute(
                'ALTER TABLE "journal"."line" DISABLE TRIGGER trg_journal_line_immutable'
            )
            cursor.execute(
                'ALTER TABLE "journal"."entry" DISABLE TRIGGER trg_journal_entry_no_delete'
            )
        try:
            # the JEs fall FIRST, as their own queryset deletes — and in
            # TWO PHASES, because of chk_reversal_consistency (an entry
            # with is_reversed = true must keep its reversed_by). The
            # Django collector's SET_NULL phase runs BEFORE the delete
            # phase of the same batch, so a single batch containing both
            # sides of a reversal pair would null the SOURCE's
            # reversed_by mid-flight and violate the check. Split:
            # phase 1 deletes the sources (is_reversed=true) while
            # their partners still stand — the collector's updates then
            # only null the partners' reversal_of (harmless, the
            # partners are is_reversed=false); phase 2 deletes the
            # rest, whose references were already nulled or absent.
            phase1, _ = JournalEntry.objects.filter(
                org__in=orgs, is_reversed=True
            ).delete()
            phase2, _ = JournalEntry.objects.filter(
                org__in=orgs
            ).delete()
            deleted_entries = phase1 + phase2
            # the PROTECT web needs an explicit order: UserOrganisation.role
            # is PROTECT (a Role cannot fall while a membership references
            # it) and Role.org is PROTECTED (an Organisation cannot fall
            # while a Role references it) — so the memberships fall first,
            # then the org's roles, then the org itself (whose cascade
            # takes every other org-scoped row in the collector's
            # dependency order).
            #
            # P75/TOOLING-P75-M1b — the BankAccount PROTECT face, hit live
            # on the first rls_smoke-universe collection: BankAccount's
            # org CASCADE puts it in the org-delete batch, but its
            # gl_account FK is PROTECT and points at an Account in the
            # SAME batch — the collector's can-fast-delete check refuses
            # to reorder across the PROTECT edge when the referencing row
            # arrives in the same bulk (ProtectedError: "Cannot delete
            # some instances of Organisation ... 'Account.org'" — the
            # org delete can never complete while a bank account still
            # holds its GL account). And Payment.bank_account is
            # RESTRICT — the payments must fall BEFORE the bank accounts
            # (RestrictedError, hit live on the second attempt). The
            # docstring always promised "payments before contacts, bank
            # accounts before accounts"; the code never did it. The full
            # explicit order: payments -> bank accounts -> memberships ->
            # roles -> the org cascade.
            from apps.core.models import BankAccount, Payment

            Payment.objects.filter(org__in=orgs).delete()
            BankAccount.objects.filter(org__in=orgs).delete()
            UserOrganisation.objects.filter(org__in=orgs).delete()
            Role.objects.filter(org__in=orgs).delete()
            # P341: the statutory-evidence org FKs are PROTECT/RESTRICT (the
            # P325 classification), so a probe org's OWN evidence rows must
            # fall first or the org delete raises ProtectedError — hit live
            # on a reset after the UEN-claim e2e journey (PENDING UENClaim
            # rows). Synthetic probe rows only: the org is being deleted.
            from django.apps import apps as django_apps

            for model_name in (
                "ReminderDelivery",
                "FilingBreakGlass",
                "PDPABreachLog",
                "ConsentRecord",
                "UENClaim",
            ):
                try:
                    model = django_apps.get_model("core", model_name)
                except LookupError:
                    continue
                model.objects.filter(org__in=orgs).delete()
            deleted_org_rows, _ = orgs.delete()
            deleted_user_rows, _ = AppUser.objects.filter(
                id__in=[u.id for u in users]
            ).delete()
        finally:
            with connection.cursor() as cursor:
                cursor.execute(
                    'ALTER TABLE "journal"."line" ENABLE TRIGGER trg_journal_line_immutable'
                )
                cursor.execute(
                    'ALTER TABLE "journal"."entry" ENABLE TRIGGER trg_journal_entry_no_delete'
                )

        # P78/TOOLING-P78-M1 — the AUDIT-ORPHAN sweep. The audit trail is
        # written by DB triggers (audit.log_change() on 8 org-scoped
        # tables), NOT by the ORM — and the collector plans its
        # audit-row cascade from the rows that exist BEFORE the deletes
        # run, while the triggers write NEW rows (the DELETE-action
        # records of the collected rows themselves) DURING the delete
        # transaction — after the plan is fixed. Those fresh rows
        # survive every collection (the table carries no FK to
        # organisation by design — the append-only trail's independence)
        # and accumulate forever: measured on a worked host, 2670 of
        # 3715 rows (72% of the table) referenced dead orgs, and the
        # pre-P78 GC was a net PRODUCER of orphans on every run (the
        # executed RED: a fresh p52 universe's collection RAISED the
        # orphan count 2005 -> 2670). The sweep deletes every
        # event_log row whose org references a dead organisation —
        # both this collection's own trigger-written escapees AND the
        # accumulated pre-P78 pile (the P75/P76 collect-the-accumulated
        # precedent). The demo org's own rows never match (its org
        # lives) — the append-only canonical history is untouched.
        from apps.core.models.audit_event_log import AuditEventLog

        live_org_ids = list(
            Organisation.objects.values_list("id", flat=True)
        )
        orphan_audit = AuditEventLog.objects.exclude(
            org_id__in=live_org_ids
        )
        # org_id is nullable (LOGIN/LOGOUT rows for pre-org logins) —
        # NULL rows reference no org and are history, not orphans.
        orphan_audit = orphan_audit.filter(org_id__isnull=False)
        swept_audit_rows, _ = orphan_audit.delete()

    # the post-state (the collection contract)
    remaining_users, remaining_orgs, remaining_docs, remaining_jes = collect_targets(0)
    print(
        f"[gc] deleted: {len(users)} users ({deleted_user_rows} rows incl. cascades), "
        f"{len(org_ids)} orgs ({deleted_org_rows} rows incl. cascades)"
    )
    if swept_audit_rows:
        print(
            f"[gc] audit-orphan sweep: {swept_audit_rows} trigger-written "
            "event_log rows collected (dead-org references)"
        )
    print(
        f"[gc] post-state: {remaining_users} probe users / {remaining_orgs} probe orgs / "
        f"{remaining_docs} documents / {remaining_jes} journal entries"
    )
    print(
        f"DELETED {len(users)} users {len(org_ids)} orgs {docs} documents "
        f"{deleted_entries} journal-entries"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
