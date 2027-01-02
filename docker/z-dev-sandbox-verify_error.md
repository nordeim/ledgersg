Please meticulously plan to review the error below and advise the fix. OS is Debian SID.
All files referenced below are relative to the codebase at current project folder which is sync to the GitHub repo `https://github.com/nordeim/ledgersg`

$ sudo docker ps
CONTAINER ID   IMAGE                        COMMAND                  CREATED          STATUS                    PORTS                                NAMES
77bba825e325   ledgersg-z-dev-sandbox-web   "docker-entrypoint.s…"   18 minutes ago   Up 17 minutes (healthy)   127.0.0.1:3000->3000/tcp             z_sandbox_web
ba4ff51af396   ledgersg-z-dev-sandbox-api   "docker-entrypoint.s…"   18 minutes ago   Up 17 minutes (healthy)   5432/tcp, 127.0.0.1:8000->8000/tcp   z_sandbox_api
6ca0c9803c6e   postgres:17-trixie           "docker-entrypoint.s…"   18 minutes ago   Up 18 minutes (healthy)   127.0.0.1:5432->5432/tcp             z_sandbox_db
a77dcb924d3a   redis:7-alpine               "docker-entrypoint.s…"   18 minutes ago   Up 18 minutes (healthy)   127.0.0.1:6379->6379/tcp             z_sandbox_redis

$ chmod +x /home/project/Ledger-SG/docker/z-dev-sandbox-verify.sh
/home/project/Ledger-SG/docker/z-dev-sandbox-verify.sh            # all 7 checks
/home/project/Ledger-SG/docker/z-dev-sandbox-verify.sh --no-start  # probe forwarder only

== 1. schema rung (expect 1.2.109) ==
  PASS  ledgersg_dev: core.schema_rung_history = 1.2.109
  PASS  test_ledgersg_dev: core.schema_rung_history = 1.2.109

== 1b. rung ladder integrity (core.schema_rung_history, ledgersg_dev) ==
  ----  rows=27 distinct=27 newest(applied_at)=1.2.109 newest(numeric)=1.2.109 oldest(numeric)=1.2.83
  PASS  no duplicate rungs (27 rows, 27 distinct versions)
  PASS  latest rung by applied_at = 1.2.109
  PASS  oldest rung (numeric) = 1.2.83
  ----  head: 1.2.83 @ 2027-01-02 08:44:39.399504+00
  ----  head: 1.2.84 @ 2027-01-02 08:44:39.510308+00
  ----  head: 1.2.85 @ 2027-01-02 08:44:40.429069+00

== 2. first-boot chain (log line 'done — both dev') ==
  PASS  found: [02-test-db] done — both dev databases carry the SQL-First schema v1.2.109 (ledgersg_dev + test_ledgersg_dev), each veri

== 3. census (tables/policies per DB) ==
  ----  ledgersg_dev: 48/158  (tables/policies)
  PASS  census ledgersg_dev responded
  ----  test_ledgersg_dev: 48/158  (tables/policies)
  PASS  census test_ledgersg_dev responded

== 4. §8a  R2 / class K ==
  PASS  R2 holds: no /usr/bin/psql in z_sandbox_api
  PASS  class K holds: /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql is executable

== 5. redis loopback forwarder (127.0.0.1:6379) ==
  PASS  forwarder started and listening on 127.0.0.1:6379

== 6. /backup/RESTORE_RUNBOOK.md ==
Successfully copied 14.6kB (transferred 16.4kB) to z_sandbox_db:/backup/RESTORE_RUNBOOK.md
  PASS  copied /home/pete/backups/z_sandbox_archive/RESTORE_RUNBOOK.md -> z_sandbox_db:/backup/RESTORE_RUNBOOK.md

== 7. sanity check (expect 10/10) ==
Traceback (most recent call last):
  File "/home/project/Ledger-SG/docs/z_sandbox_sanity_check.py", line 50, in <module>
    import psycopg
ModuleNotFoundError: No module named 'psycopg'
  FAIL  sanity check exited 1

12 PASSED, 1 FAILED
  - sanity check exited 1

== 1. schema rung (expect 1.2.109) ==
  PASS  ledgersg_dev: core.schema_rung_history = 1.2.109
  PASS  test_ledgersg_dev: core.schema_rung_history = 1.2.109

== 1b. rung ladder integrity (core.schema_rung_history, ledgersg_dev) ==
  ----  rows=27 distinct=27 newest(applied_at)=1.2.109 newest(numeric)=1.2.109 oldest(numeric)=1.2.83
  PASS  no duplicate rungs (27 rows, 27 distinct versions)
  PASS  latest rung by applied_at = 1.2.109
  PASS  oldest rung (numeric) = 1.2.83
  ----  head: 1.2.83 @ 2027-01-02 08:44:39.399504+00
  ----  head: 1.2.84 @ 2027-01-02 08:44:39.510308+00
  ----  head: 1.2.85 @ 2027-01-02 08:44:40.429069+00

== 2. first-boot chain (log line 'done — both dev') ==
  PASS  found: [02-test-db] done — both dev databases carry the SQL-First schema v1.2.109 (ledgersg_dev + test_ledgersg_dev), each veri

== 3. census (tables/policies per DB) ==
  ----  ledgersg_dev: 48/158  (tables/policies)
  PASS  census ledgersg_dev responded
  ----  test_ledgersg_dev: 48/158  (tables/policies)
  PASS  census test_ledgersg_dev responded

== 4. §8a  R2 / class K ==
  PASS  R2 holds: no /usr/bin/psql in z_sandbox_api
  PASS  class K holds: /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql is executable

== 5. redis loopback forwarder (127.0.0.1:6379) ==
  PASS  forwarder already listening

== 6. /backup/RESTORE_RUNBOOK.md ==
Successfully copied 14.6kB (transferred 16.4kB) to z_sandbox_db:/backup/RESTORE_RUNBOOK.md
  PASS  copied /home/pete/backups/z_sandbox_archive/RESTORE_RUNBOOK.md -> z_sandbox_db:/backup/RESTORE_RUNBOOK.md

== 7. sanity check (expect 10/10) ==
Traceback (most recent call last):
  File "/home/project/Ledger-SG/docs/z_sandbox_sanity_check.py", line 50, in <module>
    import psycopg
ModuleNotFoundError: No module named 'psycopg'
  FAIL  sanity check exited 1

12 PASSED, 1 FAILED
  - sanity check exited 1

