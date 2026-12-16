"""
P220 (report 4's LSG-L02 — the MFA resolver EXECUTE-hygiene +
argument-binding row, held REGISTERED since P216) — the fourth-order
wave: the resolver's own assurance, pinned.

The finding (validated at source THIS session): the SECURITY DEFINER
resolver ``core.resolve_enforced_mfa_bindings(p_user_id)`` filters on
the SUPPLIED UUID, never consulting ``app.current_user_id`` — every
live caller happens to pass its own id, but the function trusts the
argument (an injection as the app role could enumerate another user's
org/role bindings). And the EXECUTE posture is broad: the §15 blanket
``GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA core... TO ledgersg_app``
rides over PostgreSQL's default PUBLIC execute — the live DB answers
``has_function_privilege('public', ...) = TRUE``.

The fix (schema rung v1.2.66 — FUNCTION ONLY, the census HOLDS at
42/141, the P134/P207 precedent): the resolver's WHERE gains the
GUC-binding arm — a non-NULL ``app.current_user_id`` that MISMATCHES
the argument answers the EMPTY set (never an error — the empty answer
is indistinguishable from "no bindings"); a NULL GUC (the
operator/CLI path with no login context) keeps the argument path (the
documented trusted-caller contract). The function-specific
REVOKE-FROM-PUBLIC + GRANT-TO-app pair lands after the blanket grant.

The gate rows:

1. the mismatched-argument truth rows (2) — under the app role with
   user A's GUC, a consult passing user B's id answers the EMPTY set
   (RED on the P219 tree: the argument is trusted);
2. the matching-argument control — the GUC-matching consult still
   answers the caller's own rows (green before and after);
3. the NULL-GUC trusted-caller control — no GUC set, the argument
   path keeps working (green before and after);
4. the EXECUTE-posture rows (2) — PUBLIC's has_function_privilege
   answers FALSE, the app role's answers TRUE;
5. the schema-file pins (2) — the rung's REVOKE/GRANT pair text +
   the comment's re-worded truth (the GUC-matching vocabulary).
"""

from __future__ import annotations

import uuid
from datetime import datetime
from pathlib import Path

import psycopg
import pytest

from apps.core.models import (
    AppUser,
    Organisation,
    OrganisationSetting,
    Role,
    UserOrganisation,
)

pytestmark = pytest.mark.django_db(transaction=True)

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_FILE = BACKEND_ROOT / "database_schema.sql"

APP_ROLE = "ledgersg_app"
APP_PASSWORD = "CHANGE_ME_IN_PRODUCTION"
RESOLVER_FN = "core.resolve_enforced_mfa_bindings"


def _user(email: str) -> AppUser:
    from django.utils import timezone as dj_tz

    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P220 {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),
    )


def _org(name: str) -> Organisation:
    return Organisation.objects.create(
        id=uuid.uuid4(),
        name=name,
        legal_name=f"{name} Pte Ltd",
        uen=f"P220{uuid.uuid4().hex[:6].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=False,
        fy_start_month=1,
    )


def _role(org: Organisation, name: str) -> Role:
    return Role.objects.create(
        org=org,
        name=name,
        description=f"P220 {name}",
        can_view_reports=True,
    )


def _accepted_member(
    org: Organisation, user: AppUser, role: Role
) -> UserOrganisation:
    return UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        invited_at=datetime.now(),
        accepted_at=datetime.now(),
    )


def _knob_on(org: Organisation, roles: list[str]) -> OrganisationSetting:
    return OrganisationSetting.objects.create(
        org=org,
        setting_key="require_mfa_for_roles",
        setting_value={"roles": roles},
        description="P220 test knob",
    )


def _substrate() -> tuple[Organisation, Role, AppUser]:
    """A knob-on org + a factor-less non-privileged listed member (the
    p207 house shape)."""
    org = _org(f"P220 Resolver Org {uuid.uuid4().hex[:4]}")
    role = _role(org, "Clerk")
    user = _user(f"p220_resolver_{uuid.uuid4().hex[:8]}@example.com")
    _accepted_member(org, user, role)
    _knob_on(org, ["Clerk"])
    return org, role, user


def _connect_as_app() -> psycopg.Connection:
    from django.conf import settings

    db = settings.DATABASES["default"]
    return psycopg.connect(
        host=db["HOST"] or "127.0.0.1",
        port=db["PORT"] or 5432,
        dbname=db["NAME"],
        user=APP_ROLE,
        password=APP_PASSWORD,
    )


# P235: the typed shape (the tests-tree mypy slice — the resolver's
# RETURNS TABLE(org_id UUID, org_name VARCHAR, role_name VARCHAR))
def _consult(
    conn: psycopg.Connection, user_id_str: str
) -> list[tuple[uuid.UUID, str, str]]:
    return conn.execute(
        "SELECT org_id, org_name, role_name "  # noqa: S608 — constant FN
        f"FROM {RESOLVER_FN}(%s)",
        (user_id_str,),
    ).fetchall()


# ---------------------------------------------------------------------------
# 1. the argument-binding truth rows (RED on the P219 tree)
# ---------------------------------------------------------------------------


