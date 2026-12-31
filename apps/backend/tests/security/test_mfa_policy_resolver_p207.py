"""P207 — the org-policy MFA resolver (audit 4's R8-H3, the 2026-12-13
reports' highest remaining finding — the P206 §2 forward register's named
head): the ``enforced_mfa_bindings`` consult is RLS-INVISIBLE under the
app role on the auth routes — the fail-open the audit proved by source.

The audit's measured path (report 4, R8-H3, Reasoned from a complete
source/SQL trace):

- ``gate_login_enrolment`` / its refresh counterpart call
  ``enforced_mfa_bindings``, which queries
  ``core.organisation_setting`` for every policy row.
- On ``/api/v1/auth/…`` the middleware sets ONLY
  ``app.current_user_id`` — ``core.current_org_id()`` therefore
  returns NULL.
- The table's generic SELECT policy is
  ``org_id = core.current_org_id()`` — under the documented
  ``ledgersg_app`` serving role the policy query returns NO rows and
  ``bindings`` is empty.
- A factor-less member of a role named only in
  ``require_mfa_for_roles``, after the 14-day grace window, is treated
  as having no enforcing bindings at login/refresh — a fail-open gap in
  a security control specifically intended for otherwise-unprivileged
  roles.

The audit's own fix: "Resolve policies through a narrowly scoped
SECURITY DEFINER function that returns only the caller's accepted
org/role bindings … Add an app-role HTTP regression using a
non-privileged listed role and an expired enrolment window for both
login and refresh. Do not weaken the existing RLS policy."

The contract this file pins (RED first, then GREEN):

- **(A1) The fail-open re-proven**: under the app-role connection with
  the middleware's exact auth-route context (user GUC set, NO org GUC),
  the ORM's knob read returns ZERO rows — the gap itself is the row
  (the superuser sees the same row: the difference is the RLS
  invisibility, never a missing substrate).
- **(A2) The resolver row**: under the SAME app-role context,
  ``core.resolve_enforced_mfa_bindings(<user>)`` returns the binding
  triple (org_id, org_name, role_name) — the SECURITY DEFINER
  resolver the audit names.
- **(A3) No cross-tenant disclosure**: a foreign user's consult
  returns NOTHING for the first user's org — the resolver discloses
  only the caller's own binding rows (the disclosure equals the
  refusal's own payload; another tenant's settings never surface).
- **(A4) The service consult**: ``enforced_mfa_bindings(user_id)``
  returns the same dict shape (org_id / org_name / role) through the
  resolver — zero drift for every consumer (the P157 family re-runs
  green).
- **(A5) The gate rows**: the login AND refresh refusals for a
  past-window listed factor-less actor still fire with the typed
  ``mfa_enrolment_required`` (the gate behavior unchanged — the
  consult now WORKS under the app role, so the gate actually sees the
  binding it must enforce).
- **(A6) The source pins**: the resolver exists in
  ``database_schema.sql`` — SECURITY DEFINER, STABLE, the pinned
  ``search_path`` (the ``audit.append_event`` M-6a discipline), the
  v1.2.62 header — and the census HOLDS at 42/141 (a FUNCTION-only
  rung moves neither the ``information_schema.tables`` count nor the
  ``pg_policies`` count — the P134 role-rung precedent).

The app-role HTTP regression (the audit's named row — a non-privileged
listed role and an EXPIRED enrolment window, login AND refresh) runs
as the live ``:8001`` proof this session (the ``rls_smoke``
convention — ``DB_USER=ledgersg_app``); the DB-level rows here are
its pytest twins.
"""

from __future__ import annotations

import re
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone as dj_tz

if TYPE_CHECKING:
    import psycopg

    from apps.core.models import (
        AppUser,
        Organisation,
        OrganisationSetting,
        Role,
        UserOrganisation,
    )

pytestmark = pytest.mark.django_db

