"""P286 Wave D — the schema rung v1.2.98 (the registered rung family;
``docs/REMEDIATION_PLAN_2026-12-22_P286.md`` §1 Wave D, §3 decisions
1/3/4).

D1 (the six REVOKEs, report 5's H-04 extension): six auth tables
carry a DELETE grant for ``ledgersg_app`` but NO DELETE policy —
``core.totp_device``, ``core.totp_recovery_code``,
``core.webauthn_credential``, ``core.webauthn_challenge``,
``core.password_reset_token``, ``core.email_verification_token``. No
production code path deletes them (tokens consume via used-shaped
flags, devices revoke softly) — the least-privilege answer is the
REVOKE, not a policy granting a capability nothing exercises (§3
decision 3).

D2 (the one-default invariant, report 4's F-M01 schema half): the
P285/C3 demotion made one-default behavioural; the partial unique
index ``uq_user_organisation_one_default (user_id) WHERE is_default``
makes it STRUCTURAL (§3 decision 1 — the demote-then-create order is
the index's own precondition).

D3 (the registered RESTRICT, report 5's L-01): ``journal.entry``'s
org FK goes CASCADE → RESTRICT — the immutable GL can never read as
org-delete-cascadable (the no-delete trigger stays belt-and-braces;
the retention path is untouched — per-row, its own role + guards).

D4: the rung script + the schema file's own arms (v1.2.98).
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import pytest
from django.db import IntegrityError, connection

from apps.core.models import AppUser, Organisation, UserOrganisation

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
RUNG_SCRIPT = REPO / "scripts" / "apply_p286_rung.py"

THE_SIX = (
    "totp_device",
    "totp_recovery_code",
    "webauthn_credential",
    "webauthn_challenge",
    "password_reset_token",
    "email_verification_token",
)


def _q(sql: str, params: list[str] | None = None) -> list[tuple[Any]]:
    with connection.cursor() as cur:
        cur.execute(sql, params or [])
        return list(cur.fetchall())


class TestTheSixRevokesP286:
    def test_d1_no_delete_grant_without_delete_policy(self) -> None:
        """The least-privilege census (report 5's H-04 exhibit, run
        LIVE): ZERO tables may carry a ledgersg_app DELETE grant
        without a DELETE policy — the pre-P286 shape carried six."""
        rows = _q(
            "SELECT DISTINCT t.tablename FROM pg_tables t "
            "JOIN information_schema.role_table_grants g "
            "  ON g.table_schema = t.schemaname "
            " AND g.table_name = t.tablename "
            " AND g.grantee = 'ledgersg_app' "
            " AND g.privilege_type = 'DELETE' "
            "WHERE t.schemaname IN "
            "  ('core','coa','gst','journal','invoicing','banking','audit') "
            "AND t.tablename NOT LIKE 'django_%%' "
            "AND t.tablename NOT LIKE 'auth_%%' "
            "AND t.tablename NOT LIKE 'token_blacklist_%%' "
            "AND NOT EXISTS ("
            "  SELECT 1 FROM pg_policies p "
            "  WHERE p.schemaname = t.schemaname "
            "   AND p.tablename = t.tablename AND p.cmd = 'DELETE')"
        )
        offenders = sorted(r[0] for r in rows)
        assert offenders == [], (
            f"every ledgersg_app DELETE grant must pair with a DELETE "
            f"policy or be REVOKED (offenders: {offenders})"
        )

    def test_d1b_the_rung_names_the_six(self) -> None:
        """The source pin: the rung script carries all six REVOKEs by
        name (a held volume picks the arms up without a rebuild)."""
        src = RUNG_SCRIPT.read_text(encoding="utf-8")
        for table in THE_SIX:
            assert f"REVOKE DELETE ON core.{table} FROM ledgersg_app" in src, (
                f"the rung must REVOKE DELETE on core.{table}"
            )


class TestTheOneDefaultInvariantP286:
    def test_d2_a_second_default_is_refused_structurally(self) -> None:
        """The structural exhibit: a DIRECT second default for the
        same user (bypassing every service seam) is refused by the
        partial unique index — the invariant no longer depends on the
        demotion discipline alone."""
        from django.utils import timezone as dj_tz

        from apps.core.models import Role

        user = AppUser.objects.create(
            id=uuid.uuid4(),
            email="d2-index@p286.example.com",
            full_name="P286 D2",
            is_active=True,
            email_verified_at=dj_tz.now(),
        )
        org1 = Organisation.objects.create(
            name="P286 D2 One", uen="T286D20001"
        )
        org2 = Organisation.objects.create(
            name="P286 D2 Two", uen="T286D20002"
        )
        now = dj_tz.now()
        UserOrganisation.objects.create(
            user=user, org=org1,
            role=Role.objects.create(org=org1, name="Owner"),
            is_default=True, accepted_at=now,
        )
        with pytest.raises(IntegrityError):
            UserOrganisation.objects.create(  # the direct second default
                user=user, org=org2,
                role=Role.objects.create(org=org2, name="Owner"),
                is_default=True, accepted_at=now,
            )

    def test_d2b_non_default_memberships_stay_unbounded(self) -> None:
        """The partial arm: any number of NON-default memberships per
        user stay legal (the index is partial, not total)."""
        from django.utils import timezone as dj_tz

        from apps.core.models import Role

        user = AppUser.objects.create(
            id=uuid.uuid4(),
            email="d2b-partial@p286.example.com",
            full_name="P286 D2b",
            is_active=True,
            email_verified_at=dj_tz.now(),
        )
        orgs = [
            Organisation.objects.create(
                name=f"P286 D2b {i}", uen=f"T286D2{i:04d}"
            )
            for i in range(3)
        ]
        now = dj_tz.now()
        UserOrganisation.objects.create(  # the one default
            user=user, org=orgs[0],
            role=Role.objects.create(org=orgs[0], name="Owner"),
            is_default=True, accepted_at=now,
        )
        for org in orgs[1:]:  # two more NON-default memberships
            UserOrganisation.objects.create(
                user=user, org=org,
                role=Role.objects.create(org=org, name="Member"),
                is_default=False, accepted_at=now,
            )
        assert (
            UserOrganisation.objects.filter(user=user).count() == 3
        ), "non-default memberships are unbounded (the partial index)"


class TestTheJournalEntryRestrictP286:
    def test_d3_the_org_fk_action_is_restrict(self) -> None:
        """The registered arm (report 5's L-01): journal.entry's org FK
        reads ON DELETE RESTRICT — never CASCADE (the immutable GL is
        not org-delete-cascadable)."""
        rows = _q(
            "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
            "WHERE conrelid = 'journal.entry'::regclass "
            "AND contype = 'f' AND conkey = ARRAY["
            "  (SELECT attnum FROM pg_attribute "
            "   WHERE attrelid = 'journal.entry'::regclass "
            "   AND attname = 'org_id')]::smallint[]"
        )
        assert rows, "journal.entry must carry the org_id FK"
        actions = [r[0] for r in rows]
        assert any("RESTRICT" in a for a in actions), (
            f"the org FK must be ON DELETE RESTRICT (got {actions})"
        )
        assert not any("CASCADE" in a for a in actions), (
            f"no CASCADE may remain on the org FK (got {actions})"
        )


class TestTheRungScriptP286:
    def test_d4_the_rung_script_contract(self) -> None:
        """The source pin: the rung names v1.2.98, stamps through the
        shared stamper, honors the already-ahead exit 3, and carries
        the duplicate-adjudication preflight (a held volume with
        legacy multi-default rows must not fail the index build)."""
        src = RUNG_SCRIPT.read_text(encoding="utf-8")
        assert "1.2.98" in src, "the rung must name its version"
        assert "_stamp_schema_rung" in src, (
            "the stamp rides the shared stamper"
        )
        assert "returncode == 3" in src, (
            "the already-ahead no-op is honored, never fatal"
        )
        assert "uq_user_organisation_one_default" in src, (
            "the one-default partial unique index rides the rung"
        )
        assert "ON DELETE RESTRICT" in src, (
            "the journal.entry RESTRICT rides the rung"
        )
