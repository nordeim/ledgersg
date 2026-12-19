"""P256 TDD module (Wave B) — the refresh-path RLS fence
(the 2026-12-19 audit cohort's H02 family: `LSG19-H02`,
`LSG20-H03`, `LSG21-H03`, `LSG22-M03`).

The validated bug (proven at the DB this session): the refresh path
runs ``SELECT ... FROM core.session_revoke`` with NO
``app.current_user_id`` GUC anywhere in the transaction — the
unauthenticated route carries no middleware context, and under the
serving role ``ledgersg_app`` the FORCE RLS policy
``user_id = core.current_user_id()`` hides EVERY revocation row
(0 rows visible without the GUC, 1 with it — the live probe). The
suite never caught it because pytest connects as the superuser
``ledgersg`` (RLS bypass) — the audit's exact blind spot.

The rows:
- b1  the service sets the GUC before the SessionRevoke lookup (the
      SQL-level assertion — the captured-query scan for the
      ``set_config`` statement preceding the session_revoke SELECT).
- b2  the app-role DB-level regression: as ``ledgersg_app`` (the
      RLS-bound role), a revoke row is visible ONLY with the GUC set
      (the fence's own read posture under the serving role).
- b3  the source-scan row: ``set_config('app.current_user_id'`` (or
      the shared ``set_login_user_context`` seam) is present in
      ``refresh_access_token`` — the bug class cannot return silently.

The plan: ``docs/REMEDIATION_PLAN_2026-12-19_P256.md`` §1 Wave B.
"""

from __future__ import annotations

import re
import uuid as uuid_mod
from pathlib import Path

import pytest
from django.db import connection
from django.test import TransactionTestCase

pytestmark = pytest.mark.django_db  # TransactionTestCase owns its own transactionality

_AUTH_SERVICE_PATH = Path(__file__).resolve().parents[2] / "apps/core/services/auth_service.py"


