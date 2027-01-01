"""
P342 — the demo-org resolution must never land on a soft-deleted org.

Found live while re-validating the full reset: the compactor (and the
reset's own VERIFY block) resolve "the demo org" with
``order_by("-is_default", "org__name")`` and NO ``is_active`` filter —
a convention pin that predates P263, when the member list learned to
keep deactivated orgs OFF the list by default. A harness run whose
cleanup failed (the pre-P341 ``set-default-org`` restore) leaves the
demo user's DEFAULT membership pointing at a soft-deleted probe org,
and the whole reset then compacts and verifies a DEAD book:

    [compactor] canonical state: 0 documents … 0 bank account(s)
    [reset] VERIFY FAIL — documents [] != the canonical [INV-00001 …]

while the bootstrap (through the API list, which filters ``is_active``)
sees the healthy live book. The convention's own comment — "matching
the API's my_organisations ordering" — is restored by the filter.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone

from apps.core.models import AppUser, Organisation, UserOrganisation
from apps.core.services import organisation_service

if TYPE_CHECKING:
    from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[4]
COMPACTOR = REPO_ROOT / "scripts" / "compact_demo_substrate.py"
RESET = REPO_ROOT / "scripts" / "reset_substrate.py"

pytestmark = pytest.mark.django_db


def _load() -> ModuleType:
    # the compactor module DISABLES logging at import (its own quiet-run
    # posture) — a module-level ``logging.disable(CRITICAL)`` that would
    # poison every later log-capture test in the process. Save and
    # restore the global state around the exec.
    import logging

    saved_disable = logging.root.manager.disable
    try:
        spec = importlib.util.spec_from_file_location("z_compactor_p342", COMPACTOR)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        logging.disable(saved_disable)
    return module


def _user_with_orgs(email: str) -> tuple[Organisation, Organisation]:
    """A demo user whose DEFAULT membership points at a soft-deleted
    probe org (the pre-P341 harness-cleanup damage) next to a healthy
    live book — the exact live state the reset failed on."""
    suffix = AppUser.objects.count()
    user = AppUser.objects.create_user(
        email=email,
        password="testpassword123",
        full_name="P342 Resolution",
        email_verified_at=timezone.now(),
    )
    live = organisation_service.create_organisation(
        user=user,
        name=f"P342 Live Book {suffix}",
        uen=f"2026{70000 + suffix}D",
        entity_type="PRIVATE_LIMITED",
        fy_start_month=1,
    )
    dead = organisation_service.create_organisation(
        user=user,
        name=f"ZZ-AUDIT-PROBE-{suffix}-NOT-IRAS",
        uen=f"2026{80000 + suffix}D",
        entity_type="PRIVATE_LIMITED",
        fy_start_month=1,
    )
    # the damage: the probe org holds the DEFAULT membership and is soft-deleted
    UserOrganisation.objects.filter(user=user, org=live).update(is_default=False)
    UserOrganisation.objects.filter(user=user, org=dead).update(is_default=True)
    dead.is_active = False
    dead.save(update_fields=["is_active", "updated_at"])
    return live, dead


def test_resolve_org_skips_a_soft_deleted_default_and_lands_on_the_live_book() -> None:
    mod = _load()
    live, dead = _user_with_orgs("p342-resolve-default-dead@example.sg")
    resolved = mod.resolve_org("p342-resolve-default-dead@example.sg")
    assert resolved.id == live.id, (
        f"the default membership points at the soft-deleted {dead.name!r} — "
        "the resolution must skip dead orgs (the API member list has since "
        "P263) and land on the live book"
    )


def test_resolve_org_still_prefers_the_default_when_it_is_alive() -> None:
    """The control: the default-first convention itself is unchanged —
    a LIVE default still wins over the alphabetical tiebreak."""
    mod = _load()
    live, _dead = _user_with_orgs("p342-resolve-default-live@example.sg")
    # flip the damage: the live book is the default again (clear the dead
    # default FIRST — uq_user_organisation_one_default allows exactly one)
    UserOrganisation.objects.filter(
        org__is_active=False, user__email="p342-resolve-default-live@example.sg"
    ).update(is_default=False)
    UserOrganisation.objects.filter(org=live).update(is_default=True)
    resolved = mod.resolve_org("p342-resolve-default-live@example.sg")
    assert resolved.id == live.id


def test_resolve_org_with_only_dead_orgs_fails_loudly() -> None:
    """All memberships dead → the loud SystemExit, never a dead book."""
    mod = _load()
    _live, dead = _user_with_orgs("p342-resolve-all-dead@example.sg")
    Organisation.objects.filter(id=_live.id).update(is_active=False)
    with pytest.raises(SystemExit, match="no organisation"):
        mod.resolve_org("p342-resolve-all-dead@example.sg")


def test_the_resets_verify_block_carries_the_same_active_filter() -> None:
    """The reset's own VERIFY block re-implements the ordering inline
    (it cannot import the compactor's resolver — the compactor runs as
    a subprocess); this structural pin keeps the two copies aligned."""
    text = RESET.read_text(encoding="utf-8")
    # the VERIFY block's own inline comment — not the docstring's
    # mention of "the demo book" far above it
    span_start = text.index("# the demo book")
    membership_at = text.index("membership = (", span_start)
    span_end = text.index("problems.append", membership_at)
    span = text[span_start:span_end]
    assert 'org__is_active=True' in span, (
        "the reset's VERIFY org resolution must filter soft-deleted orgs "
        "exactly like the compactor's resolve_org (P263's member-list "
        "convention)"
    )
