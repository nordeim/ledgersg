#!/usr/bin/env python3
"""Runtime-role RLS smoke (P14/H-7) — the production-role proof.

The documented test/dev stack runs as the SUPERUSER `ledgersg`, which
bypasses RLS entirely — "green suite" says nothing about the runtime DB
role (the 2026-11-24 audit, H-7; C-1 was invisible for exactly this
reason). This script walks the full onboarding-to-F5 business flow
against a live backend that is ALREADY RUNNING with DB_USER=ledgersg_app
(the documented production runtime role, DEPLOYMENT.md §12.3):

    DB_USER=ledgersg_app DB_PASSWORD=<secret> \
        python manage.py runserver 127.0.0.1:8001 --noreload --settings=config.settings.development

then:

    python scripts/rls_smoke.py --base http://127.0.0.1:8001

Assertions: register → create org (C-1: 201, not 500) → contact →
invoice → approve → payment receive/allocate → F5 compute — every step
2xx under RLS. Exits non-zero on the first contract break.

Deterministic idempotency: each run mints a unique email/uen, so the
script can run repeatedly against the same stack.

P75/TOOLING-P75-M1: the mint domain is the PROBE convention
(@ledgersg.example.sg) so every run's scratch universe — the user, the
org, the contact, the bank account — is GC-collectable by construction
(scripts/gc_probe_orgs.py collects that domain; the pre-P75
@example.com mint was invisible to the GC and accumulated forever —
verified live: a "RLS Smoke Org" survived every make substrate-reset
while the RESET OK line printed "probe set 0/0").
"""

import argparse
import sys
import uuid
from datetime import date

import requests

STEPS = []