class TestRefreshRlsFenceP256(TransactionTestCase):
    """The refresh fence's RLS admission — the H02 family's rows."""

    def test_b1_the_guc_precedes_the_revoke_lookup(self) -> None:
        """The refresh path must set ``app.current_user_id`` BEFORE the
        SessionRevoke SELECT — the captured-query order assertion."""
        from apps.core.models import AppUser, SessionRevoke
        from apps.core.services.auth_service import generate_tokens, refresh_access_token

        user = AppUser.objects.create(
            id=uuid_mod.uuid4(),
            email=f"b1_{uuid_mod.uuid4().hex[:8]}@example.com",
            is_active=True,
            email_verified_at=__import__("django.utils.timezone", fromlist=["timezone"]).now(),
        )
        # a logged-out lineage: the revoke row the fence must see
        SessionRevoke.objects.create(user_id=user.id, sid="p256-b1-sid", reason="LOGOUT")
        tokens = generate_tokens(user)
        # mint a refresh token whose sid is NOT the revoked one (the
        # sibling-of-lineage shape: the fence must still refuse it)
        from django.test.utils import CaptureQueriesContext

        with CaptureQueriesContext(connection) as ctx:
            import contextlib

            with contextlib.suppress(Exception):  # noqa: S110 — the refusal IS the expected shape; the GUC-order assertion below is the point
                refresh_access_token(tokens["refresh"])
        queries = [q["sql"] for q in ctx.captured_queries]
        set_config_idx = next(
            (i for i, q in enumerate(queries) if "set_config('app.current_user_id'" in q),
            None,
        )
        revoke_idx = next(
            (i for i, q in enumerate(queries) if "session_revoke" in q and "SELECT" in q.upper()),
            None,
        )
        assert set_config_idx is not None, (
            "P256 b1 RED: the refresh path never sets app.current_user_id "
            "before the SessionRevoke lookup — under ledgersg_app the "
            "FORCE RLS policy hides every revocation row (the audits' "
            "H02: a logged-out lineage's sibling refresh token mints a "
            "fresh pair)."
        )
        assert revoke_idx is not None
        assert set_config_idx < revoke_idx, (
            "the GUC must be set BEFORE the session_revoke SELECT "
            f"(got set_config at {set_config_idx}, revoke at {revoke_idx})"
        )

    def test_b2_the_app_role_fence_visibility(self) -> None:
        """As ``ledgersg_app`` (the RLS-bound serving role), the revoke
        row is visible ONLY with the GUC set — the DB-level proof the
        fence's read depends on (the audit's own evidence). The row is
        written THROUGH the app role itself (the RLS insert policy
        admits the GUC-matching row), so no superuser-side row is
        needed; the visibility contrast is then probed both ways."""
        import psycopg
        from django.conf import settings

        from apps.core.models import AppUser

        user = AppUser.objects.create(
            id=uuid_mod.uuid4(),
            email=f"b2_{uuid_mod.uuid4().hex[:8]}@example.com",
            is_active=True,
            email_verified_at=__import__("django.utils.timezone", fromlist=["timezone"]).now(),
        )
        sid = f"p256-b2-{uuid_mod.uuid4().hex[:8]}"
        db = settings.DATABASES["default"]
        conn = psycopg.connect(
            host=db["HOST"],
            port=db["PORT"],
            dbname=db["NAME"],
            user="ledgersg_app",
            password="CHANGE_ME_IN_PRODUCTION",
        )
        try:
            # (a) the row written through the app role WITH the GUC —
            # the insert policy admits the GUC-matching lineage
            with conn.transaction():
                conn.execute(
                    "SELECT set_config('app.current_user_id', %s, true)",
                    [str(user.id)],
                )
                conn.execute(
                    "INSERT INTO core.session_revoke (user_id, sid, reason) "
                    "VALUES (%s, %s, 'LOGOUT')",
                    (str(user.id), sid),
                )
            # (b) a FRESH connection (no GUC) must see ZERO rows — the
            # fence's blindness under the serving role (the bug)
            blind_row = conn.execute(
                "SELECT count(*) FROM core.session_revoke WHERE sid = %s",
                (sid,),
            ).fetchone()
            assert blind_row is not None
            blind = blind_row[0]
            assert blind == 0, (
                "without the GUC the app role must see NO revoke rows "
                "(the FORCE RLS policy) — the fence's blindness"
            )
            # (c) with the GUC the same row is visible — the fence's
            # own read once the service sets it
            with conn.transaction():
                conn.execute(
                    "SELECT set_config('app.current_user_id', %s, true)",
                    [str(user.id)],
                )
                seen_row = conn.execute(
                    "SELECT count(*) FROM core.session_revoke WHERE sid = %s",
                    (sid,),
                ).fetchone()
                assert seen_row is not None
                seen = seen_row[0]
                assert seen == 1, (
                    "with the GUC the app role must see the revoke row — "
                    "the fence's own read once the service sets it"
                )
        finally:
            # cleanup as the superuser (RLS-free) — the app-role row
            from django.db import connection as dj_conn

            with dj_conn.cursor() as cur:
                cur.execute("DELETE FROM core.session_revoke WHERE sid = %s", (sid,))
            conn.close()
            user.delete()

    def test_b3_the_source_scan(self) -> None:
        """The refresh service must carry the GUC seam — the source
        discipline row (the class cannot return silently)."""
        source = _AUTH_SERVICE_PATH.read_text()
        pattern = re.compile(r"set_config\('app\.current_user_id'|set_login_user_context\(")
        refresh_body = _extract_function(source, "refresh_access_token")
        assert refresh_body, "the refresh_access_token body must be found"
        assert pattern.search(refresh_body), (
            "P256 b3 RED: refresh_access_token carries no "
            "app.current_user_id GUC seam (neither the raw set_config nor "
            "the shared set_login_user_context) — the RLS fence is blind "
            "under the serving role."
        )


def _extract_function(source: str, name: str) -> str | None:
    """The function's source slice (the def line to the next
    same-indentation def) — a small, dependency-free extractor."""
    lines = source.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith(f"def {name}("):
            start = i
            break
    if start is None:
        return None
    indent = len(lines[start]) - len(lines[start].lstrip())
    out = [lines[start]]
    for line in lines[start + 1 :]:
        if (
            line.strip()
            and (len(line) - len(line.lstrip())) <= indent
            and line.lstrip().startswith(("def ", "class ", "@"))
        ):
            break
        out.append(line)
    return "\n".join(out)
