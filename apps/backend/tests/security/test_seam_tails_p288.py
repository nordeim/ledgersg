"""P288 Wave B — the seam tails' own tails (the P287 self-audit's
SB-L1 and SB-L2, validated at HEAD before this file was written;
the plan: docs/REMEDIATION_PLAN_2026-12-22_P288.md §1 Wave B).

SB-L1: apply_p286_rung.py's convalidated probe reported a PROBE
FAILURE ("?") with the CONFIRMED NOT VALID wording — an unobserved
state asserted as fact, and the probe's stderr never printed.

SB-L2: set-default-org's promote read its membership UNLOCKED
(deliberate — the P287 §3 decision 9 posture), so a revocation
landing between the fetch and the write made the write a 0-ROW
update; Django's save() never raises on it, and the view answered a
phantom 200 "Default organisation updated" having written nothing.
"""

from __future__ import annotations

import uuid
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from apps.core.models import AppUser, Organisation, UserOrganisation

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
P286_RUNG = REPO / "scripts" / "apply_p286_rung.py"


def _owner(email: str) -> AppUser:
    from django.utils import timezone as dj_tz

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P288 {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),  # P197: the verified gate
    )
    user.set_password("testpassword123")
    user.save()
    return user


def _two_orgs(email: str) -> tuple[AppUser, Organisation, Organisation]:
    from apps.core.services import organisation_service

    user = _owner(email)
    first = organisation_service.create_organisation(
        user=user,
        name=f"P288 Seam {email[:3]} One",
        legal_name=f"P288 Seam {email[:3]} One Pte Ltd",
        uen="T288SB0001",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M288SB001",
        gst_reg_date=date(2026, 1, 1),
        fy_start_month=1,
    )
    second = organisation_service.create_organisation(
        user=user,
        name=f"P288 Seam {email[:3]} Two",
        legal_name=f"P288 Seam {email[:3]} Two Pte Ltd",
        uen="T288SB0002",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M288SB002",
        gst_reg_date=date(2026, 1, 1),
        fy_start_month=1,
    )
    # the fixture contract: the newest org holds the default
    return user, first, second


class TestTheProbeHonestyP288:
    """SB-L1: the convalidated probe's wording is THREE-WAY — a
    probe failure is its own UNKNOWN state (with the probe's stderr
    printed), never the CONFIRMED NOT VALID wording."""

    def test_b1a_the_probe_failure_is_its_own_wording(self) -> None:
        source = P286_RUNG.read_text(encoding="utf-8")
        # the three observed states are three distinct branches
        assert '"t"' in source, "the VALIDATED arm"
        assert '"f"' in source, "the observed-NOT-VALID arm"
        assert '"?"' in source, "the probe-failure sentinel"
        # the failure arm NEVER claims the unobserved state
        assert "UNKNOWN" in source, (
            "a failed probe reports the validated state as UNKNOWN — "
            "never NOT VALID (the unobserved assertion the pre-P288 "
            "wording made)"
        )
        assert "probe failed" in source, (
            "the operator sees WHY the probe failed"
        )

    def test_b1b_the_probe_failure_prints_its_stderr(self) -> None:
        source = P286_RUNG.read_text(encoding="utf-8")
        # the probe's own stderr rides the UNKNOWN wording (the
        # operator's reconciliation signal — the pre-P288 shape
        # never printed it)
        probe_region = source.split("fk_state = subprocess.run(")[1]
        assert "fk_state.stderr" in probe_region, (
            "the probe's stderr is printed alongside the UNKNOWN "
            "wording"
        )
        assert "probe failed" in probe_region


class TestThePhantomSuccessP288:
    """SB-L2: a membership revoked between the view's unlocked fetch
    and the promote's write is the typed 409
    membership_revoked_midrequest — the demotions roll back, never a
    phantom 200 that wrote nothing."""

    def test_b2a_the_revoked_membership_flip_answers_409(
        self, api_client: Any
    ) -> None:
        from django.db.models.query import QuerySet

        from apps.core.services.auth_service import generate_tokens

        user, target_org, _other = _two_orgs(
            "b2-phantom@p288.example.com"
        )
        tokens = generate_tokens(user)
        api_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens['access']}"
        )
        membership = UserOrganisation.objects.get(
            user=user, org=target_org
        )

        # the revocation seam: the membership vanishes between the
        # view's fetch and the promote's write. The hook fires at
        # the promote's write itself — whichever shape it takes
        # (save() pre-fix, the rowcount-aware update() post-fix).
        revoked: list[bool] = []
        real_save = UserOrganisation.save

        def save_with_revocation(
            self: UserOrganisation, *args: Any, **kw: Any
        ) -> None:
            if (
                self.pk == membership.pk
                and self.is_default
                and not revoked
            ):
                revoked.append(True)
                UserOrganisation.objects.filter(pk=self.pk).delete()
            return real_save(self, *args, **kw)

        real_update = QuerySet.update

        def update_with_revocation(
            self: QuerySet[Any], **kw: Any
        ) -> int:
            if (
                kw.get("is_default") is True
                and not revoked
                and self.model is UserOrganisation
                and self.filter(pk=membership.pk).exists()
            ):
                revoked.append(True)
                UserOrganisation.objects.filter(pk=membership.pk).delete()
            return real_update(self, **kw)

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                UserOrganisation, "save", save_with_revocation
            )
            mp.setattr(QuerySet, "update", update_with_revocation)
            response = api_client.post(
                "/api/v1/auth/set-default-org/",
                {"org_id": str(target_org.id)},
                format="json",
            )
        assert revoked, "the revocation seam was exercised"
        assert response.status_code == 409, (
            "a flip whose membership vanished mid-request is a "
            "conflict-shaped refusal — never the phantom 200 that "
            f"wrote nothing (got {response.status_code})"
        )
        body = response.json()
        assert (
            body["error"]["code"] == "membership_revoked_midrequest"
        )
        # the demotions rolled back with it: the prior default STANDS
        assert UserOrganisation.objects.filter(
            user=user, is_default=True
        ).count() == 1

    def test_b2b_the_healthy_flip_still_answers_200(
        self, api_client: Any
    ) -> None:
        """The control: with the membership intact, the flip lands
        exactly as before — the B2 rowcount awareness changes nothing
        on the healthy path."""
        from apps.core.services.auth_service import generate_tokens

        user, target_org, _other = _two_orgs("b2-healthy@p288.example.com")
        tokens = generate_tokens(user)
        api_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens['access']}"
        )
        response = api_client.post(
            "/api/v1/auth/set-default-org/",
            {"org_id": str(target_org.id)},
            format="json",
        )
        assert response.status_code == 200
        assert response.json()["default_org"]["id"] == str(target_org.id)
        assert UserOrganisation.objects.filter(
            user=user, org=target_org, is_default=True
        ).exists()
