"""P294/Wave D — the schema rung v1.2.100 (the registered rung family;
``docs/REMEDIATION_PLAN_2026-12-23_P294.md`` §1 Wave D).

D1 (report 5's L-01 open half, re-validated at HEAD 4da9efce):
``banking.payment``'s org FK still reads ON DELETE CASCADE — the
journal.entry twin went RESTRICT at v1.2.98/P286-D3, the banking half
stayed. The statutory payment record (IRAS: payment records kept at
least 5 years) can never read as org-delete-cascadable; NO code path
deletes organisations (verified: zero Organisation...delete() sites —
the lifecycle is soft-deactivate), so the rung closes the dormant
risk exactly the way v1.2.98 closed the GL's.

D3 (the P293 register's Info-5 family note, promoted this wave): the
older apply trio (p244/p249/p251) adopts the settled rc==3
already-ahead warning (the p278+ convention) — the family's last
three rc-blind holdouts.

The census HOLDS 48 objects / 158 policies (an FK action move adds
no pg_policies rows).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from django.db import IntegrityError, connection

import tests._pg_seams as _pg_seams  # P309/Wave A: the psql resolution

# rides the seam (rule 5 — the bin FILE form outside a default
# position was the gate's own registered blind spot; the or-arm's
# literal is now the sanctioned seam-call fallback)

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
RUNG_SCRIPT = REPO / "scripts" / "apply_p294_rung.py"
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"
THE_TRIO = (
    REPO / "scripts" / "apply_p244_rung.py",
    REPO / "scripts" / "apply_p249_rung.py",
    REPO / "scripts" / "apply_p251_rung.py",
)


def _q(sql: str, params: list[str] | None = None) -> list[tuple[Any]]:
    with connection.cursor() as cur:
        cur.execute(sql, params or [])
        return list(cur.fetchall())


def _org_fk_actions(table: str) -> list[str]:
    rows = _q(
        "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
        "WHERE conrelid = %s::regclass "
        "AND contype = 'f' AND conkey = ARRAY["
        "  (SELECT attnum FROM pg_attribute "
        "   WHERE attrelid = %s::regclass "
        "   AND attname = 'org_id')]::smallint[]",
        [table, table],
    )
    return [r[0] for r in rows]


class TestThePaymentRestrictP294:
    def test_d1_the_org_fk_action_is_restrict(self) -> None:
        """The validated arm (report 5's L-01 open half): the payment
        org FK reads ON DELETE RESTRICT — never CASCADE (a statutory
        payment record is not org-delete-cascadable)."""
        actions = _org_fk_actions("banking.payment")
        assert actions, "banking.payment must carry the org_id FK"
        assert any("RESTRICT" in a for a in actions), (
            f"the org FK must be ON DELETE RESTRICT (got {actions})"
        )
        assert not any("CASCADE" in a for a in actions), (
            f"no CASCADE may remain on the payment org FK (got {actions})"
        )

    def test_d1b_the_inline_definition_is_restrict_for_fresh_loads(
        self,
    ) -> None:
        """The fresh-load shape: the §3 CREATE TABLE line itself reads
        RESTRICT (the v1.2.98 journal.entry precedent — the rung alone
        would leave fresh loads cascading)."""
        src = SCHEMA_FILE.read_text(encoding="utf-8")
        # the banking.payment table block: the org_id line between the
        # CREATE TABLE banking.payment and the next CREATE TABLE
        start = src.index("CREATE TABLE banking.payment (")
        end = src.index("CREATE TABLE", start + 10)
        block = src[start:end]
        org_lines = [
            ln.strip()
            for ln in block.splitlines()
            if "REFERENCES core.organisation(id)" in ln
        ]
        assert org_lines, "the payment org FK must be inline-defined"
        assert all("ON DELETE RESTRICT" in ln for ln in org_lines), (
            f"the inline org FK must read RESTRICT (got {org_lines})"
        )

    def test_d1c_an_org_with_payments_refuses_the_delete(self) -> None:
        """The behavioral probe: a live org delete against a payment
        row answers IntegrityError (RESTRICT) — never a silent cascade
        that destroys a statutory record."""
        from datetime import date

        from apps.core.models import (
            Account,
            BankAccount,
            Contact,
            Organisation,
            Payment,
        )

        org = Organisation.objects.create(
            name="P294 Rung Org",
            legal_name="P294 Rung Pte Ltd",
            uen=f"{_q('SELECT 930000000 + (random()*10000)::int')[0][0]:09d}K",
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M12345678K",
            gst_reg_date=date(2024, 1, 1),
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        contact = Contact.objects.create(
            org=org,
            contact_type="CUSTOMER",
            name="P294 Payee",
            email="payee@example.com",
        )
        bank = BankAccount.objects.create(
            org=org,
            account_name="P294 Current",
            bank_name="Test Bank",
            account_number="000-000-0",
            currency="SGD",
            gl_account=Account.objects.create(
                org=org,
                code=f"{int(__import__('uuid').uuid4().hex[:7], 16):08d}",
                name=f"P294 Bank GL {__import__('uuid').uuid4().hex[:6]}",
                account_type="ASSET",
            ),
        )
        Payment.objects.create(
            org=org,
            contact=contact,
            bank_account=bank,
            payment_type="RECEIVED",
            payment_number="PAY-P294-001",
            payment_date=date(2026, 1, 5),
            currency="SGD",
            amount=1,
            base_amount=1,
            payment_method="BANK_TRANSFER",
        )
        with (
            pytest.raises(IntegrityError),
            connection.cursor() as cur,
        ):
            # the org delete a superuser typo could issue — RESTRICT
            # answers loudly, never a cascade
            cur.execute(
                "DELETE FROM core.organisation WHERE id = %s",
                [str(org.id)],
            )


class TestTheRungScriptP294:
    def test_d2_the_rung_script_contract(self) -> None:
        """The source pin: the rung names v1.2.100, stamps through the
        shared stamper, honors the already-ahead exit 3, and carries
        the orphan NOT-VALID fallback (a dirty volume never deletes a
        statutory row to land the constraint — the v1.2.98 (c) arm's
        own doctrine)."""
        src = RUNG_SCRIPT.read_text(encoding="utf-8")
        assert "1.2.100" in src, "the rung must name its version"
        assert "_stamp_schema_rung" in src, (
            "the stamp rides the shared stamper"
        )
        assert "returncode == 3" in src, (
            "the already-ahead no-op is honored, never fatal"
        )
        assert "ON DELETE RESTRICT" in src, (
            "the payment RESTRICT rides the rung"
        )
        assert "NOT VALID" in src, (
            "the orphan fallback lands the constraint NOT VALID — "
            "never deletes a statutory row to land it"
        )

    def test_d2b_the_schema_ladder_carries_the_rung(self) -> None:
        """The §13 ladder + the §14 changelog entry (NEWEST-FIRST) +
        the fresh-boot seed family — the fresh load and the held
        volume converge on the same posture."""
        src = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "RUNG v1.2.100" in src, "the §13 ladder carries the rung"
        assert "VALUES ('1.2.100', 'FRESH-BOOT', 'fresh-boot')" in src, (
            "the fresh-boot seed family carries the row"
        )
        # NEWEST-FIRST: the v1.2.100 changelog entry precedes v1.2.99's
        assert src.index("-- v1.2.100") < src.index("-- v1.2.99"), (
            "the changelog ladder is NEWEST-FIRST"
        )
        # the ladder-order doctrine (P227): no OLDER rung may define
        # an object a NEWER rung rewrites — the payment FK constraint
        # name appears in exactly ONE rung block (v1.2.100's; the two
        # ADD arms inside that one block are the idempotent rung's
        # own normal + NOT VALID fallback pair, the v1.2.98 shape)
        v1100_pos = src.index("RUNG v1.2.100")
        older_ladder = src[:v1100_pos]
        assert "banking_payment_org_id_fkey" not in older_ladder, (
            "no older rung may define the payment FK (the P227 "
            "ladder-order doctrine)"
        )
        assert src.count("RUNG v1.2.100") == 1, (
            "one canonical rung block in the ladder"
        )

    def test_d2c_the_missing_psql_answers_the_typed_refusal(self, tmp_path: Path) -> None:
        """P295/L-1 — the applier's own portability contract: a missing
        psql (PG_BIN pointing nowhere, nothing on PATH) answers the
        TYPED exit-2 refusal, never an untyped FileNotFoundError
        traceback on a statutory script. The pre-P295 shape treated
        PG_BIN as a DIRECTORY (the pre-p278 convention) while the
        docstring advertised the p286/p288 BINARY-path convention —
        an operator following the family runbook crashed raw."""
        import os
        import subprocess
        import sys

        env = {
            k: v
            for k, v in os.environ.items()
            if k.upper() not in ("PG_BIN", "PATH")
        }
        env["PGPASSWORD"] = "x"  # past the first gate; _psql() is next
        env["PG_BIN"] = "/nonexistent/psql-binary"
        # P318/F(ii): a guaranteed-empty temp dir, never /usr/bin:/bin
        # (a host with the client installed there answered the
        # credentials refusal, not the typed exit 2 — r1's M-03)
        # P334/F6: pytest's managed tmp_path replaces the mkdtemp that
        # was left under /tmp on every run
        empty_bin = tmp_path / "empty-bin"
        empty_bin.mkdir()
        env["PATH"] = str(empty_bin)
        proc = subprocess.run(
            [sys.executable, str(RUNG_SCRIPT)],
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc.returncode == 2, (
            f"the missing-psql shape must answer the typed exit 2 "
            f"(got rc={proc.returncode}; "
            f"stdout={proc.stdout[-400:]!r}; "
            f"stderr={proc.stderr[-400:]!r})"
        )
        assert "psql not found" in proc.stdout, (
            "the typed refusal names the missing tool"
        )

    def test_d2d_the_stamper_accepts_the_binary_path_convention(self) -> None:
        """P295/L-1b — the family's PG_BIN convention split, closed at
        the seam every applier rides: the shared stamper treated PG_BIN
        as a DIRECTORY (``Path(PG_BIN)/psql``) while the p286/p288
        appliers (and apply_p294 since d2c) treat it as the BINARY
        path — one invocation chain, two conventions: an operator
        following the family runbook (PG_BIN=<the psql binary>) got
        the applier working and the STAMP step crashing with an
        untyped FileNotFoundError. The stamper's resolution becomes
        dual-tolerant (a file → use it; a directory → PG_BIN/psql;
        neither → which psql). The safe probe: a refused-earlier
        stamp (an OLD version against the live ledger) exercises the
        gate's psql read with NO write, answering the typed exit 3."""
        import os
        import subprocess
        import sys

        # P309/Wave A: the or-arm rides the seam (the fallback is the
        # sanctioned seam-call default — args[0]; unset knobs → the
        # same sandbox psql FILE byte-identical, no psql on this
        # PATH; the knob precedence widens to the family's own:
        # PGBIN_PSQL → PG_BIN (dual-tolerant) → PATH → fallback)
        psql_bin = _pg_seams.psql_binary(
            "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"
        )
        assert psql_bin is not None  # the fallback above never yields None
        if not Path(psql_bin).exists():
            pytest.skip(f"the sandbox rootless psql is absent ({psql_bin})")
        env = dict(os.environ)
        # P339/A1: the owner credential is the SUITE's (the seam), never the
        # shell's exported PGPASSWORD.
        env["PGPASSWORD"] = _pg_seams.owner_password()
        # the BINARY-path convention (the p286/p288 runbook shape)
        env["PG_BIN"] = psql_bin
        proc = subprocess.run(
            [
                sys.executable,
                str(REPO / "scripts" / "_stamp_schema_rung.py"),
                "--applied-by", "p295_d2d_probe",
                "--rung-version", "1.2.1",  # older than every live head:
                # the ordered-history gate answers refused-earlier —
                # the typed no-write outcome (exit 3)
            ],
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc.returncode == 3, (
            f"the binary-path PG_BIN must reach the typed "
            f"refused-earlier outcome (got rc={proc.returncode}; "
            f"stdout={proc.stdout[-400:]!r}; "
            f"stderr={proc.stderr[-400:]!r})"
        )
        assert "EARLIER than the ledger" in proc.stdout, (
            "the typed outcome names the ordered-history refusal "
            f"(got: {proc.stdout[-400:]!r})"
        )


class TestTheApplyTrioRc3P294:
    def test_d3_the_trio_adopts_the_settled_rc3_warning(self) -> None:
        """The P293 register's Info-5 family note, promoted: the older
        apply trio (p244/p249/p251) treats the stamper's rc==3
        (already-ahead) as a FATAL 'STAMP FAILED' — the p278+ settled
        convention answers the typed already-ahead warning. The trio
        adopts the settled shape."""
        for script in THE_TRIO:
            src = script.read_text(encoding="utf-8")
            assert "returncode == 3" in src, (
                f"{script.name} must honor the already-ahead exit 3 "
                "(the settled convention — never fatal)"
            )
            assert "already-ahead" in src, (
                f"{script.name} must NAME the typed outcome"
            )
