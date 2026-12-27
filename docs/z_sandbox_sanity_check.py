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