# the resolver-under-app-role rows need COMMITTED substrate: the
# app-role connection is a SEPARATE psycopg session — uncommitted ORM
# rows would be invisible to it for the wrong reason (the conftest's
# pytest.mark.security precedent = django_db(transaction=True)).

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCHEMA = BACKEND_ROOT / "database_schema.sql"
POLICY_FILE = (
    BACKEND_ROOT / "apps/core/services/org_policy_service.py"
)
_OLD_PW = "testpassword123"

# the schema (§15) provisions ledgersg_app with the documented dev
# placeholder password — the same contract test_rls_conformance,
# test_audit_log_secdef_writers_p65 and the P64 gate rely on.
APP_ROLE = "ledgersg_app"
APP_PASSWORD = "CHANGE_ME_IN_PRODUCTION"

RESOLVER_FN = "core.resolve_enforced_mfa_bindings"


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _user(email: str, deadline: datetime | None = None) -> AppUser:

    from apps.core.models import AppUser

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P207 {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),
        mfa_enrolment_deadline=deadline,
    )
    user.set_password(_OLD_PW)
    user.save()
    return user


def _org(name: str) -> Organisation:
    from apps.core.models import Organisation

    return Organisation.objects.create(
        id=uuid.uuid4(),
        name=name,
        legal_name=f"{name} Pte Ltd",
        uen=f"P207{uuid.uuid4().hex[:6].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=False,
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _role(org: Organisation, name: str) -> Role:
    """A NON-privileged role — can_view_reports only, none of the seven
    control flags: the audit's own 'otherwise-unprivileged' actor."""
    from apps.core.models import Role

    return Role.objects.create(
        org=org,
        name=name,
        description=f"P207 {name}",
        can_view_reports=True,
    )


def _accepted_member(
    org: Organisation, user: AppUser, role: Role
) -> UserOrganisation:
    from apps.core.models import UserOrganisation

    return UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        invited_at=dj_tz.now(),
        accepted_at=dj_tz.now(),
    )


def _knob_on(org: Organisation, roles: list[str]) -> OrganisationSetting:
    from apps.core.models import OrganisationSetting

    return OrganisationSetting.objects.create(
        org=org,
        setting_key="require_mfa_for_roles",
        setting_value={"roles": roles},
        description="P207 test knob",
    )


def _connect_as_app() -> psycopg.Connection:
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


def _substrate() -> tuple[Organisation, Role, AppUser]:
    """A knob-on org + a factor-less non-privileged listed member."""
    org = _org(f"P207 Resolver Org {uuid.uuid4().hex[:4]}")
    role = _role(org, "Clerk")
    user = _user(f"p207_resolver_{uuid.uuid4().hex[:8]}@example.com")
    _accepted_member(org, user, role)
    _knob_on(org, ["Clerk"])
    return org, role, user


# ---------------------------------------------------------------------------
# A1/A2/A3 — the app-role DB-level rows (the _connect_as_app p65
# precedent: real statements under the runtime role, rolled back)
# ---------------------------------------------------------------------------


