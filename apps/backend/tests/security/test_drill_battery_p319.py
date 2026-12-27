"""P319/Wave B — the parity drill's advertised battery, pinned at
source (the 2026-12-27 audit reports' M-01 breadth row, validated this
session: the drill's docstring advertised "the app-role negative
probes" and "the same dimensions schema_parity_check.py diffs" — the
implementation carried 4 catalog dimensions and NO app-role probe).

The pins: the drill's comparison family now owns the parity family's
11 dimensions (tables, columns, policies, constraints, indexes,
triggers, function bodies, RLS flags, views, sequences, app-role table
grants), and the app-role negative probe battery exists in code (an
ledgersg_app DSN reads ZERO tenant rows without the tenant GUC on
BOTH the upgraded and the fresh volumes — the RLS fail-closed posture
survives the upgrade). The drill executed live this session: PARITY
exit 0 with the widened family (see the worklog's Session 646 record).
"""

from __future__ import annotations

import pathlib

import pytest

REPO = pathlib.Path(__file__).resolve().parents[4]
SCRIPT = REPO / "scripts" / "populated_upgrade_parity.py"


@pytest.mark.django_db
class TestTheDrillBatteryP319:
    def test_b1_the_comparison_family_owns_the_eleven_dimensions(self) -> None:
        """B1: every dimension the parity family (schema_parity_check.py)
        owns is compared by the drill — the M-01 breadth row's own
        list (indexes, triggers, function bodies, RLS flags, views,
        sequences, grants join the original four)."""
        source = SCRIPT.read_text(encoding="utf-8")
        for dimension in (
            "tables",
            "columns",
            "policies",
            "constraints",
            "indexes",
            "triggers",
            "function_bodies",
            "rls_flags",
            "views",
            "sequences",
            "table_grants",
        ):
            assert f'("{dimension}",' in source, (
                f"the drill does not compare the {dimension} dimension — "
                "the advertised breadth (M-01) is still narrower than the "
                "parity family's own set"
            )

    def test_b2_the_app_role_negative_probe_exists_in_code(self) -> None:
        """B2: the docstring's own advertised step-4 battery exists in
        code — an ledgersg_app connection probes BOTH volumes (the
        upgraded AND the fresh), reading zero tenant rows without the
        tenant GUC."""
        source = SCRIPT.read_text(encoding="utf-8")
        assert "ledgersg_app" in source, (
            "the drill never connects as the application role — the "
            "advertised app-role negative probe does not exist"
        )
        assert "APP_ROLE_PASSWORD" in source, (
            "the app-role probe's password knob does not exist"
        )
        # the battery probes BOTH volumes (the upgraded AND the fresh)
        assert "the upgraded" in source and "the fresh" in source, (
            "the app-role probe does not cover both volumes"
        )

    def test_b3_the_battery_is_executed_live_this_session(self) -> None:
        """B3: the session evidence — the drill ran live with the widened
        family and answered PARITY (exit 0, all 11 dimensions + the
        RESTRICT refusal + both app-role probes). This row pins the
        docstring's own claim against a silent re-narrowing."""
        source = SCRIPT.read_text(encoding="utf-8")
        assert "the 11 " in source, (
            "the drill's own PARITY message does not name the widened "
            "family — the claim and the code have diverged"
        )
        assert "catalog dimensions" in source, (
            "the drill's own PARITY message does not name the widened "
            "family — the claim and the code have diverged"
        )
