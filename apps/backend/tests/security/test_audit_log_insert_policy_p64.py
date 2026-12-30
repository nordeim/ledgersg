"""
The P64 audit-log INSERT policy gate (the standing pin, wired into the
suite the day it is born — the P63 lesson: a gate that gates nothing).

The finding (session 148, proven live BEFORE this gate existed): the
runtime role ledgersg_app — bound by audit.event_log's FORCE RLS — could
INSERT any row directly: any org_id, any action in the CHECK vocabulary,
any entity attribution. A forged row (org_id=11111111-…, action=CREATE,
entity core.app_user) was inserted live as ledgersg_app and landed (id
322, then cleaned). The audit trail is the IRAS-compliance surface; a
fabricatable trail is not an audit trail.

The remediation (v1.2.3, the §18 block): the INSERT policy becomes

    WITH CHECK ((org_id IS NULL AND core.current_org_id() IS NULL)
                OR org_id = core.current_org_id())

— the pre-org LOGIN/LOGOUT shape (P11/M-8) still passes; the org-
attributed writes must match the tenant context; the SECURITY DEFINER
trigger (audit.log_change, owned by the schema-loading SUPERUSER)
bypasses RLS and is unaffected. The coordinated emission fix
(_emit_auth_audit) sets the org context for the default-org LOGIN/LOGOUT
rows (the one legitimate no-context writer).

P65/BE-M1 (v1.2.4, the §19 block): the closure went further — the
SECURITY DEFINER writer (audit.append_event) is now the ONLY INSERT
path (the org DERIVED from the audited subject, never a parameter), and
the INSERT policy is DROPPED. This gate's scenarios were updated to the
stronger truth: direct INSERT is denied for EVERY shape now (the NULL-org
row below and the context-scoped row both join the forged row in
rejection — the gate rejects strictly more than it did at P64). The
write-path proofs live in the P65 gate
(test_audit_log_secdef_writers_p65.py); this file keeps the behavior
floor + the emission regression.
"""

import uuid

import pytest
from django.db import connection
from psycopg.errors import InsufficientPrivilege

from apps.core.models import AuditEventLog

pytestmark = pytest.mark.django_db

# The schema (§15) provisions ledgersg_app with the documented dev
# placeholder password — the same contract test_rls_transaction_isolation
# and test_concurrency_contracts_p17 already rely on.
APP_ROLE = "ledgersg_app"
APP_PASSWORD = "CHANGE_ME_IN_PRODUCTION"


def _pg_policies_for_event_log() -> dict[str, str]:
    """{policyname:cmd -> with_check} for audit.event_log."""
    out: dict[str, str] = {}
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT policyname, cmd, with_check FROM pg_policies "
            "WHERE schemaname = 'audit' AND tablename = 'event_log'"
        )
        for name, cmd, wc in cursor.fetchall():
            out[f"{name}:{cmd}"] = wc or ""
    return out


class TestAuditInsertPolicyShape:
    def test_insert_policy_is_gone_not_true(self) -> None:
        """(S1) The INSERT policy must NOT exist — the definer path is the
        only write (the §19 closure, v1.2.4).

        RED on the v1.2.2 base: with_check read `true` (any row). The P64
        form (§18) scoped it; the P65 form (§19) drops it entirely — RLS
        FORCE + the absence of a policy denies every direct INSERT for
        the runtime role.
        """
        policies = _pg_policies_for_event_log()
        insert_policies = [k.split(":")[0] for k in policies if k.endswith(":INSERT")]
        assert insert_policies == [], (
            "audit.event_log must carry NO INSERT policy — the SECURITY "
            "DEFINER writer (audit.append_event, schema §19) is the only "
            f"INSERT path; found: {insert_policies!r}"
        )
        # The SELECT policy keeps §18's byte-identical form (the read
        # side is unchanged by §19) — its USING clause carries the
        # scoping + the NULL branch.
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT qual FROM pg_policies WHERE schemaname = 'audit' "
                "AND tablename = 'event_log' "
                "AND policyname = 'rls_select_event_log'"
            )
            row = cursor.fetchone()
        sel = row[0] if row else ""
        assert "current_org_id()" in (sel or ""), (
            f"the SELECT policy keeps the scoped form; got: {sel!r}"
        )


