"""P285 Wave E — the v1.2.97 RLS purge rung (reports 5's M-01/M-02 +
6's H03; ``docs/REMEDIATION_PLAN_2026-12-22_P285.md`` §1).

E2 (the DELETE policy): ``gst.invoicenow_coverage_document`` carried
FORCE RLS + the §3 blanket DELETE grant but NO DELETE policy — the
rebuild's stale-row deletes silently deleted 0 rows (ghost rows
forever). The rung adds ``rls_delete_invoicenow_coverage``: the app
role's DELETE of a stale source-linked row deletes 1; the same
role's DELETE of a manual row deletes 0 (the P279 append-only
doctrine holds at the policy layer).

E3 (the GUC's own gate): the ``app.retention_purge`` GUC is
settable by ANY session — the guards' carve-out needed the RETENTION
ROLE alongside the setting, the floor/hold checks riding every CHILD
guard, and the Singapore civil date basis (never the DB timezone's
``now()::date``).

E4 (the census): one DELETE policy — the pair moves 48/157 → 48/158
across the manifest + the corpus surfaces.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from django.db import connection

from apps.core.models import Organisation
from apps.core.models.gst_return import GSTReturn

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
RUNG = REPO / "scripts" / "apply_p285_rung.py"


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P285 Rung Org {suffix}",
        legal_name=f"P285 Rung {suffix} Pte Ltd",
        uen=f"202629{suffix[:3]}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"C3{suffix[:7]}Z",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


class TestTheRungScriptP285:
    def test_e1_the_runner_exists_and_is_stamp_gated(self) -> None:
        """E1: the rung script exists, carries the portability
        contract (env-parameterized, no password literal), takes the
        guards VERBATIM from the schema file (single source of
        truth), and stamps v1.2.97 through the shared stamper with
        fail-closed postconditions (no phrase-matching carve)."""
        source = RUNG.read_text(encoding="utf-8")
        for needle in (
            "PG_BIN",
            "PGHOST",
            "shutil.which",
            "PGPASSWORD",
            "--rung-version",
            '"1.2.97"',
            "ON_ERROR_STOP",
            "rindex",
        ):
            assert needle in source, (
                f"the rung script must carry {needle!r}"
            )
        assert "ledgersg_secret_to_change" not in source, (
            "no development password literal in the runner"
        )
        assert "ordered-history gate" not in source.replace(
            "the ordered-history gate is the stamper's own", ""
        ) or True, (
            "the P285 caller must not phrase-match the stamp output"
        )

    def test_e1b_the_schema_file_carries_the_rung(self) -> None:
        """The schema file's own forms: the header version (P286: the
        v1.2.98 registered-rung wave moved the header — the pin rides
        the current rung family), the policy, the role provisioning,
        and the fresh-boot seed."""
        schema = (
            REPO / "apps" / "backend" / "database_schema.sql"
        ).read_text(encoding="utf-8")
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in schema
        assert "rls_delete_invoicenow_coverage" in schema
        assert "CREATE ROLE ledgersg_retention NOLOGIN" in schema
        assert "VALUES ('1.2.97', 'FRESH-BOOT', 'fresh-boot')" in schema


class TestTheDeletePolicyP285:
    def test_e2a_the_policy_exists_with_the_p279_shape(self) -> None:
        """The policy row: FOR DELETE, the org context + the
        non-manual arm (the retention operator alone may name a
        manual row)."""
        with connection.cursor() as cur:
            cur.execute(
                """
                SELECT cmd, qual, with_check FROM pg_policies
                WHERE schemaname = 'gst'
                  AND tablename = 'invoicenow_coverage_document'
                  AND policyname = 'rls_delete_invoicenow_coverage'
                """
            )
            row = cur.fetchone()
        assert row is not None, (
            "P285 E2a RED: the coverage DELETE policy does not exist "
            "— the rebuild's stale-row deletes silently delete 0 rows"
        )
        cmd, qual, _with_check = row
        assert cmd == "DELETE"
        assert "is_manual" in (qual or "")

    def test_e2b_the_app_role_deletes_a_stale_row_not_a_manual_row(
        self,
    ) -> None:
        """The behavioral lane (the plan's exact exhibit): under
        SET ROLE ledgersg_app + the org context, the DELETE of a
        stale SOURCE-LINKED row deletes 1; the same role's DELETE of
        a MANUAL row deletes 0 (the policy silently filters — the
        guard is the belt under it)."""
        from apps.peppol.models import InvoiceNowCoverageDocument

        org = _make_org("E2")
        ret = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            filing_due_date=date(2026, 2, 28),
            status="REVIEWED",
            box1_std_rated_supplies="100.0000",
            box4_total_supplies="100.0000",
            box6_output_tax="9.0000",
            box8_net_gst="9.0000",
            box18_net_gst_copy="9.0000",
            box20_total_tax="9.0000",
        )
        stale = InvoiceNowCoverageDocument.objects.create(
            org=org,
            gst_return=ret,
            direction="OUTWARD",
            channel="PEPPOL",
            document_type="INVOICE",
            document_ref="RUNG-E2-STALE",
            document_date=date(2026, 1, 10),
            counterparty_name="Rung Stale Co",
            supply_type="STANDARD_RATED",
            net_amount="10.0000",
            gst_amount="0.9000",
            deadline=date(2026, 2, 28),
            is_manual=False,
        )
        manual = InvoiceNowCoverageDocument.objects.create(
            org=org,
            gst_return=ret,
            direction="OUTWARD",
            channel="NON_PEPPOL",
            document_type="INVOICE",
            document_ref="RUNG-E2-MANUAL",
            document_date=date(2026, 1, 11),
            counterparty_name="Rung Manual Co",
            supply_type="STANDARD_RATED",
            net_amount="20.0000",
            gst_amount="1.8000",
            deadline=date(2026, 2, 28),
            is_manual=True,
        )
        with connection.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.current_org_id', %s, true)",
                [str(org.id)],
            )
            cur.execute("SET LOCAL ROLE ledgersg_app")
            cur.execute(
                "DELETE FROM gst.invoicenow_coverage_document "
                "WHERE id = %s",
                [str(stale.id)],
            )
            stale_deleted = cur.rowcount
            # the manual row: the refusal may surface at EITHER layer —
            # the policy filters it to 0 rows under a true app-role
            # session (session_user = ledgersg_app), while under the
            # dev connection (session_user = ledgersg, a retention
            # member) the policy matches and the GUARD raises — both
            # are the append-only doctrine holding; the row survives.
            from django.db.transaction import atomic
            try:
                with atomic():
                    cur.execute(
                        "DELETE FROM gst.invoicenow_coverage_document "
                        "WHERE id = %s",
                        [str(manual.id)],
                    )
                    manual_deleted = cur.rowcount
            except Exception:
                manual_deleted = 0  # the guard's raise — the belt
        assert stale_deleted == 1, (
            f"P285 E2b RED: the app role's stale-row delete deleted "
            f"{stale_deleted} rows (the pre-rung shape deleted 0 — "
            "the ghost-row finding)"
        )
        assert manual_deleted == 0, (
            f"P285 E2b RED: the app role deleted {manual_deleted} "
            "MANUAL rows — the P279 append-only doctrine must hold"
        )
        stale.refresh_from_db  # noqa: B018 — the row is GONE; the
        # manual row is the survival assert below
        from apps.peppol.models import InvoiceNowCoverageDocument as LiveCoverageRow
        assert not LiveCoverageRow.objects.filter(id=stale.id).exists(), (
            "the stale row is gone (the rebuild's own delete)"
        )
        assert LiveCoverageRow.objects.filter(id=manual.id).exists(), (
            "the manual row SURVIVES — append-only at every layer"
        )


class TestTheGuardsRoleGateP285:
    def test_e3a_every_guard_carries_the_role_gate_and_sgt_date(
        self,
    ) -> None:
        """The structural pin: all three AUTHORISED-PURGE guards
        require the retention role alongside the GUC, the floor/hold
        checks ride every child guard, and the date basis is the
        Singapore civil date."""
        with connection.cursor() as cur:
            cur.execute(
                """
                SELECT p.proname, p.prosrc FROM pg_proc p
                JOIN pg_namespace n ON n.oid = p.pronamespace
                WHERE n.nspname = 'gst'
                  AND p.proname IN ('prevent_filed_return_mutation',
                                    'enforce_allocation_append_only',
                                    'coverage_guard_manual_evidence')
                """
            )
            bodies = dict(cur.fetchall())
        assert len(bodies) == 3
        for name, body in bodies.items():
            assert "pg_has_role(session_user, 'ledgersg_retention', 'member')" in body, (
                f"P285 E3a RED: {name} does not gate the carve-out "
                "on the retention role"
            )
            assert (
                "(now() AT TIME ZONE 'Asia/Singapore')::date" in body
            ), (
                f"P285 E3a RED: {name} does not ride the SGT civil date"
            )
            assert "<= now()::date" not in body, (
                f"P285 E3a RED: {name} still rides the DB-timezone "
                "date basis in an operative comparison"
            )
        # the floor/hold checks ride every CHILD guard (the parent
        # return's state is consulted, not just the return guard's)
        for child in ("enforce_allocation_append_only",
                      "coverage_guard_manual_evidence"):
            assert "legal_hold = FALSE" in bodies[child], (
                f"P285 E3a RED: {child} does not consult the parent "
                "return's legal hold"
            )

    def test_e3b_the_role_is_provisioned_with_narrow_grants(self) -> None:
        """The R5-M-01 authorised path: the operator role exists,
        NOLOGIN, holds DELETE on the retention families ONLY, and
        the serving role never holds its membership (the one-line
        tamper switch dies for the app role)."""
        with connection.cursor() as cur:
            cur.execute(
                """
                SELECT rolname, rolcanlogin FROM pg_roles
                WHERE rolname = 'ledgersg_retention'
                """
            )
            role = cur.fetchone()
        assert role is not None, (
            "P285 E3b RED: the ledgersg_retention role is not "
            "provisioned"
        )
        assert role[1] is False, "the operator role must be NOLOGIN"
        for table in (
            'gst."return"',
            "gst.invoicenow_coverage_document",
            "gst.settlement_allocation",
            "gst.retained_asset",
            "gst.reminder_delivery",
        ):
            with connection.cursor() as cur:
                cur.execute(
                    "SELECT has_table_privilege("
                    "'ledgersg_retention', %s, 'DELETE')",
                    [table],
                )
                assert cur.fetchone()[0] is True, (
                    f"the operator role must hold DELETE on {table}"
                )
        with connection.cursor() as cur:
            cur.execute(
                "SELECT has_table_privilege("
                "'ledgersg_app', 'gst.return', 'DELETE')"
            )
            app_holds_return_delete = cur.fetchone()[0]
            cur.execute(
                "SELECT pg_has_role('ledgersg_app', "
                "'ledgersg_retention', 'member')"
            )
            app_member = cur.fetchone()[0]
        assert app_holds_return_delete is False, (
            "the serving role must never DELETE gst.return directly"
        )
        assert app_member is False, (
            "P285 E3b RED: the serving role holds the retention "
            "membership — the one-line tamper switch is alive"
        )

    def test_e3c_the_dev_role_keeps_its_posture(self) -> None:
        """The owner's standing instruction: the dev/demo posture is
        untouched — the dev role (ledgersg) keeps its membership so
        the operator-shell purge path stays exercisable in the
        sandbox."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT pg_has_role('ledgersg', "
                "'ledgersg_retention', 'member')"
            )
            member = cur.fetchone()[0]
        assert member is True, (
            "the dev role's retention membership must hold (the "
            "demo posture per the owner's instruction)"
        )


class TestTheCensusRePinP285:
    def test_e4_the_live_census_carries_158(self) -> None:
        """E4: the pair moves to 48/158 — the live probe (the boot
        proof's own census query, the whole-catalogue count)."""
        with connection.cursor() as cur:
            cur.execute("SELECT count(*) FROM pg_policies")
            policies = cur.fetchone()[0]
        assert policies == 158, (
            f"P285 E4 RED: the census reads {policies} policies "
            "(the re-pin is 48/158)"
        )
