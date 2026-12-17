"""P237 / Leg D (M06's audit-recommended minimum — the neutral
duplicate-UEN copy; the plan:
``docs/REMEDIATION_PLAN_2026-12-17_P237.md``).

The pre-fix posture (LSG11-M04 / LSG13-M04 / LSG14-M04 / LSG15-M08):

- global UEN uniqueness + the explicit "An organisation with this
  UEN already exists." field error on three paths (the serializer
  guard ``ensure_uen_available``, the create service's IntegrityError
  fallback, the PATCH view's IntegrityError fallback) — any caller's
  is-this-UEN-registered probe gets a confirmed answer (the
  existence oracle), and a first registrant can squat a third
  party's UEN with no audited recovery path.

The fix this wave (the reports' minimum: "neutral unauthenticated
errors... preserve duplicate protection without making it an
existence oracle"): ONE neutral copy on all three sites — the
refusal states that the UEN cannot be registered here and that
verified entity ownership is required; it never confirms whether
the UEN is taken. The duplicate PROTECTION is unchanged (the DB
UNIQUE constraint and the refusal itself). The claim-then-verify
lifecycle (time-limited reservations, audited dispute/transfer,
verified ownership) stays REGISTERED — its own schema-rung wave.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from rest_framework import serializers as drf_serializers

from apps.core.models import AppUser, Organisation
from apps.core.serializers.organisation import ensure_uen_available
from apps.core.services.organisation_service import create_organisation

pytestmark = pytest.mark.django_db

# the neutral copy — the one message all three sites carry (the
# pre-P237 disclosing copy read "An organisation with this UEN
# already exists.")
NEUTRAL = "verified entity ownership is required"
DISCLOSING = "already exists"

_SOURCES = (
    Path(__file__).resolve().parents[2]
    / "apps"
    / "core"
    / "serializers"
    / "organisation.py",
    Path(__file__).resolve().parents[2]
    / "apps"
    / "core"
    / "services"
    / "organisation_service.py",
    Path(__file__).resolve().parents[2] / "apps" / "core" / "views" / "organisations.py",
)


class TestTheNeutralDuplicateCopyP237:
    def test_d1_the_guard_answers_the_neutral_copy(
        self, test_organisation: Organisation
    ) -> None:
        """THE RED row: the serializer guard on a taken UEN refuses
        with the NEUTRAL copy — the disclosure ("already exists") is
        gone; the refusal itself (duplicate protection) stands."""
        with pytest.raises(drf_serializers.ValidationError) as raised:
            ensure_uen_available(test_organisation.uen)
        message = str(raised.value)
        assert DISCLOSING not in message, (
            "the existence-oracle disclosure is gone"
        )
        assert NEUTRAL in message, "the neutral ownership copy rides the refusal"

    def test_d2_the_create_service_answers_the_neutral_copy(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The create path (the unauthenticated-probe surface): a
        duplicate-UEN organisation create answers the NEUTRAL copy —
        a caller learns the UEN cannot be registered here, never
        whether it is taken."""
        with pytest.raises(drf_serializers.ValidationError) as raised:
            create_organisation(
                user=test_user,
                name="Squatter Pte Ltd",
                uen=test_organisation.uen,
            )
        message = str(raised.value)
        assert DISCLOSING not in message
        assert NEUTRAL in message
        # the duplicate protection: the org was NOT minted
        assert (
            Organisation.objects.filter(uen=test_organisation.uen).count() == 1
        ), "the taken UEN stays single (the protection is unchanged)"

    def test_d3_the_blank_uen_skip_is_unchanged(self) -> None:
        """The P206 control: a blank UEN skips the availability check
        entirely (no message, no oracle) — the standing normalisation
        doctrine, unchanged by the neutralization."""
        # no organisation exists yet with a blank-skip — the guard
        # returns quietly (a bare call: any raise fails the row)
        ensure_uen_available("")
        ensure_uen_available(None)

    def test_d4_the_guard_still_refuses_on_patch_collisions(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The PATCH-family control: the guard with ``exclude_org``
        still passes the org's OWN UEN (the self-exclusion doctrine)
        and refuses a DIFFERENT org's taken UEN with the neutral
        copy."""
        other = Organisation.objects.create(
            name="Other Org Pte Ltd", uen="T08LL0027X"
        )
        # self-exclusion: the org's own UEN is available to itself
        # (a bare call: any raise fails the row)
        ensure_uen_available(test_organisation.uen, exclude_org=test_organisation)
        # a different taken UEN refuses neutrally
        with pytest.raises(drf_serializers.ValidationError) as raised:
            ensure_uen_available(other.uen, exclude_org=test_organisation)
        assert DISCLOSING not in str(raised.value)
        assert NEUTRAL in str(raised.value)

    def test_d5_the_three_sites_carry_the_one_neutral_copy(self) -> None:
        """The file-pin row (the P236 b*f convention): all three
        sites — the serializer guard, the create service's
        IntegrityError fallback, the PATCH view's IntegrityError
        fallback — carry the ONE neutral copy; the disclosing
        raise-site literal (the ``{"uen": ...}`` field-error shape)
        is gone from the live surfaces. Era-stamped history quotes
        in comments stay allowed (the repo's own convention)."""
        # the exact pre-P237 raise-site literal (the dict field-error
        # shape — distinct from any docstring's parenthetical quote)
        disclosing_raise = '"uen": "An organisation with this UEN already exists."'
        # the neutral copy's split-resistant fragments — matched
        # against a NORMALIZED source (string-literal concatenation
        # and line-wrapping collapsed away: a contiguous match on the
        # raw source is brittle by construction)
        neutral_fragments = (
            "cannot be registered here",
            "verified entity ownership is required",
        )
        for path in _SOURCES:
            source = path.read_text(encoding="utf-8")
            assert disclosing_raise not in source, (
                f"the disclosing raise-site literal is gone from {path.name}"
            )
            normalized = " ".join(source.replace('"', " ").split())
            for fragment in neutral_fragments:
                assert fragment in normalized, (
                    f"the neutral copy rides {path.name} ({fragment!r})"
                )
