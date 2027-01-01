"""
P343 — the compactor's stray-return deletion must clear EVERY PROTECT
dependent.

The P342 census found two PROTECT FKs into ``core.GSTReturn``
(``peppol.InvoiceNowCoverageDocument`` and
``core.GSTSettlementAllocation``) and the deletion phase clears them
before the returns. The P343 re-audit of that code found the THIRD:
``core.RetainedAsset.return_obj`` — one retained business asset on an
F8 final return — is also ``on_delete=PROTECT`` and was missed. A demo
book that ever carries an F8 with retained assets would raise
``ProtectedError`` inside the compactor's transaction and the whole
reset would fail (exactly the GC's own P342 lesson, one net over).

The full census (P343, verified at source):

- ``peppol.InvoiceNowCoverageDocument.gst_return`` — PROTECT (cleared)
- ``core.GSTSettlementAllocation.gst_return``       — PROTECT (cleared)
- ``core.RetainedAsset.return_obj``                 — PROTECT (was MISSED)
- ``core.ReminderDelivery.return_obj``              — CASCADE (auto)
- ``core.GSTReturn.source_return`` (self, the F7
  supersession link)                                 — SET_NULL (auto)

This row drives the REAL ``compact()`` deletion phase — the P342 rows
pinned ``collect_fodder`` only — against a book whose stray returns
carry all three PROTECT dependents.
"""

from __future__ import annotations

import importlib.util
import logging
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone

from apps.core.models import AppUser, GSTReturn, Organisation
from apps.core.services import organisation_service

if TYPE_CHECKING:
    from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[4]
COMPACTOR = REPO_ROOT / "scripts" / "compact_demo_substrate.py"

pytestmark = pytest.mark.django_db


def _load() -> ModuleType:
    # the compactor disables logging at import — save/restore (P342's
    # leak-guard contract)
    saved_disable = logging.root.manager.disable
    try:
        spec = importlib.util.spec_from_file_location("z_compactor_p343", COMPACTOR)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        logging.disable(saved_disable)
    return module


def _book(email: str) -> tuple[Organisation, GSTReturn, GSTReturn, GSTReturn]:
    suffix = AppUser.objects.count()
    user = AppUser.objects.create_user(
        email=email,
        password="testpassword123",
        full_name="P343 Dependents",
        email_verified_at=timezone.now(),
    )
    org = organisation_service.create_organisation(
        user=user,
        name=f"P343 Dependents Book {suffix}",
        uen=f"2026{50000 + suffix}D",
        entity_type="PRIVATE_LIMITED",
        fy_start_month=1,
    )
    canonical = GSTReturn.objects.create(
        org=org,
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="COMPUTED",
    )
    stray_f8 = GSTReturn.objects.create(
        org=org,
        return_type="F8",
        period_start=date(2027, 3, 1),
        period_end=date(2027, 3, 31),
        filing_due_date=date(2027, 4, 30),
        status="FILED",
    )
    stray_f5 = GSTReturn.objects.create(
        org=org,
        period_start=date(2027, 4, 1),
        period_end=date(2027, 4, 30),
        filing_due_date=date(2027, 5, 31),
        status="FILED",
    )
    return org, canonical, stray_f8, stray_f5


def test_the_stray_return_deletion_clears_every_protect_dependent() -> None:
    mod = _load()
    from apps.core.models import GSTSettlementAllocation, RetainedAsset
    from apps.peppol.models import InvoiceNowCoverageDocument

    org, canonical, stray_f8, stray_f5 = _book("p343-dependents@example.sg")

    # the F8's retained asset — the MISSED PROTECT dependent
    RetainedAsset.objects.create(
        org=org,
        return_obj=stray_f8,
        description="A company car (the F8 retained-asset row)",
        open_market_value=Decimal("20000.00"),
        input_tax_claimed=True,
    )
    # the F5's own PROTECT dependents (the P342-handled pair)
    InvoiceNowCoverageDocument.objects.create(
        org=org,
        gst_return=stray_f5,
        direction="OUTWARD",
        channel="PEPPOL",
        document_type="INVOICE",
        document_ref="INV-P343",
        document_date=date(2027, 4, 15),
        counterparty_name="P343 Counterparty Pte Ltd",
        deadline=date(2027, 5, 31),
        supply_type="STANDARD_RATED",
    )
    GSTSettlementAllocation.objects.create(
        org=org,
        gst_return=stray_f5,
        idempotency_key="p343-alloc-1",
        allocation_type="PAYMENT",
        amount=Decimal("100.00"),
        payment_date=date(2027, 5, 2),
        payment_reference="P343-REF",
    )
    assert RetainedAsset.objects.filter(org=org).count() == 1
    assert InvoiceNowCoverageDocument.objects.filter(org=org).count() == 1
    assert GSTSettlementAllocation.objects.filter(org=org).count() == 1

    # the REAL deletion phase (not a dry run)
    mod.compact(org, dry_run=False)

    assert not RetainedAsset.objects.filter(org=org).exists(), (
        "the F8's retained-asset rows must go with their stray return"
    )
    assert not InvoiceNowCoverageDocument.objects.filter(org=org).exists()
    assert not GSTSettlementAllocation.objects.filter(org=org).exists()
    surviving = list(GSTReturn.objects.filter(org=org).values_list("id", flat=True))
    assert surviving == [canonical.id], (
        f"exactly the canonical bootstrap F5 survives, got {surviving}"
    )


def test_the_census_constant_names_every_protect_dependent() -> None:
    """The structural census pin: the three PROTECT FKs into GSTReturn
    are exactly the three the deletion phase clears (a fourth PROTECT
    FK added without a clearing line fails this row)."""
    from django.apps import apps

    protect_fk_models = []
    for model in apps.get_models():
        for field in model._meta.fields:
            remote = getattr(field, "remote_field", None)
            if (
                remote is not None
                and remote.model is GSTReturn
                and getattr(getattr(remote, "on_delete", None), "__name__", "") == "PROTECT"
            ):
                protect_fk_models.append(f"{model._meta.app_label}.{model.__name__}")
    assert sorted(protect_fk_models) == [
        "core.GSTSettlementAllocation",
        "core.RetainedAsset",
        "peppol.InvoiceNowCoverageDocument",
    ], protect_fk_models

    text = COMPACTOR.read_text(encoding="utf-8")
    for name in ["GSTSettlementAllocation", "RetainedAsset", "InvoiceNowCoverageDocument"]:
        assert name in text, (
            f"the compactor's deletion phase must clear {name} (a PROTECT "
            "dependent of GSTReturn)"
        )
