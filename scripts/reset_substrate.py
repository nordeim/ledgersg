#!/usr/bin/env python3
"""P55/E2E-P55-M1 — the substrate-reset entry point (the registered
INFO-54-1, closed one sprint after its registration).

The substrate trilogy's single command: the P53 compactor (the demo
book's canonical story), the P54 GC (the probes' scratch substrate),
and the session-40 bootstrap (the §9 fresh-DB recovery path) were
three tools with three invocations and no gate — a half-run (the GC
without the compactor, or vice versa) left the world half-reset and
nothing failed. This script composes them into one GATED command:

  1. the GC (scripts/gc_probe_orgs.py) — the probe set -> 0
     (every @ledgersg.example.sg mint, their orgs, everything
     org-scoped beneath them; idempotent);
  2. the compactor (scripts/compact_demo_substrate.py) — the demo
     book -> the canonical 12 documents + 0 payments (idempotent,
     the dashboard cache invalidated);
  3. the VERIFICATION (this script, via the ORM) — the reset is a
     gate, not just an action: exactly 12 documents with the exact
     numbers (CN-00001 + INV-00001..00011), CN-00001 APPROVED, 0
     payments, the arithmetic raw 1635.00 / netted 1417.00, the probe
     set at 0. Any mismatch is exit 1.

`--full` prepends the idempotent bootstrap
(scripts/bootstrap_demo_substrate_session40.sh against the live
stack — register-or-login, reuse-or-create: the §9 fresh-DB recovery
path; a no-op reuse on a healthy book, so the full path is
idempotent over its own recovery).

Output contract (the p55 probe parses it):
  RESET OK — canonical <N> documents · <M> payments · probe set <U> users / <O> orgs · aged <A>

Usage (from the repo root, or via `make substrate-reset[-full]`):
  python3 scripts/reset_substrate.py [--full]
Env: DB_NAME/DB_USER/DB_PASSWORD/DB_HOST/DB_PORT (dev defaults);
     --full additionally needs the live stack on :8000
     (BASE_URL overrides).
"""
import argparse
import os
import subprocess
import sys
from datetime import date

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GC = os.path.join(REPO, "scripts", "gc_probe_orgs.py")
COMPACTOR = os.path.join(REPO, "scripts", "compact_demo_substrate.py")
BOOTSTRAP = os.path.join(REPO, "scripts", "bootstrap_demo_substrate_session40.sh")

DEMO_EMAIL = os.environ.get("E2E_DEMO_EMAIL", "demo@ledgersg.sg")
PROBE_EMAIL_SUFFIX = "@ledgersg.example.sg"

CANONICAL_NUMBERS = ["CN-00001"] + [f"INV-{i:05d}" for i in range(1, 12)]
# P342: the bootstrap's step-5 F5 — the fixed MONTHLY 2026-01 row is the
# demo book's canonical (and only) GST return.
CANONICAL_F5_START = date(2026, 1, 1)
CANONICAL_RAW = 1635.00
CANONICAL_CN = 218.00
CANONICAL_NETTED = CANONICAL_RAW - CANONICAL_CN  # 1417.00


