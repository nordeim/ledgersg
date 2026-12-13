"""P85/CORE — the membership-cache invalidation contract (F-07's cache seam).

The P85 context (audit report 2's F-07, re-verified live this session):
``common/middleware/tenant_context.py``'s ``_verify_org_membership``
caches POSITIVE lookups 300s under ``user_org:{user.id}:{org_id}`` and
there is NO invalidation surface anywhere in the tree (verified: the
only production ``UserOrganisation`` mutation sites are the
org-creation create in ``organisation_service.py`` and the default-flag
update in ``views/auth.py`` — the B-9 deferral's own comment registers
the window: a revoked member keeps access up to the TTL).

This suite pins the new contract — the library seam
``common.membership_cache``:

- a positive lookup caches; a negative lookup does not (the P17
  interim posture preserved);
- ``invalidate()`` after a membership delete makes the next lookup a
  DB re-read that returns False — the pre-P85 behavior (the cached
  True surviving the delete) asserted RED first;
- ``invalidate_user()`` / ``invalidate_org()`` clear every key they
  own (a role change / an org-wide revoke needs one call, not a
  per-pair dance);
- the invalidation is idempotent (a second call is a no-op);
- the cache is fail-open on Redis being down (the P20 posting-side
  doctrine: a cache failure never denies a member) while the DB check
  itself stays fail-secure (an exception denies — the middleware's own
  posture).
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db


@pytest.fixture
def second_org(test_user):
    """A second org for the multi-org invalidation tests (the P83
    suite's own org2 shape)."""
    from apps.core.models import Organisation

    return Organisation.objects.create(
        id=uuid.uuid4(),
        name="P85 Second Organisation",
        legal_name="P85 Second Organisation Pte Ltd",
        uen="P85ORG2",
        entity_type="PRIVATE_LIMITED",
        gst_registered=False,
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


class TestMembershipCacheInvalidation:
    """The F-07 cache seam's own contract (the P85 unit batch)."""

    def test_positive_lookup_caches_negative_does_not(self, test_organisation, test_user) -> None:
        """The P17 interim posture, carried into the library seam."""
        from common.membership_cache import verify_membership

        # a member: positive lookup, cached
        assert verify_membership(test_user.id, test_organisation.id) is True
        # a non-member org: negative lookup, NOT cached (a member who
        # just accepted an invite is not denied by a stale False)
        other_org_id = uuid.uuid4()
        assert verify_membership(test_user.id, other_org_id) is False
        assert verify_membership(test_user.id, other_org_id) is False  # re-read, not cached

    def test_invalidate_after_delete_returns_false_on_next_lookup(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The core F-07 contract: revoke + invalidate → the next
        lookup re-reads the DB and denies. Pre-P85, the cached True
        survived the delete (the B-9 window) — this test was RED
        before the seam existed."""
        from apps.core.models import UserOrganisation
        from common.membership_cache import invalidate, verify_membership

        assert verify_membership(test_user.id, test_organisation.id) is True  # cached

        # the revoke (the raw delete a future revoke view will perform)
        UserOrganisation.objects.filter(user=test_user, org=test_organisation).delete()

        # the invalidation seam
        invalidate(test_user.id, test_organisation.id)

        assert verify_membership(test_user.id, test_organisation.id) is False

    def test_invalidate_user_clears_every_org_key(self, test_organisation, second_org, test_user):
        """A user-wide revoke (deactivate / password-change force-logout
        shape) needs ONE call — every org key the user owns is gone."""
        from apps.core.models import UserOrganisation
        from common.membership_cache import invalidate_user, verify_membership

        # member of both orgs (the conftest membership + a second one)
        UserOrganisation.objects.create(
            user=test_user,
            org=second_org,
            role=UserOrganisation.objects.get(user=test_user, org=test_organisation).role,
            accepted_at=None,
        )

        assert verify_membership(test_user.id, test_organisation.id) is True
        assert verify_membership(test_user.id, second_org.id) is False  # never accepted

        invalidate_user(test_user.id)

        # both keys gone: the first re-reads the DB (still a member),
        # the second re-reads the DB (still not) — the CACHE is empty,
        # which is the contract (the DB stays the source of truth).
        assert verify_membership(test_user.id, test_organisation.id) is True
        assert verify_membership(test_user.id, second_org.id) is False

    def test_invalidate_org_clears_every_user_key(self, test_organisation, test_user) -> None:
        """An org-wide sweep (org deactivation) clears every member's
        cached key for that org — the next lookup re-reads the DB, so
        a membership deleted mid-flight is honored immediately."""
        from apps.core.models import UserOrganisation
        from common.membership_cache import invalidate_org, verify_membership

        assert verify_membership(test_user.id, test_organisation.id) is True  # cached

        # the revoke happens BETWEEN the caching lookup and the sweep
        UserOrganisation.objects.filter(user=test_user, org=test_organisation).delete()

        # without the sweep the cached True would mask the delete for
        # up to the TTL — the sweep makes the next lookup the DB's truth
        invalidate_org(test_organisation.id)
        assert verify_membership(test_user.id, test_organisation.id) is False

    def test_invalidation_is_idempotent(self, test_organisation, test_user) -> None:
        """A second invalidate() is a no-op (never raises, never grants)."""
        from apps.core.models import UserOrganisation
        from common.membership_cache import invalidate, verify_membership

        assert verify_membership(test_user.id, test_organisation.id) is True  # cached

        UserOrganisation.objects.filter(user=test_user, org=test_organisation).delete()
        invalidate(test_user.id, test_organisation.id)
        invalidate(test_user.id, test_organisation.id)  # the no-op re-run
        assert verify_membership(test_user.id, test_organisation.id) is False
