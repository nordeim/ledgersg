"""P110 contained-backend-stack gate — the fresh-volume reliability batch.

The P93-P106 gates pinned the contained stack's CONTRACT statically (no
Docker daemon exists in this sandbox class). P110 closes the blind spot
that posture left: the stack's own first-boot path was never executed
end-to-end, and the schema file carried a forward reference that makes a
fresh-volume boot ABORT.

The defect (found + reproduced live this session, on real PG 17):

- ``database_schema.sql``'s P107 upgrade block ALTERs
  ``core.pdpa_breach_log`` at the upgrade-path position, but the
  table itself is CREATED far later (the P104 end-of-file entity
  convention — the late sections create their tables after §12/§15).
- On a fresh load the ALTERs error (relation does not exist). The
  tolerant load paths (plain ``psql -f`` without ON_ERROR_STOP, CI's
  schema-load steps) mask it — 2 errors in the log, everything else
  lands.
- The DOCKER initdb path is NOT tolerant: the official postgres
  entrypoint runs every ``/docker-entrypoint-initdb.d/*.sql`` through
  ``psql -v ON_ERROR_STOP=1`` under ``set -Eeo pipefail``, and
  ``docker-initdb/02-test-db.sh`` uses ON_ERROR_STOP itself. Reproduced
  live: the load ABORTS at the first ALTER (exit 3) with 30 of 35
  domain objects loaded — the abort cascades (02-test-db.sh never
  runs, 03-app-role.sh never runs, the entrypoint dies, the restart
  policy re-boots a PG_VERSION-carrying volume that now SKIPS initdb:
  a silently-broken 30-object ledgersg_dev behind a "healthy"
  pg_isready).

The P110 fixes this gate pins:

- **A** — the schema's forward references are guarded (a DO block that
  checks ``to_regclass`` first: fresh loads skip with a NOTICE,
  existing hosts still get the ALTERs), PLUS the live
  ``ON_ERROR_STOP`` fresh-boot gate (real PG, scratch database, the
  entrypoint's own contract — runnable on every PG-bearing host,
  including this daemonless sandbox).
- **B** — the initdb chain is fail-closed (02-test-db.sh VERIFIES the
  object/policy counts it loaded; 03-app-role.sh touches the
  completion marker).
- **C** — the compose db healthcheck waits for the marker (the
  initdb temp server answers on the socket, so bare pg_isready can
  report healthy mid-init).
- **D** — the health check's database pair is env-driven
  (POSTGRES_TEST_DB parity with 02-test-db.sh).
- **E** — the orchestrator v2.6.0: TTY-agnostic exec (db/manage/shell
  work without a TTY — the AI-agent contract), the ``query`` one-shot,
  the ``update`` entry, the version drift probe extended, and
  ``test`` mints .docker.env before reading it.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]
REPO = BACKEND.parent.parent

COMPOSE = BACKEND / "docker-compose.yml"
SCHEMA = BACKEND / "database_schema.sql"
INITDB_TEST_DB = BACKEND / "docker-initdb" / "02-test-db.sh"
INITDB_APP_ROLE = BACKEND / "docker-initdb" / "03-app-role.sh"
HEALTH_CHECK = BACKEND / "tests" / "check_docker_health.py"
ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"


def _bash_n(path: Path) -> str:
    proc = subprocess.run(  # noqa: S603 — the repo's own file, trusted
        ["/bin/bash", "-n", str(path)],
        capture_output=True,
        text=True,
    )
    return proc.stderr.strip()


def _bash_function_span(script: str, fn: str) -> str:
    """The lines of one bash function body (fn() { ... } — the brace
    sits alone on its own line in this script's style)."""
    lines = script.splitlines()
    start = next(
        (i for i, ln in enumerate(lines) if re.match(rf"^{re.escape(fn)}\(\) \{{\s*$", ln)),
        None,
    )
    if start is None:
        return ""
    end = len(lines)
    depth = 1
    for i in range(start + 1, len(lines)):
        depth += lines[i].count("{") - lines[i].count("}")
        if depth <= 0:
            end = i + 1
            break
    return "\n".join(lines[start:end])


class TestSchemaFreshBootOrderingP110:
    """P110-A: the schema file loads clean under the Docker entrypoint's
    own ON_ERROR_STOP contract — no statement may reference a table
    created later in the file."""

    def test_the_pdpa_upgrade_block_is_forward_reference_guarded(self) -> None:
        """The P107 ALTER pair on core.pdpa_breach_log must live inside a
        to_regclass-guarded DO block: a fresh load (the table not yet
        created — its CREATE sits in the P104 end-of-file section)
        skips with a NOTICE instead of erroring; an existing host still
        gets the ALTERs."""
        text = SCHEMA.read_text()
        # the guarded block exists and wraps the ALTER pair
        assert "to_regclass('core.pdpa_breach_log')" in text, (
            "the P107 upgrade block must guard on to_regclass('core.pdpa_breach_log')"
        )
        # no bare ALTER on the table may survive OUTSIDE the guard: the
        # guarded copy is the only `ALTER TABLE core.pdpa_breach_log`
        # occurrence pair. Extract the DO block containing the guard
        # and assert both ALTERs live inside it.
        guard_pos = text.find("to_regclass('core.pdpa_breach_log')")
        assert guard_pos != -1
        # find the enclosing DO $$ ... $$ block around the guard
        do_start = text.rfind("DO $$", 0, guard_pos)
        do_end = text.find("$$;", guard_pos)
        assert do_start != -1 and do_end != -1, (
            "the to_regclass guard must live inside a DO block"
        )
        block = text[do_start:do_end]
        assert block.count("ALTER TABLE core.pdpa_breach_log") == 2, (
            "both P107 ALTERs must live inside the guarded DO block"
        )
        # the schema-wide sweep: any OTHER statement referencing the
        # table before its CREATE position must also be guarded — the
        # class, not the instance. The CREATE position:
        create_pos = text.find("CREATE TABLE IF NOT EXISTS core.pdpa_breach_log")
        assert create_pos != -1, "the pdpa_breach_log CREATE must exist"
        head = text[:create_pos]
        # every reference in the head must sit inside a DO block that
        # guards on to_regclass (the audit writer's own pattern). Find
        # all statement-level references outside DO-guarded blocks.
        pattern = (
            r"^(ALTER TABLE|CREATE POLICY|DROP POLICY|CREATE INDEX|CREATE TRIGGER"
            r"|COMMENT ON)\s+.{0,40}pdpa_breach_log"
        )
        for m in re.finditer(pattern, head, re.MULTILINE):
            # locate the enclosing DO block, if any
            s = head.rfind("DO $$", 0, m.start())
            e = head.find("$$;", s) if s != -1 else -1
            inside_guarded_do = (
                s != -1 and e != -1 and m.start() > s and m.start() < e
                and "to_regclass" in head[s:e]
            )
            assert inside_guarded_do, (
                f"unguarded forward reference at schema line "
                f"{head[:m.start()].count(chr(10)) + 1}: {m.group(0)!r} — "
                "the table is created later in the file (the P104 "
                "end-of-file convention); guard it or move it below the CREATE"
            )

    def test_the_live_on_error_stop_fresh_boot_load(self) -> None:
        """THE keystone: load database_schema.sql into a scratch database
        with ON_ERROR_STOP=1 — the Docker entrypoint's own contract
        (psql -v ON_ERROR_STOP=1 under set -Eeo pipefail). RED while the
        forward reference aborts the load (exit 3, 30 of 35 objects);
        GREEN when the whole file lands clean. Runnable on every
        PG-bearing host — including this daemonless sandbox — because it
        speaks plain psql to the running instance, exactly like the
        container's initdb does."""
        env = os.environ.copy()
        db_user = env.get("DB_USER", "ledgersg")
        db_password = env.get("DB_PASSWORD", "ledgersg_secret_to_change")
        db_host = env.get("DB_HOST", "127.0.0.1")
        db_port = env.get("DB_PORT", "5432")
        scratch = "p110_fresh_boot_probe"

        psql = env.get("PGBIN_PSQL")
        if psql is None:
            candidates = [
                Path("/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"),
                Path("/usr/bin/psql"),
            ]
            psql = next((str(c) for c in candidates if c.exists()), None)
        if psql is None:
            import pytest

            pytest.skip("no psql binary on this host — the live gate needs PG tooling")

        import subprocess as sp

        env["PGPASSWORD"] = db_password

        def run_psql(*args: str, check: bool = False) -> sp.CompletedProcess:
            return sp.run(  # noqa: S603 — the repo's own host, trusted
                [psql, "-h", db_host, "-p", db_port, "-U", db_user, *args],
                capture_output=True,
                text=True,
                env=env,
                timeout=300,
            )

        # clean slate (idempotent probe)
        run_psql("-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {scratch}")
        created = run_psql("-d", "postgres", "-c", f"CREATE DATABASE {scratch}")
        assert created.returncode == 0, (
            f"could not create the scratch probe database: {created.stderr}"
        )
        try:
            # the entrypoint's own contract
            load = run_psql(
                "-d", scratch, "-v", "ON_ERROR_STOP=1", "-f", str(SCHEMA)
            )
            assert load.returncode == 0, (
                "the ON_ERROR_STOP fresh-boot load ABORTED — the Docker "
                "initdb path dies on this file:\n"
                f"{load.stderr[:2000]}"
            )
            # the end-state counts (the DEPLOYMENT §4 verification pair)
            objs = run_psql(
                "-d", scratch, "-tAc",
                "SELECT count(*) FROM information_schema.tables WHERE "
                "table_schema IN ('core','coa','gst','journal','invoicing','banking','audit')",
            )
            # P240 in-step: 43 -> 44 / 144 -> 147 (the claim-then-verify
            # UEN lifecycle rung — core.uen_claim + its THREE policies)
            # P241 in-step: 44 -> 45 / 147 -> 150 (the sole-filer
            # break-glass rung — core.filing_break_glass + its THREE policies)
            # # P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 47 → 48/157 — core.session_revoke + its THREE §17b policies).
            assert objs.stdout.strip() == "48", (
                "expected 48 domain objects (the P251 logout-scoping "
                f"ledger rung), got {objs.stdout.strip()!r}"
            )
            # P285 in-step: 157 -> 158 (the RLS purge rung — the
            # invoicenow_coverage DELETE policy)
            pols = run_psql("-d", scratch, "-tAc", "SELECT count(*) FROM pg_policies")
            assert pols.stdout.strip() == "158", (
                "expected 158 policies (the P285 RLS purge rung), "
                f"got {pols.stdout.strip()!r}"
            )
        finally:
            run_psql("-d", "postgres", "-c", f"DROP DATABASE IF EXISTS {scratch}")

    def test_the_schema_header_and_changelog_carry_v1_2_18(self) -> None:
        """The schema header + changelog carry the latest version (the
        every-change-ships-a-version convention; P111 in-step: the pin
        moved v1.2.18 → v1.2.19)."""
        # P119 in-step: v1.2.19 -> v1.2.20 (the statutory-record
        # immutability layer). P120 in-step: v1.2.20 -> v1.2.21 (the
        # reverse-charge attribution + the FX-fallback disclosure).
        # P121 in-step: v1.2.21 -> v1.2.22 (the period-lock DB trigger).
        text = SCHEMA.read_text()
        # P133 in-step: v1.2.29 -> v1.2.29 (the audit-coverage transient
        # security-artifact rung — the ladder's close + the token_hash redaction).
        # P134 in-step: v1.2.29 -> v1.2.30 (the app-role DB timeouts
        # rung — audit 1's F-05 executable half).
        # P135: no schema change (read-time computed surfaces — v1.2.30 holds).
        # P136 in-step: v1.2.30 -> v1.2.31 (the MFA/TOTP core rung —
        # audit 2's H-02's first leg).
        # P137/P138 in-step: v1.2.31 -> v1.2.32 (the step-up window + the
        # breach-alert clock rung — audit 2's H-02's second leg).
        # P139 in-step: v1.2.32 -> v1.2.33 (the webauthn/passkey rung —
        # the fresh-boot census moves with it: 37 -> 39 domain objects,
        # 123 -> 129 policies).
        # P141 in-step: v1.2.33 -> v1.2.34 (the breach-alert forced-reset
        # column-only rung).
        # P142 in-step: v1.2.34 -> v1.2.35 (the passkey passwordless login
        # CONSTRAINT-ONLY rung — the kind CHECK admits 'passwordless';
        # the census UNCHANGED at 39/129).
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
# P241 in-step: 44/147/39 -> 46/151/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in text, "the header must carry v1.2.75"
        assert "v1.2.75 (2026-12-16)" in text, (
            "the changelog must carry the P228 row"
        )
        assert "v1.2.70 (2026-12-16)" in text, (
            "the changelog must carry the P227 row"
        )
        assert "v1.2.69 (2026-12-16)" in text, (
            "the changelog must carry the P226 row"
        )
        assert "v1.2.67 (2026-12-15)" in text, (
            "the changelog must carry the P221 row"
        )
        assert "v1.2.34 (2026-12-09)" in text, (
            "the changelog must carry the P141 row"
        )
        assert "v1.2.31 (2026-12-08)" in text, (
            "the changelog must carry the P136 row"
        )
        assert "v1.2.19 (2026-12-07)" in text, "the changelog must carry the P110 row"


class TestInitdbFailClosedP110:
    """P110-B: the initdb chain verifies what it loaded and marks its
    completion — a fresh volume can never silently serve a partial
    schema."""

    def test_02_test_db_verifies_the_counts_it_loaded(self) -> None:
        """After loading the schema into ${TEST_DB}, the script must probe
        the domain-object and policy counts and FAIL the boot on a
        mismatch (the ON_ERROR_STOP semantics extended to the
        end-state: the container dies loudly at first-boot)."""
        err = _bash_n(INITDB_TEST_DB)
        assert not err, f"02-test-db.sh has a syntax error: {err}"
        text = INITDB_TEST_DB.read_text()
        assert "information_schema.tables" in text, (
            "02-test-db.sh must probe the domain-object count it just loaded"
        )
        assert "pg_policies" in text, "the policy count must ride the same probe"
        assert "EXPECTED" in text and "mismatch" in text.lower(), (
            "the probe must compare against an expected pair and name a mismatch"
        )

    def test_03_app_role_touches_the_completion_marker(self) -> None:
        """The LAST init script touches the marker file the compose db
        healthcheck waits for — the initdb temp-server race (bare
        pg_isready answers on the socket DURING initialization, so
        'healthy' mid-init is a lie)."""
        err = _bash_n(INITDB_APP_ROLE)
        assert not err, f"03-app-role.sh has a syntax error: {err}"
        text = INITDB_APP_ROLE.read_text()
        assert ".ledgersg-init-complete" in text, (
            "03-app-role.sh must touch the init completion marker "
            "(the last initdb step — the healthcheck's gate)"
        )


class TestComposeFirstBootHealthP110:
    """P110-C: the db healthcheck gates on the init completion marker."""

    def test_db_healthcheck_waits_for_the_init_marker(self) -> None:
        """pg_isready AND the marker file: during the initdb temp-server
        phase the socket answers but the marker does not exist, so db
        stays starting until the whole init chain has landed."""
        import yaml

        compose = yaml.safe_load(COMPOSE.read_text())
        hc = compose["services"]["db"].get("healthcheck")
        assert hc, "the db service must carry a healthcheck"
        flat = " ".join(str(p) for p in hc["test"])
        assert ".ledgersg-init-complete" in flat, (
            "the db healthcheck must wait for the init completion marker"
        )
        assert "pg_isready" in flat, "the readiness probe must stay (post-init)"


class TestHealthCheckParityP110:
    """P110-D: the health check's database pair is env-driven — the same
    POSTGRES_TEST_DB variable 02-test-db.sh reads."""

    def test_both_databases_is_env_driven(self) -> None:
        text = HEALTH_CHECK.read_text()
        assert "POSTGRES_TEST_DB" in text, (
            "the test database name must read POSTGRES_TEST_DB (02-test-db.sh parity)"
        )
        assert 'os.environ.get("POSTGRES_TEST_DB", "test_ledgersg_dev")' in text, (
            "the default must stay the parity name test_ledgersg_dev"
        )

    def test_self_test_covers_the_renamed_test_db(self) -> None:
        """The self-test walks the env-driven pair: a renamed test
        database is probed by NAME, not the hardcoded default."""
        proc = subprocess.run(  # noqa: S603 — the repo's own file, trusted
            # P115/L-06: spawn through the interpreter already
            # running the suite (the .venv-layout assumption was
            # the non-hermetic seam).
            [sys.executable, str(HEALTH_CHECK), "--self-test"],
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc.returncode == 0, (
            f"--self-test must pass — stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
        assert "renamed" in proc.stdout or "POSTGRES_TEST_DB" in proc.stdout, (
            "the self-test PASS line must name the env-driven pair case"
        )


class TestOrchestratorAgentErgonomicsP110:
    """P110-E: the orchestrator v2.6.0 — TTY-agnostic exec, the query
    one-shot, the update entry, the extended version probe."""

    def test_exec_entries_are_tty_agnostic(self) -> None:
        """db/manage/shell pass -it only when a TTY exists — a
        non-interactive AI agent gets clean piped stdio (the documented
        'agents interact with the stack' contract)."""
        err = _bash_n(ORCHESTRATOR)
        assert not err, f"backend_api_service_docker.sh has a syntax error: {err}"
        script = ORCHESTRATOR.read_text()
        assert "isatty" in script or "[ -t 0 ]" in script or '[ -t 1 ]' in script, (
            "the orchestrator must detect a TTY before passing -it to docker exec"
        )
        for fn in ("stack_db", "stack_manage", "stack_shell"):
            span = _bash_function_span(script, fn)
            assert span, f"{fn} must exist"
            assert "$DOCKER_TTY" in span or "TTY" in span, (
                f"{fn} must route its -it through the TTY detection"
            )
        # no bare `docker exec -it` COMMAND may remain — the exec lines
        # route through $DOCKER_TTY (comments/help prose may spell the
        # pre-P110 shape; commands must not).
        bare = [
            ln.strip()
            for ln in script.splitlines()
            if re.search(r"^\s*docker\s+exec\s+-it\b", ln)
        ]
        assert not bare, (
            f"the bare `docker exec -it` command must be gone — route through "
            f"the TTY-aware variable so non-interactive agents are not "
            f"refused: {bare!r}"
        )

    def test_the_query_one_shot_exists(self) -> None:
        """`query [-d DB] \"SQL\"` — the agent's zero-ceremony psql probe
        (no TTY, no interactive session)."""
        script = ORCHESTRATOR.read_text()
        assert "stack_query" in script and "query)" in script, (
            "the query subcommand must exist"
        )
        span = _bash_function_span(script, "stack_query")
        assert "docker exec" in span and "psql" in span, (
            "query must exec psql inside the ledgersg_db container"
        )
        help_span = _bash_function_span(script, "show_help")
        assert "query" in help_span, "the help text must teach query"

    def test_the_update_entry_exists(self) -> None:
        """`update` — the cloud agent's one-command upgrade path:
        git pull (ff-only) + rebuild + up -d --wait + the drift report,
        volumes KEPT."""
        script = ORCHESTRATOR.read_text()
        assert "stack_update" in script and "update)" in script, (
            "the update subcommand must exist"
        )
        span = _bash_function_span(script, "stack_update")
        assert "git pull" in span and "--ff-only" in span, (
            "update must pull ff-only (never a surprise merge/rebase)"
        )
        assert "compose build" in span or "compose_cmd build" in span, (
            "update must rebuild the images after the pull"
        )
        help_span = _bash_function_span(script, "show_help")
        assert "update" in help_span, "the help text must teach update"

    def test_version_probe_gains_the_policy_count_and_marker(self) -> None:
        """The version drift detector names the policy count and the
        schema-version marker (a same-count older volume is caught)."""
        script = ORCHESTRATOR.read_text()
        span = _bash_function_span(script, "stack_version")
        assert "pg_policies" in span, "the live probe must count policies too"
        assert "apportionment_rate" in span, (
            "the live probe must check the v1.2.17+ schema marker column"
        )

    def test_stack_test_mints_docker_env_before_reading_it(self) -> None:
        """A fresh host that runs `test` first must not fail on a missing
        .docker.env — ensure_docker_env runs before the grep."""
        script = ORCHESTRATOR.read_text()
        span = _bash_function_span(script, "stack_test")
        ensure_pos = span.find("ensure_docker_env")
        grep_pos = span.find("LEDGERSG_DOCKER_DB_PASSWORD")
        assert ensure_pos != -1 and grep_pos != -1 and ensure_pos < grep_pos, (
            "stack_test must call ensure_docker_env before reading .docker.env"
        )

    def test_the_version_banner_reads_2_16_0(self) -> None:
        # P119 in-step: 2.6.0 -> 2.7.0 (the cloud-ergonomics batch);
        # P128 in-step: 2.7.0 -> 2.8.0 (the colour-code repair — all six
        # log colours carried only the ESC escape text, no styling
        # sequence; restored verbatim this sprint);
        # P145 in-step: 2.8.0 -> 2.9.0 (the agent-onboarding completion)
        script = ORCHESTRATOR.read_text()
        # P154 in-step: 2.9.0 -> 2.10.0 (the agent-reset batch — the
        # `reset` subcommand + the /repo-scripts mount).
        # P179 in-step: 2.10.0 -> 2.11.0 (the PG 17 family alignment —
        # the db image joins the dev sandbox and the docker/ z-sandbox
        # mirror at postgres:17-trixie, the glibc base; the db
        # healthcheck's start_period moves to the mirror's 180s).
        # P236 in-step: 2.15.0 -> 2.16.0 (the journal-invariant backstop
        # rung joins the health contract — check_docker_health.py gains
        # the v1.2.77 trigger-body probes + the initdb mirror; the
        # banner was the P236 sweep's one straggler — the header comment
        # and the README/AGENTS/CLAUDE rows had already moved).
        assert "v2.16.0" in script, "the orchestrator version banner must read 2.16.0"

    def test_the_colour_constants_carry_styling_sequences(self) -> None:
        """P142 (the display-mangling trap's structural closure): the
        six colour constants on disk are STYLED (the CSI shape
        ``\\033[<params>m``) — and they always were (verified against
        the P128 parent, the P128 commit, and HEAD with a
        transport-safe probe). The trap: the shell tool's display
        transport EATS the literal ``[0;31m`` sequences, so a bare
        display of ``RED='\\033[0;31m'`` reads as ``RED='\\033'`` (the
        bare-ESC "bug") — TWO sessions (P128 and the P142 planning
        walk) each mistook the mangled display for a real defect
        (P128's own commit message documents a repair of a bug that
        never existed — its patch carries only the banner hunks,
        consistent with nothing having been wrong). This byte pin
        closes the class: the gate asserts the TRUE on-disk bytes, so
        the next agent who sees a mangled display checks THIS gate
        instead of investigating a phantom. Read the file from disk
        (the gate's own read is transport-safe) — never trust a
        displayed copy of these lines."""
        script = ORCHESTRATOR.read_text()
        constants = re.findall(r"^(RED|GREEN|YELLOW|BLUE|PURPLE|NC)='([^']*)'", script, re.M)
        found = dict(constants)
        assert set(found) == {"RED", "GREEN", "YELLOW", "BLUE", "PURPLE", "NC"}, (
            f"the six colour constants must exist — got {sorted(found)}"
        )
        for name, value in found.items():
            assert re.fullmatch(r"\\033\[[0-9;]*m", value), (
                f"{name} must carry the styled CSI sequence (got {value!r} — "
                "if this reads as the bare-ESC shape, suspect the DISPLAY "
                "transport, not the file: verify with od or a transport-safe "
                "probe before 'fixing' anything)"
            )


class TestTheSchemaLoadFlagCensusP192:
    """P192 / audit 1's AUD-14 (the register's last action row): the
    schema's PostgreSQL ≥ 16 guard aborts only its own ``DO`` block
    under ``psql`` without ``ON_ERROR_STOP`` — everything else loads
    on PG 15 and the run APPEARS to succeed (an advisory guard under
    default flags). The P179 wave landed the doctrine on the main
    paths (DEPLOYMENT §7's note + the exact commands, the initdb
    script's two flagged loads); this census pins the CLASS: every
    ``psql`` load of ``database_schema.sql`` inside the repo's shell
    scripts must carry the stop flag, so a new edge script that loads
    unflagged fails a gate instead of shipping the advisory shape."""

    def test_every_docker_family_schema_load_is_flagged(self) -> None:
        offenders: list[str] = []
        for script in sorted((REPO / "docker").glob("*.sh")):
            for i, line in enumerate(script.read_text().splitlines(), 1):
                s = line.strip()
                if (
                    "psql" in s
                    and "database_schema" in s
                    and s.startswith("psql")
                    and "ON_ERROR_STOP" not in s
                ):
                    offenders.append(f"{script.name}:{i}: {s[:80]}")
        assert not offenders, (
            "P192 (AUD-14): every schema load in the docker/ family must "
            "carry ON_ERROR_STOP — the guard is advisory under default "
            "psql flags and a pre-16 host would half-load. "
            f"Offenders: {offenders}"
        )