class TestAuditInsertPolicyBehavior:
    """(S2 + S3) the role-level proof — as ledgersg_app, the real shape.

    Every scenario runs on its own connection as the runtime role, inside
    a transaction that is rolled back (or never committed) — no residue.
    event_log.org_id carries no FK (the live P64 proof inserted a row
    with a nonexistent org uuid), so the scenarios need no committed
    fixture rows — the policy alone is under test.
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

    def test_forged_foreign_org_insert_rejected(self) -> None:
        """(S2) the forgery is closed: a foreign-org row, no context.

        This exact statement SUCCEEDED on the base tree (proven live,
        session 148 — row id 322 landed, then was cleaned). It must be
        rejected by the scoped policy.
        """
        conn = self._connect_as_app()
        try:
            forged = "11111111-1111-1111-1111-111111111111"
            with pytest.raises(InsufficientPrivilege) as excinfo, conn.transaction():
                conn.execute(
                    "INSERT INTO audit.event_log "
                    "(org_id, action, entity_schema, entity_table, entity_id) "
                    "VALUES (%s, 'CREATE', 'core', 'app_user', %s)",
                    (forged, forged),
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

    def test_null_org_no_context_insert_rejected(self) -> None:
        """(S3a) the pre-org LOGIN shape is no longer insertable DIRECTLY.

        At P64 this row landed (the policy's NULL branch existed for
        exactly the P11/M-8 shape). The P65 closure (§19) moves the
        emission to audit.append_event — which derives the org from the
        acting user's default membership and lands the identical row —
        so the DIRECT shape is now rejected like every other direct
        INSERT. The landed-row regression lives in S4 below.
        """
        conn = self._connect_as_app()
        try:
            entity = str(uuid.uuid4())
            with pytest.raises(InsufficientPrivilege) as excinfo, conn.transaction():
                conn.execute(
                    "INSERT INTO audit.event_log "
                    "(org_id, action, entity_schema, entity_table, entity_id) "
                    "VALUES (NULL, 'LOGIN', 'core', 'app_user', %s) RETURNING id",
                    (entity,),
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

    def test_context_scoped_insert_rejected(self) -> None:
        """(S3b) the context-scoped direct INSERT is rejected — the
        context-setting bypass, closed.

        At P64 this row landed: set_config('app.current_org_id', X) + an
        INSERT whose org_id matches X satisfied the scoped branch — but
        the ground truth the policy compared against was caller-
        controllable (the P65 finding: the bypass, proven live). With
        no INSERT policy there is no branch to satisfy; the legitimate
        emission now derives its org inside audit.append_event.
        """
        conn = self._connect_as_app()
        try:
            org = str(uuid.uuid4())
            with pytest.raises(InsufficientPrivilege) as excinfo, conn.transaction():
                conn.execute("SELECT set_config('app.current_org_id', %s, true)", (org,))
                conn.execute(
                    "INSERT INTO audit.event_log "
                    "(org_id, action, entity_schema, entity_table, entity_id) "
                    "VALUES (%s, 'LOGIN', 'core', 'app_user', %s) RETURNING id",
                    (org, str(uuid.uuid4())),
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

    def test_context_mismatch_rejected(self) -> None:
        """(S3c) a row whose org does not match the context is rejected."""
        conn = self._connect_as_app()
        try:
            with pytest.raises(InsufficientPrivilege) as excinfo, conn.transaction():
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, true)",
                    (str(uuid.uuid4()),),
                )
                conn.execute(
                    "INSERT INTO audit.event_log "
                    "(org_id, action, entity_schema, entity_table, entity_id) "
                    "VALUES (%s, 'CREATE', 'core', 'app_user', %s)",
                    (str(uuid.uuid4()), str(uuid.uuid4())),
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


class TestAuthEmissionStillLands:
    """(S4) the _emit_auth_audit helper — both shapes, through the API.

    The scoped policy's one coordinated code change: the emission sets
    the org context for default-org LOGIN rows (the middleware's own
    SET LOCAL pattern). A real login through the API client must land
    the row for BOTH the default-org user and the pre-org user.
    """

    def test_login_emits_row_with_default_org(self, api_client, test_user, test_organisation):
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
            "the LOGIN audit row must land for a default-org user — the "
            "P64 emission fix sets the tenant context around the insert "
            "(the scoped policy otherwise rejects the no-context row and "
            "the emission's try/except silently swallows it)"
        )
        assert row.org_id == test_organisation.id
        assert row.entity_id == test_user.id

    def test_login_emits_null_org_row_for_pre_org_user(self, api_client) -> None:
        from django.contrib.auth.hashers import make_password
        from django.utils import timezone as dj_tz

        from apps.core.models import AppUser

        user_id = uuid.uuid4()
        user = AppUser.objects.create(
            id=user_id,
            email=f"p64_preorg_{user_id.hex[:8]}@example.com",
            full_name="P64 Pre Org",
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
        assert row is not None, (
            "the pre-org LOGIN row (org_id NULL, no tenant context) must "
            "still land — the policy's NULL branch exists for this shape"
        )
        assert row.org_id is None