def step(name, ok, detail=""):
    STEPS.append((name, ok, detail))
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] {name}" + (f" — {detail}" if detail else ""))
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8001")
    # P197 (the verified-email gates): the register→login chain's verify
    # step reads the single-use token from the serving backend's console
    # log (the e2e token channel — the real delivery record). The default
    # is the canonical :8000 daemon log; the :8001 app-role server's own
    # log is discovered when it is newer (the smoke's historical home).
    ap.add_argument(
        "--backend-log",
        default=None,
        help="the serving backend's stdout log (default: the newest canonical /tmp log)",
    )
    args = ap.parse_args()
    base = args.base.rstrip("/")
    if args.backend_log is None:
        import os

        candidates = [
            "/tmp/rls_backend.log",
            "/tmp/backend.log",
            "/tmp/backend_8001_p194.log",
            "/tmp/backend-8001.log",
            "/tmp/backend8001.log",
            "/tmp/backend_8000_p194.log",
            # P204 (the session-411 escape): the daemonized-runserver
            # family THIS environment actually starts — the discovery
            # missed them and the :8001 smoke grepped the :8000
            # canonical log (the P198 foreign-channel class recurred;
            # the "8001" family filter below keeps its semantics: the
            # daemon names carry their port in the filename).
            "/tmp/daemon-8001.log",
            "/tmp/daemon-8000.log",
            # P208 (the session-416 escape): the survived :8001 daemon
            # from session 414 writes to the P207-suffixed name.
            "/tmp/backend_8001_p207.log",
            "/tmp/backend_8000_p207.log",
        ]
        existing = [p for p in candidates if os.path.exists(p)]
        # the targeted server's own family wins (the discovery's own
        # purpose): the :8001 app-role server's log is the smoke's
        # channel — the :8000 canonical log is under ACTIVE DEBUG writes
        # and its mtime would always win the naive max, handing the
        # smoke a token channel it is not testing (the P198 live find).
        family = ":8001" if ":8001" in base else ":8000"
        family_logs = [
            p
            for p in existing
            if ("8001" in p or "rls_backend" in p) == (family == ":8001")
        ]
        pool = family_logs or existing
        args.backend_log = (
            max(pool, key=os.path.getmtime) if pool else "/tmp/backend.log"
        )
    api = f"{base}/api/v1"
    s = requests.Session()
    run = uuid.uuid4().hex[:8]

    # 0. health
    r = s.get(f"{api}/health/", timeout=10)
    if not step("health", r.status_code == 200, f"status={r.status_code}"):
        return 1

    # 1. register → VERIFY → login (the P197 gates) — P196 (audit 1's
    # L-1): the calm register never mints tokens; P197: the login
    # ceremony is verified-gated (the state-blind 401), so the smoke
    # confirms the emailed link between the register and the login
    # (the token greps the backend log — the console backend's real
    # delivery record; the always-calm resend is the fallback when the
    # log carries no live token).
    # P75/TOOLING-P75-M1: the probe-convention domain — GC-collectable
    # (the pre-P75 @example.com mint was invisible to the GC)
    email = f"rls_smoke_{run}@ledgersg.example.sg"
    password = f"smoke-{run}-pass12"
    r = s.post(
        f"{api}/auth/register/",
        json={"full_name": "RLS Smoke", "email": email, "password": password},
        timeout=15,
    )
    if not step("register", r.status_code in (200, 201), f"status={r.status_code}"):
        return 1

    # P204 (the session-410/411 escape, reproduced live twice): the
    # calm register mints NO token (P196), so grepping the log's LAST
    # token can only ever find ANOTHER run's already-consumed token
    # (the `token_used` false-FAIL whenever the log carries history —
    # the fresh-log rotation workaround both sessions needed). The
    # step is now SELF-CONTAINED: mark the channel's byte size, POST
    # the always-calm resend (THE delivery this run owns), then grep
    # only the appended TAIL in a bounded retry — the token channel
    # stays the console backend's real delivery record, never a
    # guess at which stale token might be live.
    import os
    import re
    import time

    def _tail_token(marker: int) -> str | None:
        try:
            size = os.path.getsize(args.backend_log)
            if size <= marker:
                return None
            with open(args.backend_log, encoding="utf-8", errors="replace") as fh:
                fh.seek(max(marker, 0))
                # The console email backend quoted-printable-wraps the
                # link (the `=3D` escapes + the `=\n` soft breaks) — the
                # e2e runner's own normalization (password-reset spec's
                # tokenFromLog shape) before the extraction.
                raw = fh.read()
            normalized = raw.replace("=3D", "=").replace("=\n", "").replace(
                "=\r\n", ""
            )
            tokens = re.findall(
                r"verify-email\?token=([A-Za-z0-9_-]{20,})", normalized
            )
        except OSError:
            return None
        return tokens[-1] if tokens else None

    try:
        marker = os.path.getsize(args.backend_log)
    except OSError:
        marker = 0
    s.post(f"{api}/auth/verify-email/", json={"email": email}, timeout=15)
    token = None
    for _attempt in range(4):  # the console write's bounded retry
        token = _tail_token(marker)
        if token is not None:
            break
        time.sleep(0.5)
    ok_confirm = False
    if token:
        rc = s.post(f"{api}/auth/verify-email/confirm/", json={"token": token}, timeout=15)
        ok_confirm = rc.status_code == 200
    if not step("verify-email", ok_confirm, f"token={'yes' if token else 'none'}"):
        return 1

    r = s.post(
        f"{api}/auth/login/",
        json={"email": email, "password": password},
        timeout=15,
    )
    login_body = r.json() if r.status_code < 500 else {}
    tok = (login_body.get("tokens") or {}).get("access") or login_body.get("access")
    if not step("register+login", r.status_code in (200, 201) and tok, f"status={r.status_code}"):
        return 1
    h = {"Authorization": f"Bearer {tok}"}

    # 2. create organisation — THE C-1 regression (500 pre-P14 under
    #    ledgersg_app: the CoA seed violated the RLS WITH CHECK)
    # Session-30 fixes (the session-29 findings): the M-1 gate now validates
    # formats — a real other-entities UEN (T + YY + 2 letters + 4 digits +
    # check letter) and a real M-form GST number (M + 8 digits + letter).
    yy = date.today().strftime("%y")
    digits = str(uuid.uuid4().int)
    uen = f"T{yy}LL{digits[-4:]}X"
    gst_no = f"M{digits[3:11]}K"
    r = s.post(
        f"{api}/organisations/",
        json={
            "name": f"RLS Smoke Org {run}",
            "uen": uen,
            "entity_type": "PRIVATE_LIMITED",
            "gst_registered": True,
            "gst_reg_number": gst_no,
            "gst_reg_date": date.today().isoformat(),
            "fy_start_month": 1,
            "base_currency": "SGD",
        },
        headers=h,
        timeout=30,
    )
    if not step(
        "create organisation (C-1)", r.status_code == 201,
        f"status={r.status_code} {r.text[:120] if r.status_code != 201 else ''}",
    ):
        return 1

    # 3. the org list must include it (NULL-context read — the §17 policy)
    r = s.get(f"{api}/organisations/", headers=h, timeout=15)
    orgs = r.json().get("data") or r.json().get("results") or []
    org = next((o for o in orgs if o.get("uen") == uen), None)
    if not step("org list includes new org", org is not None, f"status={r.status_code}"):
        return 1
    org_id = org["id"]

    # 4. contact
    r = s.post(
        f"{api}/{org_id}/invoicing/contacts/",
        json={
            "name": f"RLS Smoke Customer {run}",
            "contact_type": "CUSTOMER",
            "is_customer": True,
            "email": f"customer_{run}@example.com",
        },
        headers=h,
        timeout=15,
    )
    contact = r.json().get("id") or (r.json().get("data") or {}).get("id")
    if not step("create contact", r.status_code == 201 and contact, f"status={r.status_code}"):
        return 1

    # 5. accounts + tax codes (the CoA/GST seeds must exist — C-1's proof)
    # Session-30 fix (the session-29 lesson): the bank GL is 1100 — an
    # is_bank CHILD of the 1000 header — so it needs the is_bank filter
    # (the list defaults to top-level only; 1200 is Accounts RECEIVABLE,
    # not a bank account).
    r = s.get(f"{api}/{org_id}/accounts/?is_active=true", headers=h, timeout=15)
    accounts = (r.json().get("results") or [])
    revenue = next((a for a in accounts if a.get("code") == "4100"), None)
    r = s.get(f"{api}/{org_id}/accounts/?is_bank=true", headers=h, timeout=15)
    bank_accounts = (r.json().get("results") or [])
    bank_gl = next((a for a in bank_accounts if a.get("code") == "1100"), None) or (
        bank_accounts[0] if bank_accounts else None
    )
    if not step(
        "seeded CoA exists (4100 + bank GL)", revenue and bank_gl,
        f"count={len(accounts)}, bank={len(bank_accounts)}",
    ):
        return 1

    r = s.get(f"{api}/{org_id}/gst/tax-codes/?is_active=true", headers=h, timeout=15)
    codes = (r.json().get("results") or [])
    sr = next((c for c in codes if c.get("code") == "SR"), None)
    if not step("seeded tax codes exist (SR)", sr is not None, f"count={len(codes)}"):
        return 1

    # 6. invoice
    r = s.post(
        f"{api}/{org_id}/invoicing/documents/",
        json={
            "document_type": "SALES_INVOICE",
            "contact_id": contact,
            "issue_date": date.today().isoformat(),
            "reference": f"RLS-SMOKE-{run}",
            "lines": [
                {
                    "account_id": revenue["id"],
                    "description": "rls smoke line",
                    "quantity": "1.0000",
                    "unit_price": "100.00",
                    "tax_code_id": sr["id"],
                }
            ],
        },
        headers=h,
        timeout=30,
    )
    doc = r.json().get("id") or (r.json().get("data") or {}).get("id")
    if not step(
        "create invoice", r.status_code == 201 and doc,
        f"status={r.status_code} {r.text[:150] if r.status_code != 201 else ''}",
    ):
        return 1

    # 7. approve (posts the journal — RLS-covered writes)
    # Session-30 fix: the canonical approve path is the dedicated endpoint
    # (DRAFT -> APPROVED — the same path the e2e suite drives).
    r = s.post(f"{api}/{org_id}/invoicing/documents/{doc}/approve/", json={}, headers=h, timeout=30)
    if not step(
        "approve invoice (journal posts under RLS)", r.status_code == 200,
        f"status={r.status_code} {r.text[:150] if r.status_code >= 400 else ''}",
    ):
        return 1

    # 8. bank account + payment (allocate exactly the outstanding — H-1 cap)
    r = s.post(
        f"{api}/{org_id}/banking/bank-accounts/",
        json={
            "account_name": f"RLS Smoke Bank {run}",
            "bank_name": "Test Bank",
            "account_number": f"00{uuid.uuid4().hex[:8]}",
            "currency": "SGD",
            "gl_account": bank_gl["id"],
            "paynow_type": None,
            "paynow_id": None,
        },
        headers=h,
        timeout=15,
    )
    bank = r.json().get("id") or (r.json().get("data") or {}).get("id")
    if not step(
        "create bank account", r.status_code == 201 and bank,
        f"status={r.status_code} {r.text[:150] if r.status_code != 201 else ''}",
    ):
        return 1

    # the document total is asserted by the receive-payment response
    # itself (the P25 contract) — the local was dead since that change
    r = s.post(
        f"{api}/{org_id}/banking/payments/receive/",
        json={
            "contact_id": contact,
            "bank_account_id": bank,
            "payment_date": date.today().isoformat(),
            "amount": "109.00",
            "currency": "SGD",
            "payment_method": "BANK_TRANSFER",
            "allocations": [{"document_id": doc, "allocated_amount": "109.00"}],
        },
        headers=h,
        timeout=30,
    )
    if not step(
        "receive + allocate payment", r.status_code == 201,
        f"status={r.status_code} {r.text[:200] if r.status_code != 201 else ''}",
    ):
        return 1

    # 9. F5 return + compute
    # P193 in-step re-aim (report 1's H-1 / report 2's H-02): the
    # frequency binding — the org's own gst_filing_frequency (QUARTERLY
    # at creation) is THE pattern, so the smoke PROVES the typed
    # refusal first, then re-aligns the org through the settings PATCH
    # before the monthly create proceeds (the RLS-level proof of the
    # binding, the pytest-side twin of test_period_overlap_p193).
    month_start = date.today().replace(day=1).isoformat()
    r = s.post(
        f"{api}/{org_id}/gst/returns/",
        json={"filing_frequency": "MONTHLY", "start_date": month_start, "periods": 1},
        headers=h,
        timeout=30,
    )
    binding_refused = r.status_code == 400 and "filing_frequency_conflict" in r.text
    if not step(
        "F5 monthly refused on QUARTERLY org (P193 binding)",
        binding_refused,
        f"status={r.status_code} {r.text[:150] if not binding_refused else ''}",
    ):
        return 1
    r = s.patch(
        f"{api}/{org_id}/settings/",
        json={"gst_filing_frequency": "MONTHLY"},
        headers=h,
        timeout=30,
    )
    if not step(
        "org settings PATCH to MONTHLY (the P193 re-aim)",
        r.status_code == 200,
        f"status={r.status_code} {r.text[:150] if r.status_code != 200 else ''}",
    ):
        return 1
    r = s.post(
        f"{api}/{org_id}/gst/returns/",
        json={"filing_frequency": "MONTHLY", "start_date": month_start, "periods": 1},
        headers=h,
        timeout=30,
    )
    r = s.get(f"{api}/{org_id}/gst/returns/", headers=h, timeout=15)
    returns = r.json().get("results") or []
    ret = next((x for x in returns if x.get("period_start") == month_start), None)
    if not step("F5 return created", ret is not None, f"status={r.status_code}"):
        return 1
    r = s.post(
        f"{api}/{org_id}/gst/returns/{ret['id']}/?force=true",
        json={}, headers=h, timeout=30,
    )
    if not step(
        "F5 compute (ledger reads under RLS)", r.status_code == 200,
        f"status={r.status_code} {r.text[:150] if r.status_code >= 400 else ''}",
    ):
        return 1

    print(f"\n{sum(1 for _, ok, _ in STEPS if ok)}/{len(STEPS)} steps green as ledgersg_app")
    return 0 if all(ok for _, ok, _ in STEPS) else 1


if __name__ == "__main__":
    sys.exit(main())
