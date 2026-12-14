#!/usr/bin/env python3
"""P207 — the app-role MFA-policy HTTP regression (audit 4's R8-H3's own
named row): "Add an app-role HTTP regression using a non-privileged
listed role and an expired enrolment window for both login and refresh."

Against a live backend ALREADY RUNNING with DB_USER=ledgersg_app (the
rls_smoke convention — the documented production runtime role):

    DB_USER=ledgersg_app DB_PASSWORD=<secret> \
        python manage.py runserver 127.0.0.1:8001 --noreload \
        --settings=config.settings.development

then:

    python scripts/mfa_app_role_regression.py --base http://127.0.0.1:8001

The flow (every step under the app role — the RLS posture the audit's
fail-open lived in):

  1. register → verify-email (the console-log token channel, the
     rls_smoke self-contained tail-grep) → login (the fresh actor has
     no bindings — passes);
  2. create the org (the C-1 shape) → PUT the MFA policy knob listing
     the owner's role (the P157 policy save stamps the 14-day window —
     the factor-less owner stays within-window: the grandfather);
  3. mint a refresh token (the rotation credential for step 6);
  4. back-date the actor's mfa_enrolment_deadline (direct DB access —
     the dev superuser credentials from DB_* env or the dev .env; the
     ONLY step that touches the DB directly, the setup the API cannot
     reach);
  5. POST /auth/login/ with the CORRECT password → the typed 400
     ``mfa_enrolment_required`` — THE REGRESSION: pre-P207 the
     RLS-invisible consult returned no bindings under ledgersg_app and
     the login PASSED (the fail-open the audit traced);
  6. POST /auth/refresh/ with the minted refresh token → the same
     typed refusal (the stale-session seam the audit names).

Exits non-zero on the first contract break. Deterministic idempotency:
each run mints a unique email/uen (the P75 probe-domain convention —
GC-collectable by construction).
"""

import argparse
import os
import re
import sys
import time
import uuid
from datetime import date, timedelta

import requests

STEPS = []


def step(name: str, ok: bool, detail: str = "") -> bool:
    STEPS.append((name, ok, detail))
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] {name}" + (f" — {detail}" if detail else ""))
    return ok


def _tail_token(log_path: str, marker: int) -> str | None:
    try:
        size = os.path.getsize(log_path)
        if size <= marker:
            return None
        with open(log_path, encoding="utf-8", errors="replace") as fh:
            fh.seek(max(marker, 0))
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


def _backdate_deadline(email: str) -> bool:
    """The setup the API cannot reach: back-date the actor's enrolment
    window (the audit's expired-window shape). Connects as the dev
    superuser — the schema-loading role — from DB_* env or the dev .env.
    """
    import psycopg

    db = os.environ.get("DB_NAME", "ledgersg_dev")
    host = os.environ.get("DB_HOST", "127.0.0.1")
    port = os.environ.get("DB_PORT", "5432")
    user = os.environ.get("DB_SUPERUSER", "ledgersg")
    password = os.environ.get("DB_PASSWORD") or _dev_env_password()
    if not password:
        print("[FAIL] backdate — no superuser credential (DB_PASSWORD)")
        return False
    conn = psycopg.connect(
        host=host, port=port, dbname=db, user=user, password=password
    )
    try:
        with conn.transaction():
            conn.execute(
                "UPDATE core.app_user SET mfa_enrolment_deadline = %s "
                "WHERE email = %s",
                (date.today() - timedelta(days=1), email),
            )
    finally:
        conn.close()
    return True


