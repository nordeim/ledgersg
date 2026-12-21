"""P286 Wave A — the org-creation correctness (the P285/C3 defect's own
audit; ``docs/REMEDIATION_PLAN_2026-12-22_P286.md`` §1 Wave A).

A1 (the GUC clobber): the P285/C3 demotion loop sets
``app.current_org_id`` to each PRIOR org and never restores it — every
query after ``_assign_owner_role`` in ``create_organisation``'s atomic
runs under the WRONG org's RLS context. The ``_seed_tax_codes`` INSERTs
(they run AFTER the loop, line-order 192→195) are refused under the
serving role (``rls_insert_tax_code`` checks
``org_id = core.current_org_id()``); the pytest lane's superuser
connection made RLS inert — the structural blind spot this lane closes.
The fix reorders to demote-then-create with the GUC restored to the new
org between them (also the v1.2.98 one-default partial unique index's
own precondition — the P285 order would collide with the index).

A2 (the chokepoint's last bypass): ``set-default-org`` never checked
``is_active`` (the C2 middleware chokepoint is bypassed by the one
endpoint that mints the audit-attribution default), and its UPDATEs are
org-scoped RLS no-ops under the serving role on the non-org-scoped
route (the middleware sets only ``current_user_id`` there) — the flip
silently lands NOTHING under ``ledgersg_app``. The fix refuses the
inactive target typed and performs the flip under per-row org contexts
(the demotion loop's own precedent).
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import Any

import pytest

from apps.core.models import AppUser, Organisation, UserOrganisation

pytestmark = pytest.mark.django_db


def _owner(email: str) -> AppUser:
    from django.utils import timezone as dj_tz

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P286 {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),  # P197: the verified gate
    )
    user.set_password("testpassword123")
    user.save()
    return user


def _create_org(user: AppUser, name: str, uen: str) -> Organisation:
    from apps.core.services import organisation_service

    return organisation_service.create_organisation(
        user=user,
        name=name,
        legal_name=f"{name} Pte Ltd",
        uen=uen,
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"M{uen[:8]}",
        gst_reg_date=date(2026, 1, 1),
        fy_start_month=1,
    )


def _set_role(role: str) -> None:
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute(f"SET LOCAL ROLE {role}")


def _reset_role() -> None:
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute("RESET ROLE")


def _current_setting(name: str) -> str:
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute("SELECT current_setting(%s)", [name])
        row = cursor.fetchone()
    return str(row[0]) if row and row[0] is not None else ""


class TestTheDemotionGucRestore:
    """A1 — the GUC context after the demotion loop is the NEW org."""

    def test_a1a_guc_reads_the_new_org_after_creation(self) -> None:
        """The superuser-observable exhibit: ``set_config(..., true)``
        inside the service's savepoint persists to the test's outer
        transaction — the clobbered value (the LAST prior org) is
        readable AFTER the call returns."""
        user = _owner("a1a-guc@p286.example.com")
        first = _create_org(user, "P286 GUC One", "T286GU0001")
        second = _create_org(user, "P286 GUC Two", "T286GU0002")

        guc = _current_setting("app.current_org_id")
        assert guc == str(second.id), (
            f"app.current_org_id must read the NEW org after "
            f"create_organisation (got {guc!r}; the P285/C3 demotion "
            f"loop left it at the prior org {first.id})"
        )

    def test_a1b_app_role_second_org_creation_lands(self) -> None:
        """The serving-role exhibit (the lane the P285 wave lacked):
        under ``ledgersg_app`` with the middleware's user context, the
        second organisation's creation must COMPLETE — the tax-code
        seed INSERTs ride the new org's own RLS context, not the
        demoted prior's."""
        from django.db import connection

        from apps.core.models import TaxCode

        user = _owner("a1b-approle@p286.example.com")
        _create_org(user, "P286 Role One", "T286RL0001")
        assert (
            UserOrganisation.objects.filter(
                user=user, is_default=True
            ).count()
            == 1
        ), "the fixture's first org is the single default"

        # The middleware's non-org-scoped contract: the user context,
        # no org context. The service sets the org GUC itself.
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT set_config('app.current_user_id', %s, true)",
                [str(user.id)],
            )
        _set_role("ledgersg_app")
        try:
            second = _create_org(user, "P286 Role Two", "T286RL0002")
        finally:
            _reset_role()

        # The demotion held (one default, the newest org's)
        defaults = list(
            UserOrganisation.objects.filter(user=user, is_default=True)
        )
        assert len(defaults) == 1, (
            f"one default, always (got {len(defaults)})"
        )
        assert defaults[0].org_id == second.id

        # The tax-code seed LANDED under the serving role — the
        # clobbered-GUC shape refused these INSERTs (the RLS WITH
        # CHECK read the prior org's context).
        seeded = TaxCode.objects.filter(org_id=second.id).count()
        assert seeded > 0, (
            "the new org's tax-code seed must land under ledgersg_app "
            "(the P285/C3 loop left the GUC at the prior org — the "
            "INSERTs were refused by rls_insert_tax_code)"
        )


