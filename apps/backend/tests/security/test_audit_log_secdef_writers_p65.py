"""
The P65 audit-log SECURITY DEFINER writer gate (the standing pin, wired
into the suite the day it is born — the P63 lesson: a gate that gates
nothing).

The finding (session 150, both shapes executed live BEFORE this gate
existed): the v1.2.3 §18 scoping closed the no-context forgery, but two
app-role-reachable shapes remained —
  (a) the NULL-org noise forgery — a direct INSERT with org_id NULL and
      an arbitrary action/entity/payload landed under the NULL branch
      (row id 716, then cleaned);
  (b) the context-setting bypass — set_config('app.current_org_id', X)
      followed by an INSERT whose org_id matches X landed (the §18
      policy's own scoped branch, satisfied by a self-set context; the
      ground truth the policy compares against is caller-controllable).

The remediation (v1.2.4, the §19 block): the full closure the register
carried since P64 — SECURITY DEFINER-only writers. audit.append_event is
the ONLY INSERT path: the org is DERIVED from non-forgeable ground truth
(the audited entity row's own org for the whitelisted banking tables; the
user's default membership for the LOGIN/LOGOUT auth shape — never a
parameter, never the context), the INSERT policy is DROPPED (direct
INSERT by any non-superuser role is denied by RLS FORCE + the absence of
a policy), and the auth shape is constrained to LOGIN/LOGOUT.

The residual (documented, inherent): a compromised app role can still
fabricate events about subjects it can name (the DB layer cannot witness
what the app layer did); the fabrication is bounded to the subject's own
org and the CHECK vocabulary. That is the strongest DB-layer-closable
statement.
"""

from __future__ import annotations

import json
import uuid
from typing import TYPE_CHECKING

import pytest
from django.db import connection
from psycopg.errors import InsufficientPrivilege

from apps.core.models import AuditEventLog

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import Account, AppUser, Organisation

pytestmark = pytest.mark.django_db

# The schema (§15) provisions ledgersg_app with the documented dev
# placeholder password — the same contract test_rls_transaction_isolation,
# test_concurrency_contracts_p17 and the P64 gate already rely on.
APP_ROLE = "ledgersg_app"
APP_PASSWORD = "CHANGE_ME_IN_PRODUCTION"

AUTH_SEARCH_PATH = "search_path=pg_catalog, audit, public"


def _pg_insert_policies_for_event_log() -> list[str]:
    """The INSERT policy names on audit.event_log (must be EMPTY post-§19)."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT policyname FROM pg_policies "
            "WHERE schemaname = 'audit' AND tablename = 'event_log' "
            "  AND cmd = 'INSERT'"
        )
        return [r[0] for r in cursor.fetchall()]


def _append_event_proconfig() -> str | None:
    """proconfig for audit.append_event (the pinned search_path)."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT p.proconfig FROM pg_proc p "
            "JOIN pg_namespace n ON n.oid = p.pronamespace "
            "WHERE n.nspname = 'audit' AND p.proname = 'append_event'"
        )
        row = cursor.fetchone()
        return row[0] if row else None


class TestAuditWriteSurfaceShape:
    def test_no_insert_policy_on_event_log(self) -> None:
        """(S1) Direct INSERT must be policy-denied for the runtime role.

        RED on the base tree: the v1.2.3 scoped INSERT policy exists (one
        row). GREEN post-§19: no INSERT policy — RLS FORCE + the absence
        of a policy denies the write for every non-superuser.
        """
        policies = _pg_insert_policies_for_event_log()
        assert policies == [], (
            "audit.event_log must carry NO INSERT policy — the SECURITY "
            "DEFINER writer (audit.append_event) is the only INSERT path "
            f"(the §19 closure; found: {policies})"
        )

    def test_append_event_exists_with_pinned_search_path(self) -> None:
        """(S2) The definer function exists and pins its search_path.

        The audit.log_change precedent (the conformance gate's own pin):
        a SECURITY DEFINER function must not resolve names through the
        caller's search_path.
        """
        proconfig = _append_event_proconfig()
        assert proconfig is not None, (
            "audit.append_event must exist — the SECURITY DEFINER writer (the §19 closure)."
        )
        assert AUTH_SEARCH_PATH in (proconfig or []), (
            f"audit.append_event must pin {AUTH_SEARCH_PATH!r} "
            f"(the log_change precedent); got: {proconfig!r}"
        )