def _dev_env_password() -> str | None:
    """The dev .env's DB_PASSWORD (the schema-loading superuser's own
    credential — the sandbox convention; never printed)."""
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (
        os.path.join(here, "..", "apps", "backend", ".env"),
        os.path.join(here, "..", ".env"),
    ):
        if os.path.exists(cand):
            with open(cand, encoding="utf-8") as fh:
                for line in fh:
                    if line.startswith("DB_PASSWORD="):
                        return line.strip().split("=", 1)[1]
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8001")
    ap.add_argument(
        "--backend-log",
        default="/tmp/backend_8001_p207.log",
        help="the app-role server's stdout log (the token channel)",
    )
    args = ap.parse_args()
    base = args.base.rstrip("/")
    api = f"{base}/api/v1"
    s = requests.Session()
    run = uuid.uuid4().hex[:8]

    # 0. health — the app-role posture itself
    r = s.get(f"{api}/health/", timeout=10)
    if not step("health (app-role server)", r.status_code == 200):
        return 1

    # 1. register → VERIFY → login (the rls_smoke channel verbatim)
    email = f"mfa_regr_{run}@ledgersg.example.sg"
    password = f"reg-{run}-pass12"
    r = s.post(
        f"{api}/auth/register/",
        json={"full_name": "MFA Regression", "email": email, "password": password},
        timeout=15,
    )
    if not step("register", r.status_code in (200, 201), f"status={r.status_code}"):
        return 1
    try:
        marker = os.path.getsize(args.backend_log)
    except OSError:
        marker = 0
    s.post(f"{api}/auth/verify-email/", json={"email": email}, timeout=15)
    token = None
    for _attempt in range(4):
        token = _tail_token(args.backend_log, marker)
        if token is not None:
            break
        time.sleep(0.5)
    ok_confirm = False
    if token:
        rc = s.post(
            f"{api}/auth/verify-email/confirm/", json={"token": token}, timeout=15
        )
        ok_confirm = rc.status_code == 200
    if not step("verify-email", ok_confirm, f"token={'yes' if token else 'none'}"):
        return 1

    r = s.post(
        f"{api}/auth/login/", json={"email": email, "password": password}, timeout=15
    )
    body = r.json() if r.status_code < 500 else {}
    access = (body.get("tokens") or {}).get("access") or body.get("access")
    refresh = (body.get("tokens") or {}).get("refresh") or body.get("refresh")
    if not step("login (no bindings — passes)", r.status_code == 200 and access):
        return 1

    h = {"Authorization": f"Bearer {access}"}

    # 2. create the org → the MFA policy knob listing the owner's role
    digits = str(uuid.uuid4().int)
    uen = f"T{date.today().strftime('%y')}LL{digits[-4:]}X"
    r = s.post(
        f"{api}/organisations/",
        json={
            "name": f"MFA Regression Org {run}",
            "uen": uen,
            "entity_type": "PRIVATE_LIMITED",
            "fy_start_month": 1,
            "base_currency": "SGD",
        },
        headers=h,
        timeout=20,
    )
    if not step("create org (the C-1 shape under the app role)", r.status_code == 201):
        return 1
    org_id = r.json().get("id")

    r = s.put(
        f"{api}/{org_id}/settings/policies/require_mfa_for_roles/",
        json={"roles": ["Owner"]},
        headers=h,
        timeout=15,
    )
    if not step(
        "the policy knob lists the Owner role (the P157 save)",
        r.status_code in (200, 201),
        f"status={r.status_code}",
    ):
        return 1

    # the within-window control: the P157 save stamped the 14-day
    # grandfather — the factor-less owner still logs in
    r = s.post(
        f"{api}/auth/login/", json={"email": email, "password": password}, timeout=15
    )
    body = r.json() if r.status_code < 500 else {}
    access2 = (body.get("tokens") or {}).get("access") or body.get("access")
    refresh2 = (body.get("tokens") or {}).get("refresh") or body.get("refresh")
    if not step(
        "within-window login (the grandfather passes)",
        r.status_code == 200 and access2,
    ):
        return 1
    if refresh2:
        refresh = refresh2

    # 3. back-date the window (the setup the API cannot reach)
    if not step(
        "back-date the enrolment window (direct DB, the superuser)",
        _backdate_deadline(email),
    ):
        return 1

    # 4. THE LOGIN REGRESSION — the correct password, the expired
    #    window, the listed role, under the app role: the typed refusal
    r = s.post(
        f"{api}/auth/login/", json={"email": email, "password": password}, timeout=15
    )
    body = r.json() if r.status_code < 500 else {}
    code = ((body.get("error") or {}) or {}).get("code") or ""
    # the P136 no-oracle doctrine: the enrolment refusal renders
    # through the existing ValidationError envelope as 401 (the typed
    # code is the contract, never the bare status)
    ok_login_refusal = (
        r.status_code == 401 and code == "mfa_enrolment_required"
    )
    if not step(
        "EXPIRED-WINDOW login REFUSES (the R8-H3 regression)",
        ok_login_refusal,
        f"status={r.status_code} code={code!r}",
    ):
        return 1

    # 5. THE REFRESH REGRESSION — the stale session cannot outlive the
    #    window (the rotation consults the same binding)
    r = s.post(f"{api}/auth/refresh/", json={"refresh": refresh}, timeout=15)
    body = r.json() if r.status_code < 500 else {}
    code = ((body.get("error") or {}) or {}).get("code") or ""
    ok_refresh_refusal = code == "mfa_enrolment_required"
    if not step(
        "EXPIRED-WINDOW refresh REFUSES (the stale-token seam)",
        ok_refresh_refusal,
        f"status={r.status_code} code={code!r}",
    ):
        return 1

    print(
        "\nMFA app-role regression: "
        f"{sum(1 for _, ok, _ in STEPS if ok)}/{len(STEPS)} steps green"
    )
    return 0 if all(ok for _, ok, _ in STEPS) else 1


if __name__ == "__main__":
    sys.exit(main())
