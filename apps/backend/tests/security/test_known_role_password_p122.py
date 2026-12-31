"""P122 — the known database-role password (audit 1's M-05).

The 2026-12-07 independent audit (finding M-05, Medium): "Known
database-role password shipped in the schema and compose defaults …
The API container *requires* the real password (`:?`), but the DB side
falls back to the published one, and the schema creates both login
roles with it. The only production guard in code rejects a *superuser*
role (`ledgersg.E095`), not a *known password*. A deployment that
loads the schema without rotating leaves the roles reachable by anyone
who can reach port 5432."

The audit's fix: "Create the roles `NOLOGIN` in the schema and set
passwords in the bootstrap script from required env vars (`:?`, no
default). Add a deploy check that fails if `rolpassword` matches the
placeholder."

P122 lands all four legs (schema v1.2.23):

- §15 creates both roles NOLOGIN — the placeholder string disappears
  from the schema file; the bootstrap seam is psql meta-variables
  (``\\if :{?owner_password}`` / ``\\if :{?app_password}`` → ALTER
  ROLE … LOGIN PASSWORD :'…'), so no variables means NOLOGIN roles:
  the deployment is unreachable (fail-closed), never open with a
  known password.
- docker-compose.yml:47 requires the app password (`:?`) — no
  published fallback.
- backend_api_service_docker.sh mints a RANDOM app password into
  .docker.env (the placeholder write is gone).
- The production boot guard `ledgersg.E096` (the E095 precedent):
  a login probe with the placeholder; a successful probe fails the
  boot.

The DEV-PARITY convention (this sandbox's ledgersg_app password —
the seven RLS/audit test files' direct psycopg connects + the P80
runbook line) is intentional, documented and gated: it stays, but the
schema/compose/orchestrator stop being its source.
"""

import re
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from types import ModuleType

BACKEND_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = BACKEND_ROOT.parent.parent  # apps/backend -> apps -> the repo root
SCHEMA = BACKEND_ROOT / "database_schema.sql"
COMPOSE = BACKEND_ROOT / "docker-compose.yml"
ORCHESTRATOR = BACKEND_ROOT / "backend_api_service_docker.sh"
RUNBOOK = REPO_ROOT / "docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
RLS_TEST = BACKEND_ROOT / "tests/security/test_rls_transaction_isolation.py"

PLACEHOLDER = "CHANGE_ME_IN_PRODUCTION"


# ---------------------------------------------------------------------------
# 1. the schema (v1.2.23) — NOLOGIN roles + the psql bootstrap seam
# ---------------------------------------------------------------------------