class TestAuditWriteSurfaceBehavior:
    """(S3) the role-level proof — as ledgersg_app, the real shape.

    Both scenarios landed on the base tree (proven live, session 150).
    Every scenario runs on its own connection as the runtime role inside
    a transaction that is rolled back — no residue.
    """

    def _connect_as_app(self):
        import psycopg
        from django.conf import settings

        db = settings.DATABASES["default"]
        return psycopg.connect(
            host=db["HOST"] or "127.0.0.1",
            port=db["PORT"] or 5432,
            dbname=db["NAME"],
            user=APP_ROLE,
            password=APP_PASSWORD,
        )

    def test_null_org_noise_insert_rejected(self) -> None:
        """(S3a) the noise forgery is closed: a NULL-org row, any shape.

        This exact INSERT landed on the base tree (row id 716, proven
        live session 150 — then cleaned). It must be policy-denied now.
        """
        conn = self._connect_as_app()
        try:
            with pytest.raises(InsufficientPrivilege) as excinfo, conn.transaction():
                conn.execute(
                    "INSERT INTO audit.event_log "
                    "(org_id, action, entity_schema, entity_table, entity_id) "
                    "VALUES (NULL, 'CREATE', 'core', 'app_user', %s)",
                    (str(uuid.uuid4()),),
                )
            # P332 (r4's S-5): the table-level INSERT grant is revoked — the
            # direct insert now dies at the ACL ("permission denied") BEFORE the
            # RLS policy; the row's intent (a forged direct insert is refused)
            # holds, stronger. Either mechanism is the honest refusal.
            msg = str(excinfo.value).lower()
            assert ("row-level security" in msg or "permission denied" in msg), (
                f"expected the RLS rejection, got: {excinfo.value}"
            )
        finally:
            conn.close()

    def test_context_setting_bypass_rejected(self) -> None:
        """(S3b) the context-setting bypass is closed.

        set_config('app.current_org_id', X) + an INSERT whose org matches
        X landed on the base tree (the §18 scoped branch satisfied by a
        self-set context — proven live inside a rolled-back probe,
        session 150). With no INSERT policy there is no branch to
        satisfy — the same statements must now be rejected.
        """
        conn = self._connect_as_app()
        try:
            foreign = str(uuid.uuid4())
            with pytest.raises(InsufficientPrivilege) as excinfo, conn.transaction():
                conn.execute("SELECT set_config('app.current_org_id', %s, true)", (foreign,))
                conn.execute(
                    "INSERT INTO audit.event_log "
                    "(org_id, action, entity_schema, entity_table, entity_id) "
                    "VALUES (%s, 'CREATE', 'core', 'app_user', %s)",
                    (foreign, str(uuid.uuid4())),
                )
            # P332 (r4's S-5): the table-level INSERT grant is revoked — the
            # direct insert now dies at the ACL ("permission denied") BEFORE the
            # RLS policy; the row's intent (a forged direct insert is refused)
            # holds, stronger. Either mechanism is the honest refusal.
            msg = str(excinfo.value).lower()
            assert ("row-level security" in msg or "permission denied" in msg), (
                f"expected the RLS rejection, got: {excinfo.value}"
            )
        finally:
            conn.close()