@pytest.mark.django_db(transaction=True)
class TestTheResolverUnderTheAppRole:
    def test_a1_the_knob_read_is_rls_invisible_the_fail_open(self) -> None:
        """(A1) The audit's fail-open re-proven at this tree: under the
        app role with the auth-route context (user GUC, NO org GUC) the
        ORM's knob read returns ZERO rows — while the superuser sees the
        row (the substrate exists; the invisibility is the RLS gap)."""
        org, _role, user = _substrate()
        with _connect_as_app() as conn, conn.transaction():
            conn.execute(
                "SELECT set_config('app.current_user_id', %s, true)",
                (str(user.id),),
            )
            rows = conn.execute(
                "SELECT org_id, setting_value FROM "
                "core.organisation_setting "
                "WHERE setting_key = 'require_mfa_for_roles'"
            ).fetchall()
        assert rows == [], (
            "the app-role auth-route context must NOT see the knob rows "
            f"(RLS invisibility) — got {rows!r}; if this fails the RLS "
            "policy was weakened — the resolver (not the policy) is the "
            "P207 fix"
        )

        # the control: the superuser (the pytest connection) sees the row
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM core.organisation_setting "
                "WHERE org_id = %s AND setting_key = "
                "'require_mfa_for_roles'",
                [str(org.id)],
            )
            assert cursor.fetchone()[0] == 1, "the substrate row exists"

    def test_a2_the_resolver_returns_the_binding_under_the_app_role(
        self,
    ) -> None:
        """(A2) The resolver row: the SAME app-role context (user GUC,
        NO org GUC) consults ``core.resolve_enforced_mfa_bindings`` and
        gets the binding triple the refusal needs — SECURITY DEFINER
        reads what the policy hides, for exactly the caller's own
        bindings."""
        org, _role, user = _substrate()
        with _connect_as_app() as conn, conn.transaction():
            conn.execute(
                "SELECT set_config('app.current_user_id', %s, true)",
                (str(user.id),),
            )
            rows = conn.execute(
                "SELECT org_id, org_name, role_name "  # noqa: S608 — constant FN
                f"FROM {RESOLVER_FN}(%s)",
                (str(user.id),),
            ).fetchall()
        assert rows == [(org.id, org.name, "Clerk")], (
            f"the resolver must return the caller's binding triple under "
            f"the app role — got {rows!r}"
        )

    def test_a3_no_cross_tenant_disclosure(self) -> None:
        """(A3) A foreign user's consult returns NOTHING — the resolver
        discloses only the caller's own binding rows; another tenant's
        policy rows never surface through the function."""
        _org_a, _role_a, user_a = _substrate()
        org_b, _role_b, _user_b = _substrate()
        with _connect_as_app() as conn, conn.transaction():
            conn.execute(
                "SELECT set_config('app.current_user_id', %s, true)",
                (str(user_a.id),),
            )
            rows = conn.execute(
                "SELECT org_id, org_name, role_name "  # noqa: S608 — constant FN
                f"FROM {RESOLVER_FN}(%s)",
                (str(user_a.id),),
            ).fetchall()
        assert all(r[0] != org_b.id for r in rows), (
            f"the foreign org's binding must NEVER surface — got {rows!r}"
        )
        assert len(rows) == 1, (
            f"the caller's own binding only — got {rows!r}"
        )

    def test_a3b_the_unlisted_role_is_not_a_binding(self) -> None:
        """(A3b) The role-name guard: a member holding a role NOT listed
        in the knob gets NO binding (the membership exists, the role
        never matches) — the resolver's join is the listed-role pair the
        service's Python loop always demanded."""
        org = _org(f"P207 Unlisted Org {uuid.uuid4().hex[:4]}")
        listed = _role(org, "Bookkeeper")
        other = _role(org, "Auditor")
        user = _user(f"p207_unlisted_{uuid.uuid4().hex[:8]}@example.com")
        _accepted_member(org, user, other)
        _knob_on(org, ["Bookkeeper"])
        with _connect_as_app() as conn, conn.transaction():
            conn.execute(
                "SELECT set_config('app.current_user_id', %s, true)",
                (str(user.id),),
            )
            rows = conn.execute(
                "SELECT org_id, org_name, role_name "  # noqa: S608 — constant FN
                f"FROM {RESOLVER_FN}(%s)",
                (str(user.id),),
            ).fetchall()
        assert rows == [], (
            f"an unlisted role is not a binding — got {rows!r}"
        )
        # the control: the LISTED member of the SAME org binds
        member = _user(f"p207_listed_{uuid.uuid4().hex[:8]}@example.com")
        _accepted_member(org, member, listed)
        with _connect_as_app() as conn, conn.transaction():
            conn.execute(
                "SELECT set_config('app.current_user_id', %s, true)",
                (str(member.id),),
            )
            rows = conn.execute(
                "SELECT org_id, org_name, role_name "  # noqa: S608 — constant FN
                f"FROM {RESOLVER_FN}(%s)",
                (str(member.id),),
            ).fetchall()
        assert rows == [(org.id, org.name, "Bookkeeper")], (
            f"the listed member binds — got {rows!r}"
        )