class TestSchemaHardeningP122:
    def test_the_placeholder_is_gone_from_the_schema(self) -> None:
        sql = SCHEMA.read_text(encoding="utf-8")
        assert sql.count(PLACEHOLDER) == 0, (
            "the published password must not ship in the schema file — "
            "a deployment that loads it unrotated leaves the roles "
            "reachable by anyone who can reach port 5432 (audit 1's M-05)"
        )

    def test_the_roles_are_created_nologin(self) -> None:
        sql = SCHEMA.read_text(encoding="utf-8")
        assert "CREATE ROLE ledgersg_owner NOLOGIN;" in sql
        assert "CREATE ROLE ledgersg_app NOLOGIN;" in sql, (
            "both §15 roles are created NOLOGIN — the login capability + "
            "the password arrive ONLY from the bootstrap seam"
        )

    def test_the_psql_bootstrap_seam_ships(self) -> None:
        sql = SCHEMA.read_text(encoding="utf-8")
        assert "\\if :{?owner_password}" in sql, (
            "the owner bootstrap seam (a psql meta-variable) must ship"
        )
        assert "\\if :{?app_password}" in sql, (
            "the app bootstrap seam (a psql meta-variable) must ship"
        )
        assert (
            "ALTER ROLE ledgersg_owner WITH LOGIN PASSWORD :'owner_password';"
            in sql
        )
        assert (
            "ALTER ROLE ledgersg_app WITH LOGIN PASSWORD :'app_password';"
            in sql
        ), (
            "the seam turns NOLOGIN roles into LOGIN ones ONLY when the "
            "deployer passes the passwords (--set=app_password=…) — "
            "fail-closed: absent variables leave the roles NOLOGIN"
        )

    def test_the_schema_header_is_v1223(self) -> None:
        sql = SCHEMA.read_text(encoding="utf-8")
        header = re.search(r"Version:\s+([\d.]+)", sql)
        # P133 in-step: v1.2.29 -> v1.2.29 (the audit-coverage transient
        # security-artifact rung — the ladder's close + the token_hash redaction).
        # P134 in-step: v1.2.29 -> v1.2.30 (the app-role DB timeouts
        # rung — audit 1's F-05 executable half).
        # P156 in-step: v1.2.41 -> v1.2.42 (the partial-exemption rung, M-09).
        # P158 in-step: v1.2.42 -> v1.2.52 (the attributable-RC catalogue rung, L-07).
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder rung — ADD COLUMN ONLY).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin (the
        # banking.payment org FK CASCADE → RESTRICT; the census HOLDS 48/158).
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert header and header.group(1) == "1.2.109", (
            "the header must carry the changelog's latest version "
            "(v1.2.30 — the P134 app-role timeouts rung)"
        )
        assert "v1.2.30 (2026-12-08)" in sql, "the changelog's newest row"

    @pytest.mark.django_db
    def test_no_table_or_policy_changed_35_117(self) -> None:
        """The P122 batch is role DDL + a boot check: no table, view, or
        policy changes (the P108 counting doctrine)."""
        from django.db import connection

        sql = SCHEMA.read_text(encoding="utf-8")
        schema_alt = "core|coa|gst|journal|invoicing|banking|audit"
        tables = len(
            re.findall(rf"^CREATE TABLE (?:IF NOT EXISTS )?({schema_alt})\.", sql, re.M)
        )
        views = len(re.findall(rf"CREATE (?:OR REPLACE )?VIEW ({schema_alt})\.", sql))
# P186 in-step: 39/129/34 -> 40/133/35 (the P186 outbox
# rung — gst.reminder_delivery + its 4 policies + trigger).
        # P197 in-step: 41 -> 42 / 137 -> 141 (the email-outbox rung).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 47 → 48 — core.session_revoke; the header/banner 1.2.86).
        assert tables + views == 48, f"39 domain objects — got {tables + views}"
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM pg_policies WHERE schemaname "
                "IN ('core','coa','gst','journal','invoicing','banking','audit')"
            )
            policies = cursor.fetchone()[0]
        # P197 in-step: 41 -> 42 / 137 -> 141 (the email-outbox rung).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 154 → 157 policies — core.session_revoke's THREE §17b policies).
# P285 in-step: the RLS purge rung's census re-pin (157 -> 158).
        assert policies == 158, f"129 policies — got {policies}"


# ---------------------------------------------------------------------------
# 2. the compose + the orchestrator — no published fallback anywhere
# ---------------------------------------------------------------------------


class TestComposeAndOrchestratorP122:
    def test_the_compose_requires_the_app_password(self) -> None:
        compose = COMPOSE.read_text(encoding="utf-8")
        assert f":-{PLACEHOLDER}" not in compose, (
            "the DB side must not fall back to the published password "
            "while the API side requires the real one (the audit's exact "
            "drift)"
        )
        m = re.search(
            r"POSTGRES_APP_PASSWORD: \$\{LEDGERSG_DOCKER_APP_PASSWORD:\?[^}]*\}",
            compose,
        )
        assert m, (
            "POSTGRES_APP_PASSWORD must be ${LEDGERSG_DOCKER_APP_PASSWORD:?…} "
            "— required, no default"
        )

    def test_the_orchestrator_mints_a_random_app_password(self) -> None:
        text = ORCHESTRATOR.read_text(encoding="utf-8")
        assert text.count(PLACEHOLDER) == 0, (
            "the orchestrator must not mint the published placeholder "
            "into .docker.env"
        )
        m = re.search(
            r"LEDGERSG_DOCKER_APP_PASSWORD=\$\(head -c 24 /dev/urandom \| "
            r"base64 \| tr -d '\\n' \| tr -d '=\+/'\)",
            text,
        )
        assert m, (
            "the app password is minted with the same /dev/urandom recipe "
            "as the other secrets (SECRET_KEY / DB_PASSWORD / REDIS_PASSWORD)"
        )


# ---------------------------------------------------------------------------
# 3. the boot guard — ledgersg.E096 (the E095 precedent)
# ---------------------------------------------------------------------------