class TestSetDefaultOrgRefusals:
    """A2 — the inactive refusal + the serving-role flip."""

    def _two_orgs(self, email: str) -> tuple[AppUser, Organisation, Organisation]:
        user = _owner(email)
        first = _create_org(user, f"P286 SD {email[:3]} One", "T286SD0001")
        second = _create_org(user, f"P286 SD {email[:3]} Two", "T286SD0002")
        # the fixture contract: the newest org holds the default
        return user, first, second

    def test_a2a_inactive_target_refuses_typed(self, api_client: Any) -> None:
        from apps.core.services.auth_service import generate_tokens

        user, _first, target = self._two_orgs("a2a-inactive@p286.example.com")
        target.is_active = False
        target.save(update_fields=["is_active", "updated_at"])

        tokens = generate_tokens(user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        response = api_client.post(
            "/api/v1/auth/set-default-org/",
            {"org_id": str(target.id)},
            format="json",
        )
        assert response.status_code == 403, response.content
        code = response.json().get("error", {}).get("code")
        assert code == "organisation_inactive", (
            f"the typed refusal must name the inactive org (got {code!r})"
        )
        target.refresh_from_db()
        assert target.is_active is False, "no reactivation side effect"

    def test_a2b_app_role_flip_lands(self, api_client: Any) -> None:
        """The serving-role exhibit: under ``ledgersg_app`` the flip
        must actually LAND — the pre-fix shape's org-scoped UPDATE
        policies silently no-op'd both the demotion and the promotion
        on this non-org-scoped route."""
        from apps.core.services.auth_service import generate_tokens

        user, target_org, other_org = self._two_orgs(
            "a2b-approle@p286.example.com"
        )
        # fixture invariant: the newest org (other_org) holds the default
        assert (
            UserOrganisation.objects.filter(
                user=user, org=other_org, is_default=True
            ).count()
            == 1
        )

        tokens = generate_tokens(user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        _set_role("ledgersg_app")
        try:
            response = api_client.post(
                "/api/v1/auth/set-default-org/",
                {"org_id": str(target_org.id)},
                format="json",
            )
        finally:
            _reset_role()
        assert response.status_code == 200, response.content

        target_membership = UserOrganisation.objects.get(
            user=user, org=target_org
        )
        other_membership = UserOrganisation.objects.get(
            user=user, org=other_org
        )
        assert target_membership.is_default is True, (
            "the promotion must LAND under ledgersg_app (the pre-fix "
            "org-scoped UPDATE policy no-op'd it on the non-org route)"
        )
        assert other_membership.is_default is False, (
            "the prior default must demote under ledgersg_app"
        )

    def test_a2c_active_target_still_flips_superuser_lane(
        self, api_client: Any
    ) -> None:
        """The standing happy path holds (the superuser lane the old
        tests pinned — kept as the non-regression row)."""
        from apps.core.services.auth_service import generate_tokens

        user, target_org, other_org = self._two_orgs(
            "a2c-happy@p286.example.com"
        )
        tokens = generate_tokens(user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        response = api_client.post(
            "/api/v1/auth/set-default-org/",
            {"org_id": str(target_org.id)},
            format="json",
        )
        assert response.status_code == 200, response.content
        assert (
            UserOrganisation.objects.get(user=user, org=target_org).is_default
            is True
        )
        assert (
            UserOrganisation.objects.get(user=user, org=other_org).is_default
            is False
        )