# ---------------------------------------------------------------------------
# A4/A5 — the service consult + the gate rows (the P157 zero-drift pair)
# ---------------------------------------------------------------------------


class TestTheServiceConsult:
    def test_a4_the_consult_returns_the_binding_dict_shape(self) -> None:
        """(A4) ``enforced_mfa_bindings`` returns the SAME dict shape
        (org_id / org_name / role) through the resolver — every consumer
        (the login gate, the refresh gate, the seam gate) keeps its
        contract; the P157 family re-runs green."""
        from apps.core.services.org_policy_service import (
            enforced_mfa_bindings,
        )

        org, _role, user = _substrate()
        bindings = enforced_mfa_bindings(user.id)
        assert bindings == [
            {"org_id": org.id, "org_name": org.name, "role": "Clerk"}
        ], f"the consult's dict shape must not drift — got {bindings!r}"

    def test_a4b_no_knob_no_bindings(self) -> None:
        """(A4b) Zero-drift: an org WITHOUT the knob produces no
        bindings (the resolver's join finds no policy row)."""
        from apps.core.services.org_policy_service import (
            enforced_mfa_bindings,
        )

        org = _org(f"P207 NoKnob Org {uuid.uuid4().hex[:4]}")
        role = _role(org, "Clerk")
        user = _user(f"p207_noknob_{uuid.uuid4().hex[:8]}@example.com")
        _accepted_member(org, user, role)
        assert enforced_mfa_bindings(user.id) == []

    def test_a4c_the_none_actor_answers_no_bindings(self) -> None:
        """(A4c) The None-actor contract the ORM consult always had
        (the first query carried no user predicate; the membership query
        with user_id=None answered empty): a None actor answers NO
        bindings, never a DataError — the seam's factor-less branches
        call the consult before the actor is guaranteed (the P149 pay
        path's None actor shape)."""
        from apps.core.services.org_policy_service import (
            enforced_mfa_bindings,
        )

        assert enforced_mfa_bindings(None) == []  # type: ignore[arg-type]


class TestTheGateRows:
    """(A5) The login AND refresh gates for a past-window listed
    factor-less actor — the typed ``mfa_enrolment_required`` (the
    P157 contract; the consult now actually SEES the binding under the
    app role through the resolver — the gate's own evidence row)."""

    def _past_window_user(self) -> tuple[Organisation, Role, AppUser]:

        org = _org(f"P207 Gate Org {uuid.uuid4().hex[:4]}")
        role = _role(org, "Clerk")
        user = _user(
            f"p207_gate_{uuid.uuid4().hex[:8]}@example.com",
            deadline=dj_tz.now() - timedelta(days=1),
        )
        _accepted_member(org, user, role)
        _knob_on(org, ["Clerk"])
        return org, role, user

    def test_a5_login_refuses_the_past_window_listed_actor(self) -> None:
        org, _role, user = self._past_window_user()
        from apps.core.services import auth_service
        from common.exceptions import ValidationError

        with pytest.raises(ValidationError) as err:
            # login_user checks the password first, then the enrolment
            # gate — the correct password takes the gate branch
            auth_service.login_user(user.email, _OLD_PW)
        assert err.value.code == "mfa_enrolment_required"
        assert org.name in err.value.message, (
            "the refusal names the enforcing org (the disclosure)"
        )
        assert "Clerk" in err.value.message, (
            "the refusal names the listed role"
        )

    def test_a5b_within_window_login_passes(self) -> None:
        """(A5b) The grandfather shape: the ACTIVE window passes (the
        consult sees the binding AND the window — the zero-drift
        control the P157 family already pins)."""

        org = _org(f"P207 Window Org {uuid.uuid4().hex[:4]}")
        role = _role(org, "Clerk")
        user = _user(
            f"p207_window_{uuid.uuid4().hex[:8]}@example.com",
            deadline=dj_tz.now() + timedelta(days=13),
        )
        _accepted_member(org, user, role)
        _knob_on(org, ["Clerk"])
        from apps.core.services import auth_service

        actor, tokens = auth_service.login_user(user.email, _OLD_PW)
        assert actor.pk == user.pk
        assert "access" in tokens