$ cat /home/project/Ledger-SG/docs/z_sandbox_sanity_check.py
#!/usr/bin/env python3
"""
z-Sandbox Mirror — Accounting Workflow Sanity Check Script

Purpose: Exercise the full accounting workflow through the public API
against a freshly redeployed z_sandbox mirror, before handing over to
human users. Each step asserts its own HTTP status and response shape,
and the script exits non-zero on the first failure.

Workflow:
  1. DB setup: create demo user, org, membership, revenue account, bank
     account directly in PostgreSQL (registration requires email
     verification which cannot be completed via API alone).
  2. Login: POST /api/v1/auth/login/ -> {tokens: {access, refresh}}
  3. List orgs: GET /api/v1/auth/organisations/ -> {results, count}
  4. Set default org: POST /api/v1/auth/set-default-org/
  5. Create contact: POST /api/v1/{org_id}/invoicing/contacts/
  6. Create invoice: POST /api/v1/{org_id}/invoicing/documents/
     (SALES_INVOICE with lines, tax_code SR)
  7. Approve invoice: POST /api/v1/{org_id}/invoicing/documents/{id}/approve/
  8. Receive payment: POST /api/v1/{org_id}/banking/payments/receive/
     (allocate full amount to the invoice)
  9. List GST returns: GET /api/v1/{org_id}/gst/returns/

Usage (from host, against the running mirror):
    sudo docker exec -w /repo/docs z_sandbox_api /opt/venv/bin/python \
        z_sandbox_sanity_check.py

Or from outside the container (if port 8000 is exposed):
    python3 z_sandbox_sanity_check.py --api http://127.0.0.1:8000

Exit codes:
    0 — all steps passed
    1 — one or more steps failed
    2 — environment error (DB/container unreachable)
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import secrets
import sys
import uuid
from dataclasses import dataclass
from typing import Any

import psycopg
import requests

# ── Defaults ──────────────────────────────────────────────────────────
API_BASE_DEFAULT = "http://127.0.0.1:8000"
DB_HOST_DEFAULT = "127.0.0.1"
DB_PORT_DEFAULT = "5432"
DB_NAME_DEFAULT = "ledgersg_dev"
DB_USER_DEFAULT = "ledgersg"
DB_PASSWORD_DEFAULT = "ledgersg_secret_to_change"

DEMO_EMAIL = "demo@ledgersg.sg"
DEMO_PASSWORD = "demo1234pass"   # 12 chars, satisfies min_length=12 (the tunnel-UAT canonical)


def _django_password_hash(password: str, iterations: int = 1_200_000) -> str:
    """pbkdf2_sha256 in Django's encoder format, stdlib-only (the
    script runs on hosts without the backend venv; planted hash and
    DEMO_PASSWORD can never drift apart again — the pre-fix shape
    planted a fixed literal while the login step read DEMO_PASSWORD,
    so any password change failed login silently). Django's
    check_password derives the digest over the SALT STRING's own
    bytes (salt.encode()), so the salt must feed pbkdf2 exactly as it
    is stored in the format field."""
    salt = base64.b64encode(secrets.token_bytes(12)).decode()
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iterations)
    return "pbkdf2_sha256$%d$%s$%s" % (
        iterations,
        salt,
        base64.b64encode(digest).decode(),
    )
DEMO_FULL_NAME = "Demo Operator"
DEMO_ORG_NAME = "Demo Organisation"
DEMO_ORG_UEN = "DEMO12345A"


@dataclass
class StepResult:
    name: str
    passed: bool
    detail: str
    status_code: int | None = None


class SanityCheck:
    def __init__(
        self,
        api_base: str,
        db_host: str,
        db_port: str,
        db_name: str,
        db_user: str,
        db_password: str,
        verbose: bool = True,
    ):
        self.api_base = api_base.rstrip("/")
        self.db_host = db_host
        self.db_port = db_port
        self.db_name = db_name
        self.db_user = db_user
        self.db_password = db_password
        self.verbose = verbose
        self.results: list[StepResult] = []
        self.access_token: str | None = None
        self.org_id: str | None = None
        self.contact_id: str | None = None
        self.document_id: str | None = None
        self.payment_id: str | None = None
        self.failed = False

    # ── helpers ───────────────────────────────────────────────────────
    def log(self, message: str) -> None:
        if self.verbose:
            print(message)

    def record(self, name: str, passed: bool, detail: str, status_code: int | None = None) -> None:
        self.results.append(StepResult(name, passed, detail, status_code))
        if passed:
            self.log(f"  [PASS] {name}: {detail}")
        else:
            self.log(f"  [FAIL] {name}: {detail}")
            self.failed = True

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.access_token}", "Content-Type": "application/json"}

    def _api(self, method: str, path: str, payload: dict | None = None) -> requests.Response:
        url = f"{self.api_base}{path}"
        return requests.request(
            method, url, headers=self._headers(), json=payload, timeout=30
        )

    # ── step 1: DB setup ─────────────────────────────────────────────
    def step_db_setup(self) -> None:
        name = "DB setup (user + org + account + bank account)"
        try:
            conn = psycopg.connect(
                host=self.db_host,
                port=self.db_port,
                dbname=self.db_name,
                user=self.db_user,
                password=self.db_password,
            )
            conn.autocommit = True
            with conn.cursor() as cur:
                # Get existing SR tax code (system, org_id IS NULL) that is effective on the invoice date
                cur.execute(
                    """
                    SELECT id FROM gst.tax_code
                    WHERE code = 'SR' AND org_id IS NULL
                      AND effective_from <= DATE '2026-01-15'
                      AND (effective_to IS NULL OR effective_to >= DATE '2026-01-15')
                    ORDER BY effective_from DESC
                    LIMIT 1
                    """
                )
                tax_code_row = cur.fetchone()
                if not tax_code_row:
                    self.record(name, False, "SR tax code not found in gst.tax_code")
                    return
                tax_code_id = str(tax_code_row[0])

                # Get Owner role id
                cur.execute("SELECT id FROM core.role WHERE name = 'Owner' LIMIT 1")
                role_row = cur.fetchone()
                if not role_row:
                    self.record(name, False, "Owner role not found")
                    return
                role_id = str(role_row[0])

                # Get SGD currency
                cur.execute("SELECT code FROM core.currency WHERE code = 'SGD'")
                cur.fetchone()  # SGD exists per census

                # Create demo org (if not exists)
                cur.execute(
                    """
                    INSERT INTO core.organisation (id, name, uen, entity_type, gst_registered, gst_reg_number, gst_reg_date, gst_scheme, gst_filing_frequency, is_active, created_at, updated_at)
                    VALUES (gen_random_uuid(), %s, %s, 'PRIVATE_LIMITED', TRUE, 'DEMO-GST-123', '2026-01-01', 'standard', 'quarterly', TRUE, now(), now())
                    ON CONFLICT (uen) DO UPDATE SET name = EXCLUDED.name, is_active = TRUE
                    RETURNING id
                    """,
                    (DEMO_ORG_NAME, DEMO_ORG_UEN),
                )
                org_row = cur.fetchone()
                self.org_id = str(org_row[0])

                # Create demo user (if not exists)
                cur.execute(
                    """
                    INSERT INTO core.app_user (id, email, password, full_name, is_active, is_staff, is_superuser, email_verified_at, mfa_enrolment_deadline, created_at, updated_at)
                    VALUES (gen_random_uuid(), %s, %s, %s, TRUE, FALSE, FALSE, now(), now() + interval '14 days', now(), now())
                    ON CONFLICT (email) DO UPDATE SET password = EXCLUDED.password, is_active = TRUE, email_verified_at = now(), mfa_enrolment_deadline = now() + interval '14 days'
                    RETURNING id
                    """,
                    (
                        DEMO_EMAIL,
                        _django_password_hash(DEMO_PASSWORD),
                        DEMO_FULL_NAME,
                    ),
                )
                user_row = cur.fetchone()
                user_id = str(user_row[0])

                # Create membership (Owner role). is_default is conditional:
                # uq_user_organisation_one_default (partial unique, one
                # default per user) silently swallowed the WHOLE row via the
                # blanket ON CONFLICT DO NOTHING when the user already had a
                # default (the 2026-12-25 validation round's live find — on
                # a bootstrap-substrate volume every org-scoped step 403'd
                # with no membership row). The conflict target narrows to the
                # (user_id, org_id) key — the honest re-run idempotence —
                # while the default conflict class no longer eats the row.
                cur.execute(
                    """
                    INSERT INTO core.user_organisation (id, user_id, org_id, role_id, is_default, accepted_at, accepted_by, created_at, updated_at)
                    VALUES (
                        gen_random_uuid(), %s, %s, %s,
                        NOT EXISTS (
                            SELECT 1 FROM core.user_organisation
                            WHERE user_id = %s AND is_default
                        ),
                        now(), %s, now(), now()
                    )
                    ON CONFLICT (user_id, org_id) DO NOTHING
                    """,
                    (user_id, self.org_id, role_id, user_id, user_id),
                )

                # Create revenue account (4000 Sales Revenue)
                cur.execute(
                    """
                    INSERT INTO coa.account (id, org_id, code, name, account_type, account_type_id, currency, is_system, is_header, is_active, created_at, updated_at)
                    VALUES (gen_random_uuid(), %s, '4000', 'Sales Revenue', 'Revenue', 4, 'SGD', FALSE, FALSE, TRUE, now(), now())
                    ON CONFLICT (org_id, code) DO UPDATE SET name = EXCLUDED.name, is_active = TRUE
                    RETURNING id
                    """,
                    (self.org_id,),
                )
                revenue_row = cur.fetchone()
                revenue_account_id = str(revenue_row[0])

                # Create bank GL account (asset, bank type)
                cur.execute(
                    """
                    INSERT INTO coa.account (id, org_id, code, name, account_type, account_type_id, currency, is_system, is_header, is_bank, is_active, created_at, updated_at)
                    VALUES (gen_random_uuid(), %s, '1000', 'Bank - Demo Operating', 'Asset', 1, 'SGD', FALSE, FALSE, TRUE, TRUE, now(), now())
                    ON CONFLICT (org_id, code) DO UPDATE SET name = EXCLUDED.name, is_active = TRUE
                    RETURNING id
                    """,
                    (self.org_id,),
                )
                gl_account_row = cur.fetchone()
                gl_account_id = str(gl_account_row[0])

                # Create bank account
                cur.execute(
                    """
                    INSERT INTO banking.bank_account (id, org_id, account_name, bank_name, account_number, currency, gl_account_id, is_default, is_active, opening_balance, created_at, updated_at)
                    VALUES (gen_random_uuid(), %s, 'Demo Operating Account', 'Demo Bank', '1234567890', 'SGD', %s, TRUE, TRUE, 0, now(), now())
                    ON CONFLICT (org_id, account_number) DO UPDATE SET account_name = EXCLUDED.account_name, is_active = TRUE
                    RETURNING id
                    """,
                    (self.org_id, gl_account_id),
                )
                bank_row = cur.fetchone()
                bank_account_id = str(bank_row[0])

                # Create AR and AP control accounts (needed for contact creation + invoice approval)
                for acct_code, acct_name, acct_type, acct_type_id in [
                    ("1200", "Accounts Receivable", "Asset", 1),
                    ("2100", "Accounts Payable", "Liability", 2),
                ]:
                    cur.execute(
                        """
                        INSERT INTO coa.account (id, org_id, code, name, account_type, account_type_id, currency, is_system, is_header, is_control, is_active, created_at, updated_at)
                        VALUES (gen_random_uuid(), %s, %s, %s, %s, %s, 'SGD', TRUE, FALSE, TRUE, TRUE, now(), now())
                        ON CONFLICT (org_id, code) DO UPDATE SET name = EXCLUDED.name, is_control = TRUE, is_active = TRUE
                        """,
                        (self.org_id, acct_code, acct_name, acct_type, acct_type_id),
                    )

                # Create fiscal year + open period covering the invoice date (2026-01-15)
                cur.execute(
                    """
                    INSERT INTO core.fiscal_year (id, org_id, label, start_date, end_date, is_closed, is_locked, created_at, updated_at)
                    VALUES (gen_random_uuid(), %s, 'FY2026', '2026-01-01', '2026-12-31', FALSE, FALSE, now(), now())
                    ON CONFLICT (org_id, label) DO UPDATE SET is_closed = FALSE, is_locked = FALSE
                    RETURNING id
                    """,
                    (self.org_id,),
                )
                fy_row = cur.fetchone()
                fy_id = str(fy_row[0])
                cur.execute(
                    """
                    INSERT INTO core.fiscal_period (id, fiscal_year_id, org_id, period_number, label, start_date, end_date, is_open, is_adjustment, created_at, updated_at)
                    VALUES (gen_random_uuid(), %s, %s, 1, 'January 2026', '2026-01-01', '2026-01-31', TRUE, FALSE, now(), now())
                    ON CONFLICT (org_id, start_date, end_date) DO UPDATE SET is_open = TRUE, is_adjustment = FALSE
                    """,
                    (fy_id, self.org_id),
                )

                # Create document sequences for SALES_INVOICE, JOURNAL_ENTRY and PAYMENT_RECEIVED
                for doc_type, prefix in [
                    ("SALES_INVOICE", "INV"),
                    ("JOURNAL_ENTRY", "JE"),
                    ("PAYMENT_RECEIVED", "PYR"),
                ]:
                    cur.execute(
                        """
                        INSERT INTO core.document_sequence (id, org_id, document_type, prefix, next_number, padding, fiscal_year_reset, created_at, updated_at)
                        VALUES (gen_random_uuid(), %s, %s, %s, 1, 5, FALSE, now(), now())
                        ON CONFLICT (org_id, document_type) DO NOTHING
                        """,
                        (self.org_id, doc_type, prefix),
                    )

                # Create GST control accounts (needed for GST-registered org approve)
                for acct_code, acct_name, acct_type, acct_type_id in [
                    ("2600", "GST Output Tax", "Liability", 2),
                    ("2601", "GST Input Tax", "Asset", 1),
                ]:
                    cur.execute(
                        """
                        INSERT INTO coa.account (id, org_id, code, name, account_type, account_type_id, currency, is_system, is_header, is_control, is_active, created_at, updated_at)
                        VALUES (gen_random_uuid(), %s, %s, %s, %s, %s, 'SGD', TRUE, FALSE, TRUE, TRUE, now(), now())
                        ON CONFLICT (org_id, code) DO UPDATE SET name = EXCLUDED.name, is_control = TRUE, is_active = TRUE
                        """,
                        (self.org_id, acct_code, acct_name, acct_type, acct_type_id),
                    )

                # Store IDs for later steps (write to a temp file for the API steps)
                conn.close()

            # Save context for API steps
            self._context = {
                "org_id": self.org_id,
                "tax_code_id": tax_code_id,
                "revenue_account_id": revenue_account_id,
                "bank_account_id": bank_account_id,
            }
            self.record(
                name,
                True,
                f"org={self.org_id} user={DEMO_EMAIL} account={revenue_account_id} bank={bank_account_id} tax_code={tax_code_id}",
            )
        except Exception as exc:  # noqa: BLE001
            self.record(name, False, f"{type(exc).__name__}: {exc}")
            return

    # ── step 2: login ────────────────────────────────────────────────
    def step_login(self) -> None:
        name = "Login (POST /api/v1/auth/login/)"
        try:
            resp = requests.post(
                f"{self.api_base}/api/v1/auth/login/",
                json={"email": DEMO_EMAIL, "password": DEMO_PASSWORD},
                timeout=30,
            )
            if resp.status_code != 200:
                self.record(name, False, f"HTTP {resp.status_code}: {resp.text[:200]}", resp.status_code)
                return
            body = resp.json()
            tokens = body.get("tokens", {})
            self.access_token = tokens.get("access")
            if not self.access_token:
                self.record(name, False, "no access token in response")
                return
            self.record(name, True, f"access token received (len={len(self.access_token)})", resp.status_code)
        except Exception as exc:  # noqa: BLE001
            self.record(name, False, f"{type(exc).__name__}: {exc}")

    # ── step 3: list orgs ────────────────────────────────────────────
    def step_list_orgs(self) -> None:
        name = "List organisations (GET /api/v1/auth/organisations/)"
        try:
            resp = self._api("GET", "/api/v1/auth/organisations/")
            if resp.status_code != 200:
                self.record(name, False, f"HTTP {resp.status_code}: {resp.text[:200]}", resp.status_code)
                return
            body = resp.json()
            results = body.get("results", [])
            count = body.get("count", 0)
            found = any(r.get("org", {}).get("id") == self.org_id for r in results)
            if not found:
                self.record(name, False, f"demo org {self.org_id} not in results (count={count})")
                return
            self.record(name, True, f"{count} org(s), demo org found", resp.status_code)
        except Exception as exc:  # noqa: BLE001
            self.record(name, False, f"{type(exc).__name__}: {exc}")

    # ── step 4: create new org/tenant (POST /api/v1/organisations/) ──
    def step_create_org(self) -> None:
        name = "Create new org/tenant (POST /api/v1/organisations/)"
        try:
            import time
            unique_uen = f"1{int(time.time()) % 100000000:08d}X"
            payload = {
                "name": "Demo Tenant Two",
                "uen": unique_uen,
                "entity_type": "PRIVATE_LIMITED",
                "gst_registered": False,
            }
            resp = self._api("POST", "/api/v1/organisations/", payload)
            if resp.status_code != 201:
                self.record(name, False, f"HTTP {resp.status_code}: {resp.text[:300]}", resp.status_code)
                return
            body = resp.json()
            self.new_org_id = body.get("id")
            if not self.new_org_id:
                self.record(name, False, "no org id in response")
                return
            self.record(
                name,
                True,
                f"new org created id={self.new_org_id} uen={unique_uen}",
                resp.status_code,
            )
        except Exception as exc:  # noqa: BLE001
            self.record(name, False, f"{type(exc).__name__}: {exc}")

    # ── step 5: set default org (POST /api/v1/auth/set-default-org/) ──
    def step_set_default_org(self) -> None:
        name = "Set default org (POST /api/v1/auth/set-default-org/)"
        try:
            resp = self._api("POST", "/api/v1/auth/set-default-org/", {"org_id": self.org_id})
            if resp.status_code not in (200, 204):
                self.record(name, False, f"HTTP {resp.status_code}: {resp.text[:200]}", resp.status_code)
                return
            # The full-tax-invoice gate (>S$1,000 incl. GST) requires the
            # supplier's address; the OrganisationCreateSerializer takes no
            # address fields (UPDATE-only) — land it through the org PATCH,
            # the same idempotent shape the substrate bootstrap's step-2
            # rides. Without it the approve step answers the typed 400 and
            # the receive-payment step cascades (allocation refuses DRAFT).
            patch = self._api(
                "PATCH", f"/api/v1/{self.org_id}/", {"address_line_1": "1 Raffles Place, Singapore"}
            )
            if patch.status_code != 200:
                self.record(
                    name, False,
                    f"address PATCH HTTP {patch.status_code}: {patch.text[:200]}",
                    patch.status_code,
                )
                return
            self.record(
                name, True,
                f"default org set to {self.org_id} + supplier address landed",
                resp.status_code,
            )
        except Exception as exc:  # noqa: BLE001
            self.record(name, False, f"{type(exc).__name__}: {exc}")

    # ── step 6: create contact ───────────────────────────────────────
    def step_create_contact(self) -> None:
        name = "Create contact (POST /api/v1/{org_id}/invoicing/contacts/)"
        try:
            # First check if a contact with our UEN already exists (idempotent re-run)
            list_resp = self._api("GET", f"/api/v1/{self.org_id}/invoicing/contacts/?search=Acme+Trading")
            if list_resp.status_code == 200:
                existing = list_resp.json().get("results", [])
                if existing:
                    self.contact_id = existing[0].get("id")
                    self.record(
                        name,
                        True,
                        f"contact already exists id={self.contact_id} (re-used)",
                        list_resp.status_code,
                    )
                    return

            payload = {
                "name": "Acme Trading Pte Ltd",
                "company_name": "Acme Trading Pte Ltd",
                "email": "billing@acme.example.sg",
                "phone": "+65 6123 4567",
                "address_line_1": "123 Robinson Road",
                "city": "Singapore",
                "postal_code": "068910",
                "country": "SG",
                "uen": "12345678W",
                "is_customer": True,
                "is_supplier": False,
                "gst_reg_number": "GST-12345678",
                "is_gst_registered": True,
            }
            path = f"/api/v1/{self.org_id}/invoicing/contacts/"
            resp = self._api("POST", path, payload)
            if resp.status_code != 201:
                self.record(name, False, f"HTTP {resp.status_code}: {resp.text[:300]}", resp.status_code)
                return
            body = resp.json()
            self.contact_id = body.get("id")
            if not self.contact_id:
                self.record(name, False, "no contact id in response")
                return
            self.record(name, True, f"contact created id={self.contact_id}", resp.status_code)
        except Exception as exc:  # noqa: BLE001
            self.record(name, False, f"{type(exc).__name__}: {exc}")

    # ── step 6: create invoice ───────────────────────────────────────
    def step_create_invoice(self) -> None:
        name = "Create sales invoice (POST /api/v1/{org_id}/invoicing/documents/)"
        try:
            if not self.contact_id:
                self.record(name, False, "no contact id (previous step failed)")
                return
            ctx = getattr(self, "_context", {})

            # Always create a fresh invoice with a unique reference (idempotent re-run safe)
            import time
            unique_ref = f"INV-DEMO-{int(time.time())}"

            payload = {
                "document_type": "SALES_INVOICE",
                "supply_class": "STANDARD",
                "contact_id": self.contact_id,
                "issue_date": "2026-01-15",
                "due_date": "2026-02-15",
                "reference": unique_ref,
                "notes": "Sanity check invoice",
                "lines": [
                    {
                        "account_id": ctx["revenue_account_id"],
                        "description": "Consulting services — January 2026",
                        "quantity": "2.0000",
                        "unit_price": "500.0000",
                        "tax_code_id": ctx["tax_code_id"],
                        "discount_pct": "0.00",
                    },
                    {
                        "account_id": ctx["revenue_account_id"],
                        "description": "Advisory services — February 2026",
                        "quantity": "1.0000",
                        "unit_price": "300.0000",
                        "tax_code_id": ctx["tax_code_id"],
                        "discount_pct": "0.00",
                    },
                ],
            }
            path = f"/api/v1/{self.org_id}/invoicing/documents/"
            resp = self._api("POST", path, payload)
            if resp.status_code != 201:
                self.record(name, False, f"HTTP {resp.status_code}: {resp.text[:300]}", resp.status_code)
                return
            body = resp.json()
            self.document_id = body.get("id")
            if not self.document_id:
                self.record(name, False, "no document id in response")
                return
            total = body.get("total_incl_gst") or body.get("total") or "n/a"
            self.record(
                name,
                True,
                f"invoice created id={self.document_id} total_incl_gst={total} ref={unique_ref}",
                resp.status_code,
            )
        except Exception as exc:  # noqa: BLE001
            self.record(name, False, f"{type(exc).__name__}: {exc}")

    # ── step 7: approve invoice ──────────────────────────────────────
    def step_approve_invoice(self) -> None:
        name = "Approve invoice (POST /api/v1/{org_id}/invoicing/documents/{id}/approve/)"
        try:
            if not self.document_id:
                self.record(name, False, "no document id (previous step failed)")
                return
            path = f"/api/v1/{self.org_id}/invoicing/documents/{self.document_id}/approve/"
            resp = self._api("POST", path, {})
            if resp.status_code not in (200, 204):
                self.record(name, False, f"HTTP {resp.status_code}: {resp.text[:300]}", resp.status_code)
                return
            self.record(name, True, f"invoice {self.document_id} approved", resp.status_code)
        except Exception as exc:  # noqa: BLE001
            self.record(name, False, f"{type(exc).__name__}: {exc}")

    # ── step 8: receive payment ──────────────────────────────────────
    def step_receive_payment(self) -> None:
        name = "Receive payment (POST /api/v1/{org_id}/banking/payments/receive/)"
        try:
            if not self.document_id or not self.contact_id:
                self.record(name, False, "missing document or contact id")
                return
            ctx = getattr(self, "_context", {})
            payload = {
                "contact_id": self.contact_id,
                "bank_account_id": ctx["bank_account_id"],
                "payment_date": "2026-01-31",
                "amount": "1300.0000",
                "currency": "SGD",
                "exchange_rate": "1.000000",
                "payment_method": "BANK_TRANSFER",
                "payment_reference": "SANITY-PAY-001",
                "notes": "Sanity check payment",
                "allocations": [
                    {
                        "document_id": self.document_id,
                        "allocated_amount": "1300.0000",
                    }
                ],
            }
            path = f"/api/v1/{self.org_id}/banking/payments/receive/"
            resp = self._api("POST", path, payload)
            if resp.status_code != 201:
                self.record(name, False, f"HTTP {resp.status_code}: {resp.text[:300]}", resp.status_code)
                return
            body = resp.json()
            self.payment_id = body.get("id")
            if not self.payment_id:
                self.record(name, False, "no payment id in response")
                return
            self.record(name, True, f"payment created id={self.payment_id}", resp.status_code)
        except Exception as exc:  # noqa: BLE001
            self.record(name, False, f"{type(exc).__name__}: {exc}")

    # ── step 9: list GST returns ─────────────────────────────────────
    def step_list_gst_returns(self) -> None:
        name = "List GST returns (GET /api/v1/{org_id}/gst/returns/)"
        try:
            resp = self._api("GET", f"/api/v1/{self.org_id}/gst/returns/")
            if resp.status_code != 200:
                self.record(name, False, f"HTTP {resp.status_code}: {resp.text[:200]}", resp.status_code)
                return
            body = resp.json()
            results = body.get("results", [])
            count = body.get("count", 0)
            self.record(name, True, f"{count} GST return(s) listed", resp.status_code)
        except Exception as exc:  # noqa: BLE001
            self.record(name, False, f"{type(exc).__name__}: {exc}")

    # ── run ──────────────────────────────────────────────────────────
    def run(self) -> int:
        print(f"=== z-Sandbox Sanity Check ===")
        print(f"API base: {self.api_base}")
        print(f"Demo user: {DEMO_EMAIL}")
        print()

        self.step_db_setup()
        if self.failed:
            self._report()
            return 1

        self.step_login()
        self.step_list_orgs()
        self.step_create_org()
        self.step_set_default_org()
        self.step_create_contact()
        self.step_create_invoice()
        self.step_approve_invoice()
        self.step_receive_payment()
        self.step_list_gst_returns()

        self._report()
        return 1 if self.failed else 0

    def _report(self) -> None:
        print()
        print("=== Results ===")
        passed = sum(1 for r in self.results if r.passed)
        failed = sum(1 for r in self.results if not r.passed)
        for r in self.results:
            mark = "PASS" if r.passed else "FAIL"
            print(f"  [{mark}] {r.name} — {r.detail}")
        print()
        print(f"Total: {len(self.results)} steps, {passed} passed, {failed} failed")
        if failed:
            print("RESULT: FAIL — one or more sanity-check steps did not pass.")
        else:
            print("RESULT: PASS — all sanity-check steps succeeded.")


def main() -> int:
    parser = argparse.ArgumentParser(description="z-Sandbox mirror accounting sanity check")
    parser.add_argument("--api", default=API_BASE_DEFAULT, help="API base URL")
    parser.add_argument("--db-host", default=DB_HOST_DEFAULT, help="Database host")
    parser.add_argument("--db-port", default=DB_PORT_DEFAULT, help="Database port")
    parser.add_argument("--db-name", default=DB_NAME_DEFAULT, help="Database name")
    parser.add_argument("--db-user", default=DB_USER_DEFAULT, help="Database user")
    parser.add_argument("--db-password", default=DB_PASSWORD_DEFAULT, help="Database password")
    parser.add_argument("--quiet", action="store_true", help="Reduce log output")
    args = parser.parse_args()

    check = SanityCheck(
        api_base=args.api,
        db_host=args.db_host,
        db_port=args.db_port,
        db_name=args.db_name,
        db_user=args.db_user,
        db_password=args.db_password,
        verbose=not args.quiet,
    )
    return check.run()


if __name__ == "__main__":
    sys.exit(main())

---

$ cat docker/docker-compose-z-dev-sandbox.yml
# P166 — the z-dev-sandbox mirror: a SECOND, fully-contained compose that
# reproduces the sandbox this repo is developed in (PG 17 + Redis + the
# backend venv + the web dev server), with the code and the COMPLETE
# dev/test schemas baked at BUILD time — so an independent host can run
# the same suites and validate the same results.
#
# P336 REFRESH (2026-12-31, remediation wave P336 item F6): the file is
# brought level with the four-service development sandbox that was built
# and proven on a bare host this session — PostgreSQL 17 on :5432 with
# BOTH databases (ledgersg_dev + test_ledgersg_dev) loaded from
# apps/backend/database_schema.sql (48 tables / 158 RLS policies), Redis
# 7 on :6379, the backend venv serving the development settings on
# :8000, and `npm run dev` serving the web app on :3000. No service,
# port, container-name, volume or environment SEMANTIC changed: this is
# a testing/development/demo environment ON PURPOSE (DEBUG on, the Django
# dev server, the Next dev server, the demo credentials) and stays that
# way — the public mirror https://ledgersg.jesspete.shop /
# https://ledgersg-api.jesspete.shop is this same dev stack behind a
# Cloudflare Tunnel (docker/readme_cloudflare_tunnel_config.md).
#
# Differences from apps/backend/docker-compose.yml (the P110 production
# stack — backend-only, code bind-mounted, schema via initdb):
#   - FOUR services: db (PG 17 — postgres:17-trixie, the same digest as the
#     P110 stack since its P179 alignment; the "P110 pins PG 16" note is
#     retired) + redis + api (the venv image, code COPIED at build) + web
#     (Next dev server, code COPIED at build). The image IS the repo at
#     build time — `up --build` on a fresh clone deploys the current code
#     automatically. The repo root is ADDITIONALLY mounted read-only at
#     /repo (api+web) and /repo-scripts (api) since P170 — the suites'
#     repo-relative tests need the monorepo layout (see the service notes).
#   - The dev + test databases BOTH load the full schema through the
#     initdb chain (the P62 both-databases doctrine; the chain's
#     02-test-db.sh verifies BOTH databases fail-closed at the current
#     census) and the app role lands the same way the sandbox's setup
#     scripts do. P332: the schema file carries a populated-database
#     GUARD — a load over a populated database refuses unless
#     `-v ledgersg_force_reload=1`; initdb loads FRESH databases only and
#     is unaffected. A STALE volume (an older schema rung) is flagged by
#     the health probes / the runner's census gate: apply the current
#     rung host-side (python3 scripts/apply_p332_rung.py, both databases)
#     or wipe the volumes (down -v) and let initdb reload the file.
#   - The dev-sandbox settings (config.settings.development) — DEBUG on,
#     the dev secrets from the environment block below, the same posture
#     as the sandbox's own .env. The api image carries NO .env file
#     (dockerignored), so the `environment:` block is the ONLY env layer
#     the settings read — every variable it does not name takes the
#     code default (docker/env_settings_explained.md lists them all).
#   - Purpose: TEST MIRRORING + the demo mirror, never production
#     serving. The ports bind loopback by default; a CI host or the
#     tunnel host publishes them deliberately through the *_BIND knobs.
#
# Ports mirror the native sandbox exactly (docs/DEPLOYMENT.md's fresh-host
# quick path): 5432 / 6379 / 8000 / 3000. The API is :8000 because that is
# what the e2e tooling expects (apps/web/playwright.config.ts,
# scripts/e2e-full-runner.mjs's RUNSERVER_PATTERN, NEXT_PUBLIC_API_URL's
# default) — the :8001 seen in the session docs is the SECOND, app-role
# dev instance (rls_smoke), not the e2e port.
#
# Validation at the P336 refresh is STATIC (PyYAML parse + the env-doc
# cross-check — no Docker daemon in the authoring sandbox). The same
# service shape was last built and run live at the P335 refreshes; see
# docker/z_sandbox_last_refresh_summary.md for the live-run record and
# docker/README.md for bring-up, tests, teardown and the tunnel.
name: ledgersg-z-dev-sandbox

# ─────────────────────────────────────────────────────────────────────
# Host-side interpolation. Every ${VAR} below is read from the HOST
# environment (or a .env file beside this compose file) BEFORE any
# container exists. To change a value for the api container, set the
# Z_SANDBOX_* / NEXT_PUBLIC_* variable on the host and re-run
# `up -d` — never add a Z_SANDBOX_* key inside the anchor below: the
# anchor's keys are CONTAINER variable names.
# ─────────────────────────────────────────────────────────────────────
x-dev-env: &dev-env
  # Read by base.py, then pinned to True by development.py — kept so the
  # container's environment states the dev posture explicitly.
  DEBUG: "true"
  # development.py rebinds Django's SECRET_KEY to its own labelled dev
  # literal; the env value still signs the JWTs (base.py captures it into
  # SIMPLE_JWT.SIGNING_KEY before the rebind).
  SECRET_KEY: "${Z_SANDBOX_SECRET_KEY:?set Z_SANDBOX_SECRET_KEY (dev-only; any >=50-char value)}"
  DB_NAME: ledgersg_dev
  DB_USER: ledgersg_app
  DB_PASSWORD: "${Z_SANDBOX_APP_PASSWORD:?set Z_SANDBOX_APP_PASSWORD (the ledgersg_app serving password)}"
  DB_HOST: db
  DB_PORT: "5432"
  REDIS_URL: "redis://:${Z_SANDBOX_REDIS_PASSWORD:?set Z_SANDBOX_REDIS_PASSWORD}@redis:6379/0"
  DJANGO_SETTINGS_MODULE: config.settings.development
  # P170: breach-corpus passthrough for the e2e forced-reset legs
  # (empty = screening OFF, the documented availability doctrine;
  # the test runner sets it to a minted one-line corpus file inside the
  # /repo mount and recreates api corpus-equipped).
  BREACH_EMAIL_CORPUS_FILE: "${BREACH_EMAIL_CORPUS_FILE:-}"
  # P193 (the 2026-12-12 audit pair's deployment rows): the four
  # before-you-expose knobs. The dev mirror's defaults stay
  # localhost-safe; the public tunnel deployment sets all four — see
  # docker/readme_cloudflare_tunnel_config.md.
  # TRUSTED_PROXIES: the proxy IPs/CF ranges whose CF-Connecting-IP
  #   the rate limiter trusts (empty behind no proxy — REMOTE_ADDR).
  TRUSTED_PROXIES: "${Z_SANDBOX_TRUSTED_PROXIES:-}"
  # CORS_ALLOWED_ORIGINS: the exact web origins. UNSET (the default) the
  #   development settings allow ANY origin with credentials — the
  #   loopback DX posture; SET (e.g. on the tunnel host) allow-all turns
  #   OFF and exactly this list binds (the P200 fix). Set it on the HOST:
  #     export Z_SANDBOX_CORS_ORIGINS=https://ledgersg.jesspete.shop
  #   (or put it in docker/.env) before `up -d`.
  CORS_ALLOWED_ORIGINS: "${Z_SANDBOX_CORS_ORIGINS:-}"
  # WEBAUTHN_RP_ID/WEBAUTHN_ORIGIN: the passkey ceremony's identity
  #   pair — the localhost defaults BREAK passkeys on any public hostname
  #   (M-02's live find); a tunnel deployment sets both on the HOST to
  #   the real web origin (Z_SANDBOX_WEBAUTHN_RP_ID / _ORIGIN).
  WEBAUTHN_RP_ID: "${Z_SANDBOX_WEBAUTHN_RP_ID:-localhost}"
  WEBAUTHN_ORIGIN: "${Z_SANDBOX_WEBAUTHN_ORIGIN:-http://localhost:3000}"
  # P193 (report 1's L-2): the health-detail gate — UNSET keeps the
  # full body (the dev mirror's parity); a public deployment SETS it
  # and the public body shrinks to status/connectivity/version (the
  # in-network probe below sends the token through the same value).
  HEALTH_DETAIL_TOKEN: "${Z_SANDBOX_HEALTH_DETAIL_TOKEN:-}"
  # P201 (audits 2026-12-12_5 R5-I4 / _6 LSG-L-01): the D8 build-
  # provenance knob — the mirror's runtime channel. Unlike the P110
  # stack (where the Dockerfile ARG/ENV bake IS the claim), the mirror
  # COPIES the code at build and serves the baked /app copy, so the
  # runtime env is the honest source: set Z_SANDBOX_BUILD_SHA to the
  # commit the images were built from and /api/v1/health/ self-reports
  # it as ``build_sha``. UNSET (the default) the key is ABSENT — the
  # additive contract; the mirror's refresh runs export it from
  # `git rev-parse HEAD` at the compose invocation (the runner passes a
  # host-exported value through unchanged).
  LEDGERSG_BUILD_SHA: "${Z_SANDBOX_BUILD_SHA:-}"
  # P202 (docker/README row 20's registered closure, option 2): the
  # split-host hint-cookie Domain knob. UNSET (the default) keeps the
  # JS-readable session_hint marker HOST-ONLY on the API hostname (a
  # full reload of the web origin bounces to /login on the split-host
  # tunnel topology). SET on the HOST to the shared registrable domain
  # (Z_SANDBOX_SESSION_HINT_DOMAIN=.jesspete.shop) when the operator
  # wants the closure: the hint morsel carries Domain= and the web
  # host's JS sees the marker; only the HINT moves — the HttpOnly
  # refresh token stays host-only on the API host.
  SESSION_HINT_COOKIE_DOMAIN: "${Z_SANDBOX_SESSION_HINT_DOMAIN:-}"

services:
  # PostgreSQL 17 — the sandbox's own major version AND base generation
  # (P167: postgres:17-trixie, mirroring this Debian 13 (trixie) sandbox;
  # the lead's sandbox runs Debian PostgreSQL 17.12. The P110 stack
  # carries the SAME digest since P179).
  # Digest live-verified against Docker Hub: the MULTI-PLATFORM manifest
  # digest (what compose must pin — the owner-specified layer sha256:
  # 0fcd36932bfbfeb1bbb52633179f12086f9f2a2bd8dca2ef39e60929b642c121 is
  # the amd64 layer; the manifest 97fb5337...af1a9 covers the index).
  db:
    image: postgres:17-trixie@sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9
    container_name: z_sandbox_db
    restart: unless-stopped
    environment:
      POSTGRES_DB: ledgersg_dev
      POSTGRES_USER: ledgersg
      POSTGRES_PASSWORD: "${Z_SANDBOX_DB_PASSWORD:?set Z_SANDBOX_DB_PASSWORD (the superuser bootstrap password)}"
      POSTGRES_APP_PASSWORD: "${Z_SANDBOX_APP_PASSWORD:?same as Z_SANDBOX_APP_PASSWORD}"
      # The second database the initdb chain creates + loads (02-test-db.sh
      # reads it; the default is the same name — stated here so the compose
      # itself names both databases the mirror serves: the dev server uses
      # ledgersg_dev, the pytest suite uses test_ledgersg_dev, both from the
      # SAME schema file).
      POSTGRES_TEST_DB: test_ledgersg_dev
    ports:
      - "${Z_SANDBOX_DB_BIND:-127.0.0.1}:5432:5432"
    volumes:
      - z_sandbox_pgdata:/var/lib/postgresql/data
      # the schema + the both-databases init chain — the SAME files the
      # P110 stack uses (relative to apps/backend), re-anchored from the
      # repo root this compose lives in:
      - ../apps/backend/database_schema.sql:/docker-entrypoint-initdb.d/01-schema.sql:ro
      - ../apps/backend/docker-initdb/02-test-db.sh:/docker-entrypoint-initdb.d/02-test-db.sh:ro
      - ../apps/backend/docker-initdb/03-app-role.sh:/docker-entrypoint-initdb.d/03-app-role.sh:ro
      # P166: the chain's final assertion — despite its file name it seeds
      # NOTHING: the demo substrate is bootstrapped THROUGH THE API after
      # `up` (docker/run_z_sandbox_tests.sh step 4). It only proves the dev
      # and test databases carry the SAME domain-object count (the P62
      # both-databases doctrine) and aborts the boot on drift. NOTE: the
      # completion marker the healthcheck waits on is touched by
      # 03-app-role.sh, one step EARLIER, so `up --wait` can release the
      # api while this read-only assertion is still running — the runner's
      # census gate (48/158 on BOTH databases) is the authoritative
      # post-up check.
      - ./z-sandbox-initdb/04-demo-substrate.sh:/docker-entrypoint-initdb.d/04-demo-substrate.sh:ro
    healthcheck:
      # ${PGDATA:-…} is compose-side interpolation with a default (do not
      # export PGDATA on the host — it would re-point this probe).
      test: ["CMD-SHELL", "pg_isready -U ledgersg -d ledgersg_dev && test -f ${PGDATA:-/var/lib/postgresql/data}/.ledgersg-init-complete"]
      interval: 5s
      timeout: 5s
      retries: 5
      start_period: 180s

  # Redis 7 — the celery broker/result backend AND the default cache
  # behind REDIS_URL (base.py reads the one URL for all three). The native
  # sandbox runs Redis 7.2.5 from source without auth; the mirror keeps
  # its requirepass (the image's major is the same 7.x line).
  redis:
    image: redis:7-alpine@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe
    container_name: z_sandbox_redis
    restart: unless-stopped
    command: >
      sh -c "redis-server --requirepass \"$$Z_SANDBOX_REDIS_PASSWORD\""
    environment:
      Z_SANDBOX_REDIS_PASSWORD: "${Z_SANDBOX_REDIS_PASSWORD:?set Z_SANDBOX_REDIS_PASSWORD}"
    ports:
      - "${Z_SANDBOX_REDIS_BIND:-127.0.0.1}:6379:6379"
    volumes:
      - z_sandbox_redisdata:/data
    healthcheck:
      test: ["CMD-SHELL", "redis-cli -a \"$$Z_SANDBOX_REDIS_PASSWORD\" --no-auth-warning ping | grep PONG"]
      interval: 5s
      timeout: 5s
      retries: 5

  # The backend venv service — mirrors docs/setup_leg_venv.sh: the venv
  # builds from pyproject AT IMAGE BUILD (pip install -e ".[dev]" — the
  # dev extra: pytest, mypy, ruff, the whole tool chain), so `pytest`
  # runs INSIDE this container against the mirrored dev/test databases.
  # The container serves the development settings with Django's dev
  # server (runserver) — the native sandbox's own posture.
  api:
    build:
      context: ../apps/backend
      dockerfile: ../../docker/z-sandbox-backend.Dockerfile
    container_name: z_sandbox_api
    restart: unless-stopped
    # P170: the repo-root mount (read-only) — the backend suite's
    # repo-relative tests (parents[4] root resolution, docs/, scripts/,
    # .github/ walks) need the monorepo layout, which the backend-only
    # build context (/app) cannot provide. Run the suite from
    # /repo/apps/backend; the dev server still serves the /app copy.
    # /repo-scripts is the P110 subset mount (the README's bootstrap
    # path) — kept so the documented post-up command works verbatim —
    # and the P176 beat-row seeder's invocation path (the api command
    # runs it before runserver: the mirrored sandbox's dev DB carries
    # the nine seeded PeriodicTask rows, idempotent at every boot).
    volumes:
      - ../:/repo:ro
      - ../scripts:/repo-scripts:ro
    environment:
      <<: *dev-env
    ports:
      - "${Z_SANDBOX_API_BIND:-127.0.0.1}:8000:8000"
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    healthcheck:
      # In-network probe of /api/v1/health/ over loopback (the only Host
      # the development ALLOWED_HOSTS accepts by default); sends the
      # detail token when one is set, so the full body stays reachable.
      test:
        - CMD
        - python
        - -c
        - >-
          import os,urllib.request,sys;
          tok=os.environ.get('HEALTH_DETAIL_TOKEN','');
          req=urllib.request.Request('http://127.0.0.1:8000/api/v1/health/',
          headers={'X-Health-Token':tok} if tok else {});
          sys.exit(0 if urllib.request.urlopen(req, timeout=5).status == 200 else 1)
      interval: 15s
      timeout: 10s
      retries: 5
      start_period: 40s
    command: >
      sh -c "python manage.py check &&
             python /repo-scripts/seed_beat_tasks.py &&
             python manage.py runserver 0.0.0.0:8000"

  # The web dev server — mirrors docs/setup_leg_web.sh: node_modules
  # install AT IMAGE BUILD (npm ci), then `next dev` on :3000. The
  # screenshot set (docs/screenshots/) reproduces from this container
  # against the demo substrate.
  web:
    build:
      context: ../apps/web
      dockerfile: ../../docker/z-sandbox-web.Dockerfile
    container_name: z_sandbox_web
    restart: unless-stopped
    # P170: the repo-root mount (read-only) — the web suite's
    # repo-relative fixture (docs/parity_fixtures/…) needs the
    # monorepo layout. The runner symlinks /docs -> /repo/docs; the dev
    # server serves the /app copy.
    volumes:
      - ../:/repo:ro
    environment:
      # The browser-facing API origin, read at dev-server start by
      # next.config.ts (rewrites), src/proxy.ts (the CSP connect-src)
      # and src/lib/api-client.ts (API_BASE_URL). Default = service-to-
      # service addressing inside the compose network. The e2e browser
      # leg pins it to http://localhost:8000 (the runner does this); a
      # public tunnel deployment sets it on the HOST to the public API
      # origin (NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop)
      # — browsers outside the compose network cannot resolve `api`.
      NEXT_PUBLIC_API_URL: "${NEXT_PUBLIC_API_URL:-http://api:8000}"
      NODE_ENV: development
    ports:
      - "${Z_SANDBOX_WEB_BIND:-127.0.0.1}:3000:3000"
    depends_on:
      api:
        condition: service_healthy
    healthcheck:
      test:
        - CMD
        - node
        - -e
        - >-
          fetch('http://127.0.0.1:3000/').then(r =>
          process.exit(r.status < 400 ? 0 : 1)).catch(() => process.exit(1))
      interval: 15s
      timeout: 10s
      retries: 5
      start_period: 60s
    command: sh -c "npx next dev -p 3000 -H 0.0.0.0"

volumes:
  z_sandbox_pgdata:
  z_sandbox_redisdata:

$ cat docker/z-sandbox-backend.Dockerfile
# P166 — the z-dev-sandbox backend image: the venv leg of the mirror.
# Mirrors docs/setup_leg_venv.sh at BUILD time: python 3.12 (the
# sandbox's own interpreter), the pinned dependency set + the DEV extras
# (pytest/mypy/ruff) from pyproject.toml, the code COPIED in (never
# bind-mounted — the image IS the repo at build).
# P167: the base is postgres:17-trixie — the cycle prompt's explicit
# ask (mirroring this Debian-13-trixie sandbox; the image carries PG 17
# client/server for the dev toolchain AND trixie's own python3). The
# stock image ships python3 for its entrypoint hooks but NOT pip/venv —
# the apt block below adds them (the honest mirror of
# docs/setup_leg_venv.sh). Digest live-verified against Docker Hub.
FROM postgres:17-trixie@sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DEBIAN_FRONTEND=noninteractive

# python3-venv/pip (the venv leg) + libpq + weasyprint's native stack +
# curl (the healthcheck fallback) + ripgrep (the tree's security gates
# shell out to `rg`, present on CI's runners — P273 refresh find) +
# git (the root-census gate shells `git ls-files` — class L of the
# 2026-12-25 mirror-rebuild round; the P273 ripgrep precedent: a
# test-needed tool baked at build instead of the per-run container
# apt that run_z_sandbox_tests.sh previously did)
RUN apt-get update && apt-get install -y --no-install-recommends \
        python3-venv \
        python3-pip \
        build-essential \
        libpq-dev \
        libpango-1.0-0 \
        libpangoft2-1.0-0 \
        libharfbuzz0b \
        libffi-dev \
        libjpeg-dev \
        libopenjp2-7-dev \
        curl \
        git \
        ripgrep \
        ca-certificates \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*


WORKDIR /app

# The code lands at build — a rebuild after a git pull is the deploy.
COPY . /app

# setup_leg_venv.sh's exact contract: the project + the dev extras, so
# pytest/mypy/ruff run INSIDE this container (the mirror's purpose).
# setup_leg_venv.sh's exact contract, in the trixie image's python3:
# the venv + the project + the dev extras, so pytest/mypy/ruff run
# INSIDE this container (the mirror's purpose).
RUN python3 -m venv /opt/venv && \
    /opt/venv/bin/pip install --upgrade pip && \
    /opt/venv/bin/pip install -e ".[dev]"
ENV PATH="/opt/venv/bin:$PATH"

# The 2026-12-25 mirror-rebuild round's registered follow-up — the four
# image-side classes baked at build so the deployment procedure's §8a
# runbook no-ops on rebuilt images (the classes' full anatomy lives in
# docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md §13):
#   class K (psql path) — the p244/p263/p285/p286/p287 rung gates exec
#     psql at the authoring sandbox's absolute path
#     /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql; link
#     the image's real client binary there (run_z_sandbox_tests.sh's
#     per-run `ln -sfn` re-links the same target — idempotent, kept).
#   class N (d2c's missing-psql contract) —
#     test_d2c_the_missing_psql_answers_the_typed_refusal requires
#     shutil.which("psql") to answer None under its sanitized
#     PATH=/usr/bin:/bin; rm the /usr/bin/psql pg_wrapper symlink.
#     The real binary stays reachable on the container's default PATH
#     via /usr/lib/postgresql/17/bin (next in order after /usr/bin), so
#     `command -v psql` tooling (the orchestrator's shim line) keeps
#     answering.
#   class K (ruff cache) — /repo is a read-only bind mount; ruff's
#     default in-tree .ruff_cache write dies EROFS (os error 30).
#     ENV beats per-exec -e: every docker exec inherits it.
#   class L (git) — installed in the apt block above.
ENV RUFF_CACHE_DIR=/tmp/ruff-cache
RUN mkdir -p /home/z/my-project/pg/root/usr/lib/postgresql/17/bin \
    && ln -s /usr/lib/postgresql/17/bin/psql \
             /home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql \
    && rm -f /usr/bin/psql

# The dev server needs no static collection (development settings serve
# runserver's own static handling); no non-root switch for the dev
# mirror either — the sandbox runs the dev server as the user too.

EXPOSE 8000

# P176: the beat-row seeder runs before the dev server (the compose's
# own command — mirrored here for a bare `docker run`); idempotent at
# every boot. The /repo-scripts mount (compose) or a bind of the repo
# scripts provides the script; a missing script skips the seed with a
# clear message rather than dying (the dev server must still serve).
CMD ["sh", "-c", "python manage.py check && (test -f /repo-scripts/seed_beat_tasks.py && python /repo-scripts/seed_beat_tasks.py || echo '[z-sandbox] seed_beat_tasks.py not mounted - skipping the beat-row seed (the compose mounts it at /repo-scripts)') && python manage.py runserver 0.0.0.0:8000"]