class TestTheKnownPasswordBootGuardP122:
    @pytest.fixture()
    def production(self, monkeypatch: pytest.MonkeyPatch) -> "ModuleType":
        """Import config.settings.production with a boot-shaped SECRET_KEY
        (≥ 50 chars, not a known default — the H-06 gate). base.py is
        already imported in the test process with the dev .env's key, so
        the patch rides the cached module's attribute — the star-import
        re-reads it."""
        strong_key = "P122-guard-test-secret-key-" + "x" * 40
        monkeypatch.setenv("SECRET_KEY", strong_key)
        import config.settings.base as base

        monkeypatch.setattr(base, "SECRET_KEY", strong_key)
        import importlib

        import config.settings.production as mod

        return importlib.reload(mod)

    def test_the_check_is_registered_in_production(
        self, production: "ModuleType"
    ) -> None:
        assert hasattr(production, "check_runtime_db_known_password"), (
            "the E096 boot guard (check_runtime_db_known_password) must "
            "be reachable from config.settings.production beside E095 "
            "(P336/D4: the gates live in config/settings/boot_gates.py; "
            "production re-exports them — one definition, two profiles)"
        )
        # P336/D4: the guard's SOURCE moved VERBATIM to the shared boot-gates
        # module (the registration decorators run on import); the channel
        # and the check id are read where the source now lives.
        source = (BACKEND_ROOT / "config/settings/boot_gates.py").read_text(
            encoding="utf-8"
        )
        assert '@checks.register("database")' in source, (
            "the guard rides the same registration channel as E095"
        )
        assert "ledgersg.E096" in source, "the guard's check id"

    def test_the_guard_fails_the_boot_when_the_placeholder_authenticates(
        self, production: "ModuleType", monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """A successful login probe with the placeholder = the deployment
        loaded the schema (or the compose default) without rotating —
        the boot fails with E096."""
        import psycopg

        class _ProbeConn:
            def close(self) -> None:
                pass

        monkeypatch.setattr(psycopg, "connect", lambda **kw: _ProbeConn())
        result = production.check_runtime_db_known_password(None)
        assert len(result) == 1 and result[0].id == "ledgersg.E096", (
            "a probe that AUTHENTICATES with the placeholder must fail "
            "the boot (a single E096 error)"
        )
        assert "rotate" in result[0].msg.lower()

    def test_the_guard_passes_when_the_placeholder_is_rotated(
        self, production: "ModuleType", monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The probe cannot authenticate (the password was rotated) — no
        finding. The guard is conservative: only a positive
        placeholder-auth fails the boot."""
        import psycopg

        def _refused(**kw: object) -> None:
            raise psycopg.OperationalError(
                "fe_sendauth: no password supplied / authentication failed"
            )

        monkeypatch.setattr(psycopg, "connect", _refused)
        assert production.check_runtime_db_known_password(None) == []

    def test_the_guard_probes_the_configured_serving_role(
        self, production: "ModuleType", monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The probe targets the configured host/port/USER with the
        placeholder — the operational test of 'rolpassword matches the
        placeholder' (pg_authid is superuser-only; a login probe is
        the only in-container test)."""
        import psycopg

        seen = {}

        def _probe(**kw: object) -> None:
            seen.update(kw)
            raise psycopg.OperationalError("refused")

        monkeypatch.setattr(psycopg, "connect", _probe)
        production.check_runtime_db_known_password(None)
        assert seen["password"] == PLACEHOLDER, "the probe's password"
        assert "user" in seen and seen["user"], "the configured serving role"


# ---------------------------------------------------------------------------
# 4. the dev-parity convention — intentional, gated, NOT schema-sourced
# ---------------------------------------------------------------------------


class TestDevParityP122:
    def test_the_dev_parity_convention_stays_intact(self) -> None:
        """The sandbox's ledgersg_app dev password (the seven RLS/audit
        test files' direct psycopg connects + the P80 runbook line) is
        the documented DEV parity — P122 changes its SOURCE (the
        schema/compose/orchestrator), never the convention itself."""
        rls = RLS_TEST.read_text(encoding="utf-8")
        m = re.search(r'user="ledgersg_app",\s*\n\s*password="([^"]+)"', rls)
        assert m and m.group(1) == PLACEHOLDER, (
            "the RLS test's app-role connect — the P80 gate's own anchor"
        )
        runbook = RUNBOOK.read_text(encoding="utf-8")
        assert f"role password is `{PLACEHOLDER}`" in runbook, (
            "the runbook's §0 convention line (the P80 gate)"
        )