class TestAppendEventDefinerPath:
    """(S4) the definer path — the ONLY writes that land, as ledgersg_app.

    The org attribution is derived, never caller-supplied: the entity's
    own org (banking shapes) or the user's default membership (the auth
    shape). Verification reads happen as the app role with the matching
    context (the SELECT policy passes there); every scenario rolls back.
    """

    def _connect_as_app(self):
        import psycopg
        from django.conf import settings

        db = settings.DATABASES["default"]
        return psycopg.connect(
            host=db["HOST"] or "127.0.0.1",
            port=db["PORT"] or 5432,
            dbname=db["NAME"],
            user=APP_ROLE,
            password=APP_PASSWORD,
        )

    def test_banking_entity_emission_lands_with_entity_org(
        self, test_organisation: Organisation, test_user: AppUser, test_accounts: dict[str, Account]
    ) -> None:
        """(S4a) a banking-entity emission lands, org = the entity's org.

        The service-level path (the suite's own pattern — the p16
        precedent): BankAccountService.create writes the entity and emits
        through AuditEventLog.emit → audit.append_event, which derives
        the org from the entity row itself. The role-level entity-path
        proof is the live rls_smoke 13/13 walk on :8001 (the app-role
        instance whose register→org→…→payment path exercises these
        emissions under FORCE RLS); the pytest gate pins the shape + the
        guards + the auth path.
        """
        from apps.banking.services import BankAccountService

        bank = BankAccountService.create(
            org_id=test_organisation.id,
            user_id=test_user.id,
            data={
                "account_name": "P65 Definer Probe Bank",
                "bank_name": "Probe Bank",
                "account_number": "001-065-001",
                "gl_account": test_accounts["1200"],
                "currency": "SGD",
                "paynow_type": None,
                "is_active": True,
            },
        )
        row = (
            AuditEventLog.objects.filter(
                entity_table="bank_account", entity_id=bank.id, action="CREATE"
            )
            .order_by("-id")
            .first()
        )
        assert row is not None, (
            "the definer emission must land for the banking-entity shape "
            "(the entity's own audit row, written through append_event)"
        )
        assert row.org_id == test_organisation.id, (
            f"the derived org must be the entity's own org; got {row.org_id}"
        )
        assert row.user_id == test_user.id
        assert row.entity_schema == "banking"

    def test_auth_emission_lands_with_membership_org(
        self, api_client: APIClient, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        """(S4b) the auth shape derives the user's default-membership org.

        A real login through the API (the production-shaped emission)
        must land its LOGIN row with the membership org — through the
        definer path now.
        """
        from apps.core.models import UserOrganisation

        membership = UserOrganisation.objects.filter(user=test_user, is_default=True).first()
        assert membership is not None, "the fixture must carry a default org"

        response = api_client.post(
            "/api/v1/auth/login/",
            {"email": test_user.email, "password": "testpassword123"},
            format="json",
        )
        assert response.status_code == 200, response.content

        row = (
            AuditEventLog.objects.filter(user_id=test_user.id, action="LOGIN")
            .order_by("-id")
            .first()
        )
        assert row is not None, (
            "the LOGIN audit row must land through the definer path — "
            "the emission helper calls audit.append_event (the §19 closure)"
        )
        assert row.org_id == test_organisation.id

    def test_pre_org_auth_emission_lands_null_org(self, api_client) -> None:
        """(S4c) the pre-org LOGIN row (org NULL) still lands."""
        from django.contrib.auth.hashers import make_password
        from django.utils import timezone as dj_tz

        from apps.core.models import AppUser

        user_id = uuid.uuid4()
        user = AppUser.objects.create(
            id=user_id,
            email=f"p65_preorg_{user_id.hex[:8]}@example.com",
            full_name="P65 Pre Org",
            is_active=True,
            # P197 in-step: the verified gate — the pre-ORG doctrine is
            # org_id NULL, never the verification state.
            email_verified_at=dj_tz.now(),
        )
        user.password = make_password("testpassword123")
        user.save()

        response = api_client.post(
            "/api/v1/auth/login/",
            {"email": user.email, "password": "testpassword123"},
            format="json",
        )
        assert response.status_code == 200, response.content

        row = AuditEventLog.objects.filter(user_id=user.id, action="LOGIN").order_by("-id").first()
        assert row is not None, "the pre-org LOGIN row must land (org NULL)"
        assert row.org_id is None


class TestAppendEventGuards:
    """(S5) the noise/whitelist guards — as ledgersg_app, rolled back."""

    def _connect_as_app(self):
        import psycopg
        from django.conf import settings

        db = settings.DATABASES["default"]
        return psycopg.connect(
            host=db["HOST"] or "127.0.0.1",
            port=db["PORT"] or 5432,
            dbname=db["NAME"],
            user=APP_ROLE,
            password=APP_PASSWORD,
        )

    def test_non_auth_action_on_app_user_rejected(self, test_user) -> None:
        """(S5a) the auth shape is LOGIN/LOGOUT only — the noise guard."""
        conn = self._connect_as_app()
        try:
            with pytest.raises(InsufficientPrivilege), conn.transaction():
                conn.execute(
                    "SELECT audit.append_event(%s, 'CREATE', 'core', "
                    "'app_user', %s, NULL, NULL, NULL, NULL, %s::jsonb)",
                    (test_user.id, test_user.id, json.dumps({"forged": True})),
                )
        finally:
            conn.close()

    def test_non_whitelisted_entity_table_rejected(self, test_organisation) -> None:
        """(S5b) the entity whitelist — a non-emission table (core.role)
        is refused; P221 in-step: core.organisation itself joined the
        whitelist (the IGDS approval toggle audits on the org row — its
        own id IS the org_id), so the class proof rides core.role now.
        """
        conn = self._connect_as_app()
        try:
            with pytest.raises(InsufficientPrivilege), conn.transaction():
                conn.execute(
                    "SELECT audit.append_event(NULL, 'CREATE', 'core', "
                    "'role', %s, NULL, NULL, NULL, NULL, %s::jsonb)",
                    (test_organisation.id, json.dumps({"forged": True})),
                )
        finally:
            conn.close()

    def test_unknown_entity_id_rejected(self, test_user) -> None:
        """(S5c) an emission about a nonexistent entity is rejected."""
        conn = self._connect_as_app()
        try:
            with pytest.raises(InsufficientPrivilege), conn.transaction():
                conn.execute(
                    "SELECT audit.append_event(%s, 'CREATE', 'banking', "
                    "'bank_account', %s, NULL, NULL, NULL, NULL, %s::jsonb)",
                    (test_user.id, str(uuid.uuid4()), json.dumps({"forged": True})),
                )
        finally:
            conn.close()

    def test_auth_shape_without_actor_rejected(self, test_organisation) -> None:
        """(S5d) the auth shape always carries the acting user — a NULL
        actor LOGIN row is the noise shape, rejected (the banking
        entity-bearing shapes may legitimately carry a NULL actor: the
        schema column is nullable and the CLI/test callers don't pass
        one; their org attribution is still derived)."""
        conn = self._connect_as_app()
        try:
            with pytest.raises(InsufficientPrivilege), conn.transaction():
                conn.execute(
                    "SELECT audit.append_event(NULL, 'LOGIN', 'core', "
                    "'app_user', NULL, NULL, NULL, NULL, NULL, %s::jsonb)",
                    (json.dumps({"forged": True}),),
                )
        finally:
            conn.close()
