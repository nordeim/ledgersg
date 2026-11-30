#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact pre-wrap source strings as data
"""P61/BE-P61-M2 — the scripts-tree E501 hand-wraps (27 lines, exact pairs).

The first attempt (comma-boundary auto-wrapping) broke an f-string; the
lesson: wrap by EXACT string match, bottom-up per file (line numbers
shift). Every wrap is line-wrapping ONLY; every touched script's own
probe re-runs green after (rls 13/13, reset RESET OK, the p57/p58
probes, the GC dry-run, the compactor's verification).
"""
from __future__ import annotations

from pathlib import Path

S = Path(__file__).resolve().parent.parent / "scripts"

# (file, exact-old-line, new-lines) — applied bottom-up per file
WRAPS = [
    # ---------------- rls_smoke.py (8) ----------------
    ("rls_smoke.py",
     '    if not step("F5 compute (ledger reads under RLS)", r.status_code == 200, f"status={r.status_code} {r.text[:150] if r.status_code >= 400 else \'\'}"):',
     '    if not step(\n        "F5 compute (ledger reads under RLS)", r.status_code == 200,\n        f"status={r.status_code} {r.text[:150] if r.status_code >= 400 else \'\'}",\n    ):'),
    ("rls_smoke.py",
     '    r = s.post(f"{api}/{org_id}/gst/returns/{ret[\'id\']}/?force=true", json={}, headers=h, timeout=30)',
     '    r = s.post(\n        f"{api}/{org_id}/gst/returns/{ret[\'id\']}/?force=true",\n        json={}, headers=h, timeout=30,\n    )'),
    ("rls_smoke.py",
     '    if not step("receive + allocate payment", r.status_code == 201, f"status={r.status_code} {r.text[:200] if r.status_code != 201 else \'\'}"):',
     '    if not step(\n        "receive + allocate payment", r.status_code == 201,\n        f"status={r.status_code} {r.text[:200] if r.status_code != 201 else \'\'}",\n    ):'),
    ("rls_smoke.py",
     '    if not step("create bank account", r.status_code == 201 and bank, f"status={r.status_code} {r.text[:150] if r.status_code != 201 else \'\'}"):',
     '    if not step(\n        "create bank account", r.status_code == 201 and bank,\n        f"status={r.status_code} {r.text[:150] if r.status_code != 201 else \'\'}",\n    ):'),
    ("rls_smoke.py",
     '    if not step("approve invoice (journal posts under RLS)", r.status_code == 200, f"status={r.status_code} {r.text[:150] if r.status_code >= 400 else \'\'}"):',
     '    if not step(\n        "approve invoice (journal posts under RLS)", r.status_code == 200,\n        f"status={r.status_code} {r.text[:150] if r.status_code >= 400 else \'\'}",\n    ):'),
    ("rls_smoke.py",
     '    if not step("create invoice", r.status_code == 201 and doc, f"status={r.status_code} {r.text[:150] if r.status_code != 201 else \'\'}"):',
     '    if not step(\n        "create invoice", r.status_code == 201 and doc,\n        f"status={r.status_code} {r.text[:150] if r.status_code != 201 else \'\'}",\n    ):'),
    ("rls_smoke.py",
     '    if not step("seeded CoA exists (4100 + bank GL)", revenue and bank_gl, f"count={len(accounts)}, bank={len(bank_accounts)}"):',
     '    if not step(\n        "seeded CoA exists (4100 + bank GL)", revenue and bank_gl,\n        f"count={len(accounts)}, bank={len(bank_accounts)}",\n    ):'),
    ("rls_smoke.py",
     '    if not step("create organisation (C-1)", r.status_code == 201, f"status={r.status_code} {r.text[:120] if r.status_code != 201 else \'\'}"):',
     '    if not step(\n        "create organisation (C-1)", r.status_code == 201,\n        f"status={r.status_code} {r.text[:120] if r.status_code != 201 else \'\'}",\n    ):'),
# ---------------- reset_substrate.py (4) ----------------
("reset_substrate.py",
 '        help="prepend the idempotent bootstrap (the §9 fresh-DB recovery path; a no-op reuse on a healthy book)",',
 '        help=(\n            "prepend the idempotent bootstrap (the §9 fresh-DB recovery "\n            "path; a no-op reuse on a healthy book)"\n        ),'),
("reset_substrate.py",
 '        inv_total = docs.filter(document_number__startswith="INV-").aggregate(s=Sum("total_incl"))["s"] or 0',
 '        inv_total = (\n            docs.filter(document_number__startswith="INV-")\n            .aggregate(s=Sum("total_incl"))["s"]\n            or 0\n        )'),
("reset_substrate.py",
 '            problems.append(f"{stale_paid} canonical documents carry a non-zero amount_paid (canonical 0)")',
 '            problems.append(\n                f"{stale_paid} canonical documents carry a non-zero "\n                "amount_paid (canonical 0)"\n            )'),
("reset_substrate.py",
 '        problems.append(f"the probe set survives: {probe_users.count()} users / {len(probe_orgs)} orgs")',
 '        problems.append(\n            f"the probe set survives: {probe_users.count()} users "\n            f"/ {len(probe_orgs)} orgs"\n        )'),
# ---------------- compact_demo_substrate.py (4) ----------------
("compact_demo_substrate.py",
 'sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "apps", "backend"))',
 'sys.path.insert(\n    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "apps", "backend")\n)'),
("compact_demo_substrate.py",
 '        Q(id__in=JournalEntry.objects.filter(id__in=ids).exclude(reversed_by=None).values("reversed_by_id"))',
 '        Q(\n            id__in=JournalEntry.objects.filter(id__in=ids)\n            .exclude(reversed_by=None)\n            .values("reversed_by_id")\n        )'),
("compact_demo_substrate.py",
 '            deleted_entries = phase1.get("core.JournalEntry", 0) + phase2.get("core.JournalEntry", 0)',
 '            deleted_entries = phase1.get(\n                "core.JournalEntry", 0\n            ) + phase2.get("core.JournalEntry", 0)'),
("compact_demo_substrate.py",
 '        f"({\', \'.join(remaining)}) · {remaining_payments} payments · {remaining_jes} journal entries"',
 '        f"({\', \'.join(remaining)}) · {remaining_payments} payments "\n        f"· {remaining_jes} journal entries"'),
# ---------------- gc_probe_orgs.py (3) ----------------
("gc_probe_orgs.py",
 'sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "apps", "backend"))',
 'sys.path.insert(\n    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "apps", "backend")\n)'),
("gc_probe_orgs.py",
 '        print(f"REPORT {len(users)} users {len(org_ids)} orgs {docs} documents {jes} journal-entries")',
 '        print(\n            f"REPORT {len(users)} users {len(org_ids)} orgs "\n            f"{docs} documents {jes} journal-entries"\n        )'),
("gc_probe_orgs.py",
 '        f"DELETED {len(users)} users {len(org_ids)} orgs {docs} documents {deleted_entries} journal-entries"',
 '        f"DELETED {len(users)} users {len(org_ids)} orgs {docs} documents "\n        f"{deleted_entries} journal-entries"'),
# ---------------- p57-probe-mypy-gate.py (1) ----------------
("p57-probe-mypy-gate.py",
 '    return sum(1 for ln in proc.stdout.splitlines() if ln.startswith("config/") and " error: " in ln)',
 '    return sum(\n        1\n        for ln in proc.stdout.splitlines()\n        if ln.startswith("config/") and " error: " in ln\n    )'),
# ---------------- p58-probe-gate-truths.py (2) ----------------
("p58-probe-gate-truths.py",
 '    print(f"S4 {\'PASS\' if ok else \'FAIL\'} — the orphan-free compaction + the journal-asserting gate")',
 '    print(\n        f"S4 {\'PASS\' if ok else \'FAIL\'} — the orphan-free compaction "\n        "+ the journal-asserting gate"\n    )'),
("p58-probe-gate-truths.py",
 '    print(f"S5 {\'PASS\' if ok else \'FAIL\'} — the blast-radius guard refuses, the demo org survives, the isolated GC runs")',
 '    print(\n        f"S5 {\'PASS\' if ok else \'FAIL\'} — the blast-radius guard refuses, "\n        "the demo org survives, the isolated GC runs"\n    )'),
# ---------------- p58_red_c3.py (6) ----------------
("p58_red_c3.py",
 '    income = Account.objects.filter(org=org, account_type="REVENUE", is_header=False, is_active=True).first()',
 '    income = (\n        Account.objects.filter(\n            org=org, account_type="REVENUE", is_header=False, is_active=True\n        ).first()\n    )'),
("p58_red_c3.py",
 '        raise SystemExit("the demo substrate lacks a contact, bank account, or revenue account (bootstrap first)")',
 '        raise SystemExit(\n            "the demo substrate lacks a contact, bank account, or revenue "\n            "account (bootstrap first)"\n        )'),
("p58_red_c3.py",
 '        if "canonical state" in ln or "deleted:" in ln or "FAIL" in ln or "Error" in ln or "Traceback" in ln:',
 '        if (\n            "canonical state" in ln\n            or "deleted:" in ln\n            or "FAIL" in ln\n            or "Error" in ln\n            or "Traceback" in ln\n        ):'),
("p58_red_c3.py",
 '    total_jes = __import__("apps.core.models", fromlist=["JournalEntry"]).JournalEntry.objects.filter(org=org).count()',
 '    total_jes = (\n        __import__("apps.core.models", fromlist=["JournalEntry"])\n        .JournalEntry.objects.filter(org=org)\n        .count()\n    )'),
("p58_red_c3.py",
 '    print(f"[c3] post-compaction: {orphans} REVERSAL-source journal entries remain · {total_jes} total JEs")',
 '    print(\n        f"[c3] post-compaction: {orphans} REVERSAL-source journal entries "\n        f"remain · {total_jes} total JEs"\n    )'),
("p58_red_c3.py",
 '        print(f"[c3] RED check: {\'DEFECT PROVEN\' if ok else \'unexpected\'} — the orphaned reversal survives a clean exit")',
 '        print(\n            f"[c3] RED check: {\'DEFECT PROVEN\' if ok else \'unexpected\'} "\n            "— the orphaned reversal survives a clean exit"\n        )'),
]


def main() -> int:
    applied, missed = 0, []
    by_file: dict[str, list] = {}
    for fname, old, new in WRAPS:
        by_file.setdefault(fname, []).append((old, new))
    for fname, pairs in by_file.items():
        p = S / fname
        s = p.read_text()
        for old, new in pairs:
            if old in s:
                s = s.replace(old, new, 1)
                applied += 1
            else:
                missed.append(f"{fname}: {old[:60]}")
        p.write_text(s)
    print(f"applied {applied}/{len(WRAPS)}")
    for m in missed:
        print(f"MISSED {m}")
    return 1 if missed else 0


if __name__ == "__main__":
    raise SystemExit(main())