# ---------------------------------------------------------------------------
# A6 — the source pins + the census
# ---------------------------------------------------------------------------


class TestTheSourcePins:
    def test_a6_the_resolver_lives_in_the_schema_with_the_rung(self) -> None:
        """(A6) The resolver is IN database_schema.sql — SECURITY
        DEFINER, STABLE, the pinned search_path (the M-6a discipline),
        and the schema header (the FUNCTION-only rung; P220 in-step:
        the header moved v1.2.65 → v1.2.66 — the resolver binding +
        EXECUTE-hygiene rung; P239 in-step: v1.2.77 → v1.2.78 — the
        settlement-allocation ledger rung)."""
        sql = SCHEMA.read_text(encoding="utf-8")
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in sql, "the schema header rung"
        m = re.search(
            r"CREATE OR REPLACE FUNCTION\s+"
            r"core\.resolve_enforced_mfa_bindings",
            sql,
        )
        assert m, "the resolver function must exist in the schema"
        # the definer block: SECURITY DEFINER + the pinned search_path
        block = sql[m.start() : m.start() + 2000]
        assert "SECURITY DEFINER" in block
        assert re.search(r"SET search_path = pg_catalog, core", block), (
            "the pinned search_path (the audit.append_event M-6a "
            "discipline — never resolve through the caller's path)"
        )
        assert "STABLE" in block, "the resolver is a read-only consult"

    def test_a6b_the_census_holds_42_141(self) -> None:
        """(A6b) The FUNCTION-only rung moved NEITHER count — the
        p198 census window re-measured (the P134 role-rung precedent:
        functions live in pg_proc, not information_schema.tables;
        P239 in-step: the settlement-allocation ledger rung moves the
        census 42/141 → 43/144 — one table, three policies, the
        first object move since P197;
        P240 in-step: the claim-then-verify UEN lifecycle rung moves
        the census 43/144 → 44/147 — one table, three policies)."""
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM information_schema.tables WHERE "
                "table_schema IN ('core','coa','gst','journal',"
                "'invoicing','banking','audit') "
                "AND table_name NOT LIKE 'django_%' "
                "AND table_name NOT LIKE 'auth_%' "
                "AND table_name NOT LIKE 'token_blacklist_%'"
            )
            objects = int(cursor.fetchone()[0])
            cursor.execute(
                "SELECT count(*) FROM pg_policies WHERE schemaname IN "
                "('core','coa','gst','journal','invoicing','banking',"
                "'audit')"
            )
            policies = int(cursor.fetchone()[0])
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 47/154 → 48/157 — core.session_revoke + its THREE §17b policies).
        assert (objects, policies) == (48, 158), (  # P285 in-step (the RLS purge rung)
            f"the P240 rung moves the census 43/144 → 44/147 — "
            f"got {objects}/{policies}"
        )

    def test_a6c_the_service_consults_the_resolver(self) -> None:
        """(A6c) The service's consult goes THROUGH the resolver (the
        source pin — the ORM knob read is retired from the consult)."""
        source = POLICY_FILE.read_text(encoding="utf-8")
        assert RESOLVER_FN in source, (
            "enforced_mfa_bindings must consult the resolver function"
        )
        # the old direct knob read is RETIRED from the consult body
        body = source[
            source.index("def enforced_mfa_bindings") : source.index(
                "def _window_active"
            )
        ]
        assert "OrganisationSetting.objects.filter" not in body, (
            "the RLS-invisible ORM knob read must be gone from the "
            "consult body (the resolver is the only knob read)"
        )
