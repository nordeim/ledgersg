"""
P342 — the compactor's net must collect GST-return residue.

Found live on the canonical book: every e2e run mints GST returns (the
P108/P109 quiet months, the P150 throwaway, the harness legs) and the
compactor's signature net never collected them — documents, payments,
bank transactions, stray accounts, contacts, journal entries, but no
returns. The residue accumulates as COMPUTED rows, and the NEXT run's
``POST /gst/returns/`` for the same quiet month answers the calm
no-op::

    {"message": "Created 0 return periods", "count": 0, "results": []}

so the spec's period lookup fails on the second and every later run
against the same book (observed: ``f5-apportionment.spec.ts`` row 219
against a book whose 2027-09/10/11 rows survived a RESET OK — the
reset's own VERIFY never checked returns either).

The canonical return set is exactly the bootstrap's step-5 F5 — the
fixed ``2026-01-01`` MONTHLY row
(``scripts/bootstrap_demo_substrate_session40.sh``). Everything else
in the demo book is per-run residue.
"""

from __future__ import annotations

import importlib.util
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone

from apps.core.models import AppUser, GSTReturn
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
        spec = importlib.util.spec_from_file_location("z_compactor_returns_p342", COMPACTOR)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        logging.disable(saved_disable)
    return module


def _book_with_returns(email: str) -> tuple[GSTReturn, GSTReturn]:
    """A demo book carrying the canonical bootstrap F5 (the fixed
    2026-01 MONTHLY row) plus one run's quiet-month residue."""
    suffix = AppUser.objects.count()
    user = AppUser.objects.create_user(
        email=email,
        password="testpassword123",
        full_name="P342 Returns",
        email_verified_at=timezone.now(),
    )
    org = organisation_service.create_organisation(
        user=user,
        name=f"P342 Returns Book {suffix}",
        uen=f"2026{90000 + suffix}D",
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
    residue = GSTReturn.objects.create(
        org=org,
        period_start=date(2027, 9, 1),
        period_end=date(2027, 9, 30),
        filing_due_date=date(2027, 10, 31),
        status="COMPUTED",
    )
    return canonical, residue


def test_collect_fodder_collects_return_residue_and_keeps_the_canonical_f5() -> None:
    mod = _load()
    canonical, residue = _book_with_returns("p342-returns-collect@example.sg")
    fodder = mod.collect_fodder(residue.org)
    stray_returns = fodder[-1]
    ids = set(stray_returns.values_list("id", flat=True))
    assert residue.id in ids, "the quiet-month residue must join the collection"
    assert canonical.id not in ids, (
        "the bootstrap's canonical 2026-01 F5 must survive (the fixed "
        "step-5 literal is the demo book's own return)"
    )


def test_the_resets_verify_block_pins_the_canonical_return_set() -> None:
    """The structural pin: the reset's VERIFY must check the return
    residue too (it never did — a book whose 2027-09/10/11 rows
    survived answered RESET OK)."""
    text = RESET.read_text(encoding="utf-8")
    assert "gst returns" in text.lower() or "GSTReturn" in text, (
        "the reset's VERIFY must include the demo book's GST-return set"
    )
    span_start = text.index("# the demo book")
    span_end = text.index('f"RESET OK — canonical', span_start)
    span = text[span_start:span_end]
    assert "CANONICAL_F5_START" in span, (
        "the canonical return check must compare against the canonical "
        "F5 constant"
    )
    assert "CANONICAL_F5_START = date(2026, 1, 1)" in text, (
        "the canonical F5 constant is the bootstrap's fixed step-5 "
        "period (2026-01-01)"
    )

def test_the_loader_does_not_leak_the_compactors_logging_disable() -> None:
    """The pollution row (found live: 12 log-assertion tests failed
    after this file joined the suite): the compactor module disables
    logging at import — without the save/restore the whole process
    stays silenced and every later caplog row fails."""
    import logging

    before = logging.root.manager.disable
    _load()
    assert logging.root.manager.disable == before