class TestTheArgumentBindingP220:
    def test_a_mismatched_argument_answers_empty(self) -> None:
        """THE row the report demands: under the app role with user A's
        GUC (the login context the middleware sets), a consult passing
        user B's id answers the EMPTY set — the argument is never
        trusted over the caller's own identity. (RED on the P219
        tree: the function trusts the argument and answers B's
        bindings.)"""
        _org_a, _role_a, user_a = _substrate()
        _org_b, _role_b, user_b = _substrate()
        with _connect_as_app() as conn, conn.transaction():
            conn.execute(
                "SELECT set_config('app.current_user_id', %s, true)",
                (str(user_a.id),),
            )
            rows = _consult(conn, str(user_b.id))
        assert rows == [], (
            f"a mismatched argument must answer the empty set under a "
            f"non-NULL GUC — got {rows!r} (the argument-trust gap the "
            f"report names)"
        )

    def test_b_the_reverse_mismatch_answers_empty(self) -> None:
        """The symmetric row (B's GUC, A's argument) — the empty answer
        both ways, no directionality in the binding."""
        _org_a, _role_a, user_a = _substrate()
        _org_b, _role_b, user_b = _substrate()
        with _connect_as_app() as conn, conn.transaction():
            conn.execute(
                "SELECT set_config('app.current_user_id', %s, true)",
                (str(user_b.id),),
            )
            rows = _consult(conn, str(user_a.id))
        assert rows == [], (
            f"the reverse mismatch must answer the empty set too — got "
            f"{rows!r}"
        )

    def test_c_matching_argument_answers_own_rows(self) -> None:
        """The control: the GUC-matching consult (A's GUC + A's
        argument) still answers A's own binding rows — the standing
        R8-H3 contract, unchanged (green before and after)."""
        _org_a, _role_a, user_a = _substrate()
        with _connect_as_app() as conn, conn.transaction():
            conn.execute(
                "SELECT set_config('app.current_user_id', %s, true)",
                (str(user_a.id),),
            )
            rows = _consult(conn, str(user_a.id))
        assert len(rows) == 1, (
            f"the caller's own binding still answers — got {rows!r}"
        )
        assert rows[0][1].startswith("P220 Resolver Org")

    def test_d_null_guc_keeps_the_argument_path(self) -> None:
        """The trusted-caller control: with NO login context (the
        operator/psql path — no GUC set), the argument path keeps
        working (the CLI/management consult contract, unchanged)."""
        _org_a, _role_a, user_a = _substrate()
        with _connect_as_app() as conn, conn.transaction():
            rows = _consult(conn, str(user_a.id))
        assert len(rows) == 1, (
            f"the NULL-GUC trusted-caller path must keep the argument "
            f"contract — got {rows!r}"
        )


# ---------------------------------------------------------------------------
# 2. the EXECUTE-posture rows (RED on the P219 tree — live check)
# ---------------------------------------------------------------------------


class TestTheExecutePostureP220:
    def test_public_execute_is_revoked(self) -> None:
        """The report's own posture row: PUBLIC's EXECUTE on the
        resolver answers FALSE (RED on the P219 tree: PostgreSQL's
        default PUBLIC execute rides under the blanket grant)."""
        from django.db import connection

        with connection.cursor() as cur:
            cur.execute(
                "SELECT has_function_privilege('public', "
                "'core.resolve_enforced_mfa_bindings(uuid)', 'EXECUTE')"
            )
            public_ok = cur.fetchone()[0]
        assert public_ok is False, (
            "PUBLIC must NOT hold EXECUTE on the resolver — the "
            "function-specific revoke is the rung's own posture"
        )

    def test_the_app_role_keeps_execute(self) -> None:
        """The serving role's consult is the whole point of the
        resolver (the R8-H3 fix): the app role KEEPS EXECUTE."""
        from django.db import connection

        with connection.cursor() as cur:
            cur.execute(
                "SELECT has_function_privilege('ledgersg_app', "
                "'core.resolve_enforced_mfa_bindings(uuid)', 'EXECUTE')"
            )
            app_ok = cur.fetchone()[0]
        assert app_ok is True, (
            "the serving role must keep the consult (the R8-H3 fix's "
            "own path)"
        )


# ---------------------------------------------------------------------------
# 3. the schema-file pins (RED on the P219 tree — the rung's own text)
# ---------------------------------------------------------------------------


class TestTheSchemaFilePinsP220:
    def test_the_revoke_grant_pair_is_in_the_schema(self) -> None:
        """The rung's own text: the function-specific REVOKE from
        PUBLIC + GRANT to the app role ride in the schema file (the
        p213/p217 house convention for schema-side seams)."""
        s = SCHEMA_FILE.read_text(encoding="utf-8")
        # the pair rides line-wrapped in the schema (the §15 block's own
        # formatting) — normalise whitespace before the pin
        flat = " ".join(s.split())
        assert (
            "REVOKE EXECUTE ON FUNCTION "
            "core.resolve_enforced_mfa_bindings(UUID) FROM PUBLIC" in flat
        ), "the REVOKE-from-PUBLIC pair must ride in the schema file"
        assert (
            "GRANT EXECUTE ON FUNCTION "
            "core.resolve_enforced_mfa_bindings(UUID) TO ledgersg_app" in flat
        ), "the GRANT-to-app pair must ride in the schema file"

    def test_the_comment_carries_the_binding_truth(self) -> None:
        """The comment-truth leg: the rung's comment block names the
        GUC-binding vocabulary (the enforced truth, not the absolute
        claim the report flags)."""
        s = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "v1.2.67" in s, (
            "the schema version rung must be stamped"
        )
        # the comment block rides AT the resolver definition — anchor
        # there (the P221 v1.2.67 rung text now precedes it in the
        # changelog section; a version-string window no longer reaches)
        i = s.find("resolve_enforced_mfa_bindings")
        rung_blk = s[i : i + 4000]
        assert "app.current_user_id" in rung_blk, (
            "the rung's comment must name the GUC binding"
        )
        assert "the GUC-matching caller" in rung_blk, (
            "the re-worded truth vocabulary (the LSG-L02 comment leg)"
        )
        del i
