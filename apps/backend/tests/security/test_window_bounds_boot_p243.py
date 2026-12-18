"""P243 — the ADR-12 family (the lifecycle-window boot bounds): the
five 2026-12-18 external audit reports' L03 rows (``_18_1#L03``,
``_18_2#L03``, ``_18_5#L02-arm`` —
``docs/Independent_Code_Review_Audit_Report_2026-12-18_{1,2,5}.md``).

The pre-fix posture (validated at source): base.py reads both window
knobs with ``cast=int`` (a non-numeric env value already fails the
import loudly — decouple's CastError) but NOTHING enforces a
positive, upper-bounded range: ``UEN_CLAIM_WINDOW_DAYS = 99999``
silently creates a 273-year UEN squat; ``0`` or a negative value
creates instant expiry (an availability surprise) — "a configuration
typo can silently weaken the exact time limits introduced to close
governance findings."

The fix (ADR-P243 §ADR-12): the ``ledgersg.E110`` boot check —
registered at the base profile (every settings profile inherits it),
each window knob must land in ``[1, 365]`` or ``manage.py check``
fails loudly naming the setting and the accepted range.
"""

from __future__ import annotations

from typing import Any

import pytest
from django.test import override_settings

WINDOWS = ("UEN_CLAIM_WINDOW_DAYS", "FILING_BREAK_GLASS_WINDOW_DAYS")


def _window_errors() -> list[Any]:
    from config.settings.base import check_lifecycle_window_bounds

    return list(check_lifecycle_window_bounds(None))


class TestTheWindowBoundsP243:
    @pytest.mark.parametrize("setting", WINDOWS)
    def test_k1_a_bad_range_fails_the_check(self, setting: str) -> None:
        """The headline row: each out-of-range value (0, −1, 366)
        fails the boot check naming the setting. RED on the unfixed
        tree (the function does not exist)."""
        for bad in (0, -1, 366):
            with override_settings(**{setting: bad}):
                errors = _window_errors()
                assert errors, (
                    f"the bad value {bad!r} for {setting} must fail the "
                    "boot check"
                )
                assert any(setting in str(e) for e in errors), (
                    f"the error names the setting ({errors!r})"
                )
                assert all(e.id == "ledgersg.E110" for e in errors)

    @pytest.mark.parametrize("setting", WINDOWS)
    def test_k2_the_good_range_passes(self, setting: str) -> None:
        """The control: the shipped defaults (14 / 7) and the
        boundary values (1, 365) pass clean."""
        for good in (1, 14, 365):
            with override_settings(**{setting: good}):
                assert _window_errors() == []

    def test_k3_the_check_is_registered_at_boot(self) -> None:
        """The registration row: the check rides the base profile's
        import (every settings profile inherits it — a dev typo is as
        loud as a production one), the ``@checks.register`` shape."""
        from config.settings import base

        source = base.__file__ or ""
        import pathlib

        body = pathlib.Path(source).read_text(encoding="utf-8")
        assert "ledgersg.E110" in body, (
            "the check id must live in the base settings module"
        )
        assert "checks.register" in body, (
            "the check must be registered at import (the every-profile "
            "posture)"
        )
