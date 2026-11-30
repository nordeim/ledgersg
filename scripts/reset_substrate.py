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

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GC = os.path.join(REPO, "scripts", "gc_probe_orgs.py")
COMPACTOR = os.path.join(REPO, "scripts", "compact_demo_substrate.py")
BOOTSTRAP = os.path.join(REPO, "scripts", "bootstrap_demo_substrate_session40.sh")

DEMO_EMAIL = os.environ.get("E2E_DEMO_EMAIL", "demo@ledgersg.sg")
PROBE_EMAIL_SUFFIX = "@ledgersg.example.sg"

CANONICAL_NUMBERS = ["CN-00001"] + [f"INV-{i:05d}" for i in range(1, 12)]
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
        help="prepend the idempotent bootstrap (the §9 fresh-DB recovery path; a no-op reuse on a healthy book)",
    )
    args = parser.parse_args()

    # ---- 0. the full path's bootstrap (idempotent, against the live stack)
    if args.full:
        base = os.environ.get("BASE_URL", "http://127.0.0.1:8000")
        run_tool(["bash", BOOTSTRAP, base], "the bootstrap (the §9 recovery path, reuse-or-create)")

    # ---- 1. the GC (the probe set -> 0)
    run_tool([sys.executable, GC], "the GC")

    # ---- 2. the compactor (the demo book -> the canonical 12 + 0 payments)
    run_tool([sys.executable, COMPACTOR], "the compactor")

    # ---- 3. the VERIFICATION (the reset is a gate, not just an action)
    sys.path.insert(0, os.path.join(REPO, "apps", "backend"))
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

    import logging  # noqa: E402

    logging.disable(logging.CRITICAL)

    from django.db.models import Sum  # noqa: E402
    from apps.core.models import AppUser, InvoiceDocument, Payment, UserOrganisation  # noqa: E402

    problems = []

    # the demo book
    demo = AppUser.objects.filter(email=DEMO_EMAIL).first()
    if not demo:
        problems.append(f"the demo user {DEMO_EMAIL} does not exist (run with --full to bootstrap)")
    else:
        org = UserOrganisation.objects.filter(user=demo).first().org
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
        inv_total = docs.filter(document_number__startswith="INV-").aggregate(s=Sum("total_incl"))["s"] or 0
        cn_total = (cn.total_incl if cn else 0)
        raw = round(float(inv_total), 2)
        netted = round(float(inv_total) - float(cn_total), 2)
        if raw != CANONICAL_RAW:
            problems.append(f"the raw INV total {raw} != {CANONICAL_RAW}")
        if netted != CANONICAL_NETTED:
            problems.append(f"the netted total {netted} != {CANONICAL_NETTED}")

    # the probe set
    probe_users = AppUser.objects.filter(email__iendswith=PROBE_EMAIL_SUFFIX)
    probe_orgs = set(
        UserOrganisation.objects.filter(user__in=probe_users).values_list("org_id", flat=True)
    )
    if probe_users.count() != 0 or len(probe_orgs) != 0:
        problems.append(f"the probe set survives: {probe_users.count()} users / {len(probe_orgs)} orgs")

    if problems:
        for p in problems:
            print(f"[reset] VERIFY FAIL — {p}")
        print("RESET FAIL — the substrate is not at the canonical world")
        return 1

    docs_count = 12
    print(
        f"RESET OK — canonical {docs_count} documents · 0 payments · "
        f"probe set {probe_users.count()} users / {len(probe_orgs)} orgs · "
        f"aged {CANONICAL_NETTED:.2f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