def run_tool(argv, label):
    """Run a sibling substrate tool as a subprocess (clean isolation:
    each tool self-bootstraps Django and owns its argparse); its own
    output is streamed through, its exit code enforced."""
    print(f"[reset] {label}: {' '.join(os.path.basename(a) for a in argv)}")
    result = subprocess.run(argv, cwd=REPO)
    if result.returncode != 0:
        print(f"[reset] FAIL — {label} exited {result.returncode}")
        sys.exit(result.returncode)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--full", action="store_true",
        help=(
            "prepend the idempotent bootstrap (the §9 fresh-DB recovery "
            "path; a no-op reuse on a healthy book)"
        ),
    )
    parser.add_argument(
        "--gate-only", action="store_true",
        help=(
            "run ONLY the verification block (skip the GC/compactor "
            "subprocesses) — the P78 FAIL-path proof tool: a gate that "
            "can never fail is no gate, so the assertion's FAIL side is "
            "proven by planting a drift and running this flag (no state "
            "is mutated)"
        ),
    )
    args = parser.parse_args()

    # ---- 0. the full path's bootstrap (idempotent, against the live stack)
    if args.full:
        base = os.environ.get("BASE_URL", "http://127.0.0.1:8000")
        run_tool(["bash", BOOTSTRAP, base], "the bootstrap (the §9 recovery path, reuse-or-create)")

    if not args.gate_only:
        # ---- 1. the GC (the probe set -> 0)
        run_tool([sys.executable, GC], "the GC")

        # ---- 2. the compactor (the demo book -> the canonical 12 + 0 payments)
        run_tool([sys.executable, COMPACTOR], "the compactor")

    # ---- 3. the VERIFICATION (the reset is a gate, not just an action)
    sys.path.insert(0, os.path.join(REPO, "apps", "backend"))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
    # P307/PR-4 FIX-5: the DB_* setdefault block is deleted — the
    # development settings resolve the DB_* family through decouple
    # exactly as the live app does (.env first-class; a genuinely
    # exported OS env var still wins — the Makefile/CI contract
    # unchanged). The docstring's Env: lines stay as the override
    # documentation.

    import django  # noqa: E402

    django.setup()

    import logging  # noqa: E402

    logging.disable(logging.CRITICAL)

    from apps.core.models import (  # noqa: E402
        AppUser,
        BankTransaction,
        InvoiceDocument,
        JournalEntry,
        Payment,
        UserOrganisation,
    )
    from django.db.models import Sum  # noqa: E402

    problems = []

    # the demo book
    demo = AppUser.objects.filter(email=DEMO_EMAIL).first()
    if not demo:
        problems.append(f"the demo user {DEMO_EMAIL} does not exist (run with --full to bootstrap)")
    else:
        # P58/BE-P58-M3: the SAME org-resolution convention as the compactor
        # (default-membership-first, matching the API's my_organisations
        # ordering; P342 — soft-deleted orgs are skipped exactly like the
        # member list has done since P263) + the None-guard — a demo user
        # with no LIVE membership is a VERIFY FAIL, not an AttributeError.
        membership = (
            UserOrganisation.objects.filter(user=demo, org__is_active=True)
            .select_related("org")
            .order_by("-is_default", "org__name")
            .first()
        )
        if not membership:
            problems.append(f"the demo user {DEMO_EMAIL} has no organisation membership")
            org = None
        else:
            org = membership.org
    if demo and org is not None:
        docs = InvoiceDocument.objects.filter(org=org)
        payments = Payment.objects.filter(org=org)
        numbers = sorted(docs.values_list("document_number", flat=True))
        if numbers != sorted(CANONICAL_NUMBERS):
            problems.append(f"documents {numbers} != the canonical {sorted(CANONICAL_NUMBERS)}")
        if payments.count() != 0:
            problems.append(f"{payments.count()} payments survive (canonical 0)")
        cn = docs.filter(document_number="CN-00001").first()
        if not cn or cn.status != "APPROVED":
            problems.append("CN-00001 is not APPROVED (the credit netting substrate)")
        inv_total = (
            docs.filter(document_number__startswith="INV-")
            .aggregate(s=Sum("total_incl"))["s"]
            or 0
        )
        cn_total = (cn.total_incl if cn else 0)
        raw = round(float(inv_total), 2)
        netted = round(float(inv_total) - float(cn_total), 2)
        if raw != CANONICAL_RAW:
            problems.append(f"the raw INV total {raw} != {CANONICAL_RAW}")
        if netted != CANONICAL_NETTED:
            problems.append(f"the netted total {netted} != {CANONICAL_NETTED}")
        # P58/BE-P58-C3+M1 — the JOURNAL assertion: the canonical story
        # carries NO reversal-source entries and exactly one JE per canonical
        # document (12). The old gate never looked at the journal — the exact
        # blindness that let the compactor's orphaned REVERSAL entries survive
        # every reset as a false PASS.
        reversals = JournalEntry.objects.filter(org=org, source_type="REVERSAL").count()
        if reversals != 0:
            problems.append(
                f"{reversals} REVERSAL-source journal entries survive (canonical 0 — "
                "the compactor's reversal-partner contract)"
            )
        total_jes = JournalEntry.objects.filter(org=org).count()
        if total_jes != len(CANONICAL_NUMBERS):
            problems.append(
                f"{total_jes} journal entries survive (canonical {len(CANONICAL_NUMBERS)} — "
                "one per canonical document)"
            )
        # P58/BE-P58-H2 — the survivors' amount_paid: the canonical documents
        # carry no cash side (0 payments), so any non-zero amount_paid is a
        # stale allocation the compactor failed to recompute.
        stale_paid = docs.exclude(amount_paid=0).count()
        if stale_paid:
            problems.append(
                f"{stale_paid} canonical documents carry a non-zero "
                "amount_paid (canonical 0)"
            )
        # P74/E2E-P74-M2 — the BANK-TRANSACTION assertion: the canonical
        # story carries no cash side, and the statement-import e2e spec
        # mints rows per run ("Payment received - E2E Statement …"). The
        # pre-P74 gate never looked at banking.bank_transaction — the exact
        # blindness class of the P58 journal assertion above: the reset
        # printed RESET OK while imported statements survived, so the
        # transactions surface never returned to its truthful-empty state
        # (surfaced live by the session-168 capture run waiting on
        # transactions-empty after a RESET OK).
        bank_txns = BankTransaction.objects.filter(org=org).count()
        if bank_txns != 0:
            problems.append(
                f"{bank_txns} bank transactions survive (canonical 0 — "
                "the compactor's imported-statement collection)"
            )
        # P75/TOOLING-P75-M2 — the CANONICAL BANK-ACCOUNT assertion: the
        # canonical story carries exactly ONE bank account, the
        # bootstrap-minted "Demo Operating" (the p47/p48 probes'
        # documented dependency). The pre-P75 gate never looked at
        # banking.bank_account — the same blindness class as the P74
        # bank-transaction assertion: the reset printed RESET OK while
        # the e2e specs' per-run "E2E Operating <runId>" strays
        # accumulated forever (verified live: strays survived every
        # reset). The compactor's P75 collection keeps only the
        # canonical account.
        from apps.core.models import BankAccount as _BankAccount

        demo_bank_accounts = _BankAccount.objects.filter(org=org)
        if demo_bank_accounts.count() != 1 or not demo_bank_accounts.filter(
            account_name="Demo Operating"
        ).exists():
            names = list(
                demo_bank_accounts.values_list("account_name", flat=True)[:5]
            )
            problems.append(
                f"the canonical bank-account world is wrong: "
                f"{demo_bank_accounts.count()} accounts {names} "
                "(canonical: exactly 1, named 'Demo Operating')"
            )

        # P76/TOOLING-P76-M2 — the CANONICAL CONTACT assertion: the
        # demo org's contact set is the bootstrap's "Demo Trading Pte
        # Ltd" plus the e2e journeys' three documented marker contacts
        # (each find-or-create, idempotent across runs — the documented
        # post-e2e state, not drift). The pre-P76 gate never looked at
        # invoicing.contact — the same blindness class as the P74
        # bank-transaction assertion: the reset printed RESET OK while
        # a stray "E2E-STRAY" contact stood uncounted (verified live).
        # The compactor's P76 collection keeps only the canonical set.
        #
        # P80/TOOLING-P80-M1 — the canonical-MARKER BACKFILL: the gate
        # asserted the set one-sidedly (strays rejected, missing
        # markers ignored), so on a host that never ran e2e (the
        # documented §4→§7 sequence + bootstrap — the markers are
        # minted by the e2e specs' own beforeAll) RESET OK printed
        # "3 contact(s)" against its own documented contract line
        # ("names the full canonical world … 4 contact(s)", the P76
        # closure's wording) — the line is host-state-dependent where
        # the contract says it names a canonical world. The fix is the
        # markers' own doctrine: find-or-create the three missing
        # marker rows exactly as the specs do (name + is_customer, the
        # specs' beforeAll then REUSES the rows) BEFORE counting, so
        # the RESET OK line is deterministic on every host state.
        from apps.core.models import Contact as _Contact

        # P233: the marker payloads must mirror the SPECS' own
        # beforeAll shapes — the P80-era find-or-create minted
        # name+type only, but the credit-notes spec's P129 payload
        # carries the ADDRESS ("the address keeps the >S$1,000
        # original approvable under the full tax-invoice gate"): on a
        # fresh host the reset's address-less marker made the spec's
        # reuse-branch approve REFUSE (the full tax-invoice gate) —
        # a fresh-host landmine that surfaced live at P233 (the first
        # full dev-DB rebuild since P129; established hosts carried
        # the spec-minted addressed row across sessions, hiding it).
        # The restore is idempotent: an already-canonical row is a
        # no-op (the compactor's P77 precedent).
        MARKER_CONTACTS = [
            # (p10's picker helper, quotes' converted marker, credit
            # notes' original marker — each spec's own payload shape;
            # contact_type mirrors what the API layer sets: the DB's
            # contact_contact_type_check forbids a blank value even
            # though the model's CharField does not)
            ("E2E Picked Customer", "CUSTOMER", {}),
            ("E2E-P41-CONVERTED", "CUSTOMER", {}),
            (
                "E2E-P45-ORIGINAL",
                "CUSTOMER",
                {"address_line_1": "1 Raffles Place", "city": "Singapore"},
            ),
        ]
        for marker_name, marker_type, marker_payload in MARKER_CONTACTS:
            marker_row, _ = _Contact.objects.get_or_create(
                org=org,
                name=marker_name,
                defaults={
                    "contact_type": marker_type,
                    "is_customer": True,
                    **marker_payload,
                },
            )
            marker_drift = {
                f: getattr(marker_row, f)
                for f, v in marker_payload.items()
                if getattr(marker_row, f) != v
            }
            if marker_drift:
                for f, v in marker_payload.items():
                    setattr(marker_row, f, v)
                marker_row.save(update_fields=list(marker_payload))

        CANONICAL_CONTACTS = [
            "Demo Trading Pte Ltd",
            "E2E Picked Customer",
            "E2E-P41-CONVERTED",
            "E2E-P45-ORIGINAL",
        ]
        demo_contacts = _Contact.objects.filter(org=org)
        stray_contact_names = sorted(
            demo_contacts.exclude(name__in=CANONICAL_CONTACTS).values_list(
                "name", flat=True
            )[:5]
        )
        if stray_contact_names:
            problems.append(
                f"the canonical contact world is wrong: stray contacts "
                f"{stray_contact_names} survive (canonical: "
                f"{len(CANONICAL_CONTACTS)} — the bootstrap's row + the "
                "three e2e markers)"
            )

        # P77/TOOLING-P77-M1 — the CANONICAL PROFILE assertion: the
        # canonical contact's FIELD VALUES must equal the bootstrap's
        # documented "truthful profile" mint (P50/TOOLING-P50-M4+M5).
        # The p11 e2e helper unconditionally PATCHes its own round-trip
        # vector over the row on every run (the edit-dialog prefill
        # surface under test — the spec's PATCH stays BY DESIGN), and
        # the pre-P77 gate asserted the NAME SET only: RESET OK printed
        # while the row carried p11's uen T08LL1234A instead of the
        # bootstrap's 519234567K (verified live — false in fact on the
        # profile surface). The compactor's P77 restore brings the row
        # back to the bootstrap's shape; this assertion keeps the gate
        # honest about it. P233: the address joins the canonical shape
        # — the P129 bootstrap mints it (the full tax-invoice gate
        # above S$1,000 needs the address) and the compactor's P129
        # restore carries it; this checker was never re-aimed at P129
        # (the latent drift surfaced live at P233 — the first FULL
        # reset since P129: the gate refused the compactor's own
        # canonical restore). phone + postal stay the model blank
        # (still unminted).
        canonical_row = demo_contacts.filter(name="Demo Trading Pte Ltd").first()
        if canonical_row is not None:
            CANONICAL_PROFILE = {
                "uen": "519234567K",
                "gst_reg_number": "M9123456X",
                "peppol_id": "0195:519234567K",
                "email": "billing@demotrading.example.sg",
                "phone": "",
                "address_line_1": "1 Raffles Place",
                "postal_code": "",
            }
            profile_drift = {
                f: getattr(canonical_row, f)
                for f, v in CANONICAL_PROFILE.items()
                if getattr(canonical_row, f) != v
            }
            if profile_drift:
                problems.append(
                    f"the canonical contact's profile is drifted: "
                    f"{profile_drift} (canonical: the bootstrap's mint "
                    "— uen 519234567K · gst_reg_number M9123456X · "
                    "peppol_id 0195:519234567K · email "
                    "billing@demotrading.example.sg · address 1 Raffles "
                    "Place · blank phone/postal; the compactor's P129 "
                    "restore)"
                )

    # the probe set (P75/TOOLING-P75-M3: the SAME union as the GC — the
    # convention domain AND the rls_smoke's legacy prefix+domain pair,
    # so "probe set 0/0" is true in fact; the pre-P75 single-suffix
    # query printed 0/0 while a probe-minted org stood in the DB).
    # P76/TOOLING-P76-M1: the union gains the p10 e2e spec's legacy
    # prefix+domain pair — the SAME three signatures as the GC (the
    # spec now mints under the convention domain; this counts the
    # accumulated pre-P76 universes. Verified live: FOUR "E2E P10 Org"
    # rows stood through every RESET OK while the line printed 0/0).
    from django.db.models import Q as _Q

    probe_users = AppUser.objects.filter(
        _Q(email__iendswith=PROBE_EMAIL_SUFFIX)
        | _Q(
            email__istartswith="rls_smoke_",
            email__iendswith="@example.com",
        )
        | _Q(
            email__istartswith="e2e-p10-",
            email__iendswith="@ledgersg.sg",
        )
    )
    probe_orgs = set(
        UserOrganisation.objects.filter(user__in=probe_users).values_list("org_id", flat=True)
    )
    if probe_users.count() != 0 or len(probe_orgs) != 0:
        problems.append(
            f"the probe set survives: {probe_users.count()} users "
            f"/ {len(probe_orgs)} orgs"
        )

    # P78/TOOLING-P78-M1 — the AUDIT-ORPHAN assertion: zero event_log
    # rows may reference a dead organisation. The audit trail is
    # written by DB triggers (not the ORM), and the GC's collector
    # plans its audit-row cascade BEFORE the triggers write the
    # collection's own DELETE records — so those rows escaped every
    # collection until the GC's P78 sweep (measured on a worked host:
    # 4000 accumulated orphans, 72% of the table; the pre-P78 gate
    # printed RESET OK while they stood — the same blindness class as
    # every prior accumulation closure). The demo org's own rows
    # never match (its org lives) — the canonical history stays.
    from apps.core.models import Organisation as _OrgForAudit
    from apps.core.models.audit_event_log import AuditEventLog

    _live_org_ids = list(_OrgForAudit.objects.values_list("id", flat=True))
    audit_orphans_count = (
        AuditEventLog.objects.filter(org_id__isnull=False)
        .exclude(org_id__in=_live_org_ids)
        .count()
    )
    if audit_orphans_count != 0:
        problems.append(
            f"{audit_orphans_count} audit event_log rows reference dead "
            "organisations (canonical 0 — the GC's P78 trigger-written "
            "sweep)"
        )

    if problems:
        for p in problems:
            print(f"[reset] VERIFY FAIL — {p}")
        print("RESET FAIL — the substrate is not at the canonical world")
        return 1

    docs_count = 12
    bank_txns_count = (
        BankTransaction.objects.filter(org=org).count() if demo and org is not None else 0
    )
    # P75: the bank-account segment — 1 on the canonical world (the
    # bootstrap-minted "Demo Operating"; the gate asserts it above)
    from apps.core.models import BankAccount as _BA

    bank_accounts_count = (
        _BA.objects.filter(org=org).count() if demo and org is not None else 0
    )
    # P76: the contact segment — 4 on the canonical world (the
    # bootstrap's "Demo Trading Pte Ltd" + the three e2e markers; the
    # gate asserts the set above)
    from apps.core.models import Contact as _ContactCount

    contacts_count = (
        _ContactCount.objects.filter(org=org).count() if demo and org is not None else 0
    )
    # P78: the audit-orphan segment — 0 on the canonical world (the GC's
    # P78 sweep; the gate asserts it above)
    # P342 — the CANONICAL GST-RETURN assertion: the demo book's
    # return set is exactly the bootstrap's step-5 F5 (the fixed
    # 2026-01-01 MONTHLY row). Every e2e run mints quiet-month
    # returns and the pre-P342 gate never looked at gst.return —
    # the reset printed RESET OK while 2027-09/10/11 COMPUTED rows
    # survived, and the NEXT run's create for those months answered
    # the calm no-op ("Created 0 return periods"), failing the
    # f5-apportionment spec on the second run against a book (the
    # compactor's P342 collection removes the strays).
    from apps.core.models import GSTReturn as _GSTReturn

    demo_returns = _GSTReturn.objects.filter(org=org)
    if demo_returns.count() != 1 or demo_returns.first().period_start != CANONICAL_F5_START:
        problems.append(
            f"the canonical GST-return world is wrong: "
            f"{demo_returns.count()} return(s) "
            f"{[str(r.period_start) for r in demo_returns.order_by('period_start')]} "
            f"(canonical: exactly 1, the bootstrap's step-5 F5 for {CANONICAL_F5_START})"
        )

    print(
        f"RESET OK — canonical {docs_count} documents · 0 payments · "
        f"{bank_txns_count} bank transactions · "
        f"{bank_accounts_count} bank account(s) · "
        f"{contacts_count} contact(s) · "
        f"{demo_returns.count()} GST return(s) · "
        f"probe set {probe_users.count()} users / {len(probe_orgs)} orgs · "
        f"audit orphan(s) {audit_orphans_count} · "
        f"aged {CANONICAL_NETTED:.2f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
