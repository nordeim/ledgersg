"""P287 Wave B5/B8 — the set-default-org flip's own failure modes
(the P286 self-audit's L-4 and I-4;
``docs/REMEDIATION_PLAN_2026-12-22_P287.md`` §1 Wave B, §3 decision
9).

L-4 (the untyped race 500): two concurrent flips can interleave into
the v1.2.98 one-default partial unique index's IntegrityError (or a
row-lock deadlock on the unordered demotion loop) — the index is the
GUARD (one flip wins, no corruption), but the loser's failure mode
was an untyped 500. The fix: the demotion loop reads in deterministic
pk order (the lock order), and the unique-index IntegrityError
surfaces as the typed 409 ``default_org_flip_conflict`` (retry).

I-4 (the misleading copy): the refusal rendered "This organisation
is deactivated" even when the org row was INVISIBLE to the caller
(RLS-invisible — the defensive branch), not deactivated. The copy
now covers both truths.
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import Any

import pytest
from django.db import IntegrityError

from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db


def _owner(email: str) -> AppUser:
    from django.utils import timezone as dj_tz

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P287 {email}",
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


def _two_orgs(email: str) -> tuple[AppUser, Organisation, Organisation]:
    user = _owner(email)
    first = _create_org(user, f"P287 Flip {email[:3]} One", "T287FL0001")
    second = _create_org(user, f"P287 Flip {email[:3]} Two", "T287FL0002")
    # the fixture contract: the newest org holds the default
    return user, first, second


class TestTheConcurrentFlipFailureMode:
    def test_b5_the_unique_index_conflict_is_a_typed_409(
        self, api_client: Any
    ) -> None:
        """B5 (§3 decision 9): the promote that loses the one-default
        unique-index race (a concurrent flip's promotion landed
        first) surfaces as the typed 409 default_org_flip_conflict —
        one flip wins, the loser gets an honest retryable refusal,
        never an untyped 500."""
        from apps.core.services.auth_service import generate_tokens

        user, target_org, _other = _two_orgs(
            "b5-conflict@p287.example.com"
        )
        tokens = generate_tokens(user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

        # simulate the lost race: the promotion's write hits the
        # v1.2.98 one-default partial unique index (a concurrent
        # flip's promotion committed first) — the loser's shape.
        # P288/B2 rider: the promote became a ROWCOUNT-AWARE
        # queryset.update() (the phantom-200 fix), so the seam rides
        # the update — the unique-index IntegrityError the real race
        # raises is the same exception either way.
        from django.db.models.query import QuerySet

        real_update = QuerySet.update

        def racing_update(self: QuerySet[Any], **kw: Any) -> int:
            if kw.get("is_default") is True:
                raise IntegrityError(
                    'duplicate key value violates unique constraint '
                    '"uq_user_organisation_one_default"'
                )
            return real_update(self, **kw)

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(QuerySet, "update", racing_update)
            response = api_client.post(
                "/api/v1/auth/set-default-org/",
                {"org_id": str(target_org.id)},
                format="json",
            )
        assert response.status_code == 409, (
            f"the lost flip race is a typed 409, never a 500 (got "
            f"{response.status_code}: {response.content[:200]!r})"
        )
        body = response.json()
        code = body.get("error", {}).get("code")
        assert code == "default_org_flip_conflict", (
            f"the typed refusal names the conflict (got {code!r})"
        )

    def test_b5b_the_demotion_loop_locks_in_pk_order(self) -> None:
        """B5's other arm: the demotion loop's queryset reads in
        deterministic pk order (two concurrent flips take the row
        locks in the SAME order — the deadlock-free shape; the
        pre-P287 loop read in the engine's arbitrary return order)."""
        import inspect

        from apps.core.views import auth as core_views_auth

        # the view is decorator-wrapped (api_view) — the source pin
        # rides the MODULE (the .order_by("pk") site is the demotion
        # loop this wave added)
        source = inspect.getsource(core_views_auth)
        assert '.order_by("pk")' in source, (
            "the demotion loop must lock in deterministic pk order "
            "(the concurrent-flip deadlock shape)"
        )


class TestTheInvisibleOrgCopy:
    def test_b8_the_refusal_covers_both_truths(
        self, api_client: Any
    ) -> None:
        """B8 (I-4): an org the caller cannot SEE (the defensive
        RLS-invisible branch — the membership exists but the row
        reads as absent) refuses with a copy covering BOTH truths
        ('deactivated or not visible'), never the misleading
        deactivated-only message."""
        from apps.core.services.auth_service import generate_tokens

        user, target_org, _other = _two_orgs(
            "b8-invisible@p287.example.com"
        )
        tokens = generate_tokens(user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

        # the defensive branch's shape: the org row reads as absent
        # (the membership still resolves — the RLS-invisible exhibit)
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                Organisation.objects,
                "filter",
                lambda *a, **k: Organisation.objects.none(),
            )
            response = api_client.post(
                "/api/v1/auth/set-default-org/",
                {"org_id": str(target_org.id)},
                format="json",
            )
        assert response.status_code == 403, response.content
        body = response.json()
        assert body.get("error", {}).get("code") == "organisation_inactive"
        message = body.get("error", {}).get("message", "")
        assert "not visible" in message, (
            f"the copy must cover the invisible truth too (got {message!r})"
        )
