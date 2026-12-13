"""P133/D — the demo-image hardening (audit 1's F-09, RED-first).

The audit's finding: "Single-container (Hugging Face) image diverges
from the documented hardened posture … A published default DB
password is baked into the image, local sockets are ``trust``, and
the password is concatenated into SQL (breaks on a quote; injectable
by whoever controls the env) … Fix: Require ``DB_PASSWORD`` at start
(fail if unset), use ``psql -v`` variables with ``:'pw'`` quoting,
scope ``trust`` to the postgres OS user, and state in the image docs
that it is demo-only."

The audit's own scope note: limited by ``listen_addresses =
'localhost'`` — but a demo image that mirrors production habits
invites copy-paste into real deployments.
"""

from __future__ import annotations

import re
from pathlib import Path

DOCKER_DIR = Path(__file__).resolve().parents[4] / "docker"
ENTRYPOINT = DOCKER_DIR / "entrypoint.sh"
DOCKERFILE = DOCKER_DIR / "Dockerfile"
HF_DOC = DOCKER_DIR / "HF_docker_config.md"

DEFAULT_PASSWORD = "ledgersg_secret_to_change"


def _create_role_sites(text: str) -> list[str]:
    """Every line that both creates a role and interpolates the
    password into the SQL text."""
    return [
        ln for ln in text.splitlines()
        if "CREATE ROLE" in ln and "$DB_PASSWORD" in ln
    ]


class TestTheFailClosedGuard:
    def test_the_entrypoint_requires_a_real_password(self) -> None:
        """THE fail-closed gate: the entrypoint refuses to start when
        DB_PASSWORD is unset, empty, or the historical baked default
        (the audit's own fix — the image is no longer shippable with
        the demo default silently in place)."""
        text = ENTRYPOINT.read_text(encoding="utf-8")
        for shape in ('-z "$DB_PASSWORD"', "-z '$DB_PASSWORD'"):
            if shape in text:
                break
        else:
            assert '-z "$DB_PASSWORD"' in text, (
                "the entrypoint must fail closed on an empty DB_PASSWORD"
            )
        assert f'"{DEFAULT_PASSWORD}"' in text or (
            f"'{DEFAULT_PASSWORD}'" in text
        ), "the guard must refuse the historical baked default too"

    def test_no_baked_default_password_remains(self) -> None:
        """The Dockerfile no longer bakes the default (the image ships
        with the requirement, not the credential)."""
        text = DOCKERFILE.read_text(encoding="utf-8")
        assert f"DB_PASSWORD={DEFAULT_PASSWORD}" not in text, (
            "the published image must not bake the default DB password"
        )


class TestThePsqlVariableQuoting:
    def test_the_entrypoint_role_creates_use_psql_variables(self) -> None:
        """THE injection closure: the CREATE ROLE statements use
        ``psql -v pw=...`` with ``:'pw'`` placeholder quoting — the
        password never rides the SQL text (the audit's own fix)."""
        text = ENTRYPOINT.read_text(encoding="utf-8")
        sites = [
            ln for ln in text.splitlines() if "CREATE ROLE" in ln
        ]
        assert sites, "the entrypoint must create the role"
        interpolated = _create_role_sites(text)
        assert not interpolated, (
            "the password must never be interpolated into the SQL text — "
            f"use psql -v (offending lines: {interpolated[:2]})"
        )
        assert "-v pw=" in text, "the psql variable must be set"
        assert ":'pw'" in text, "the placeholder quoting must be used"

    def test_the_dockerfile_role_create_uses_psql_variables(self) -> None:
        """The same closure on the Dockerfile's own CREATE ROLE site
        (the image-build-time user)."""
        text = DOCKERFILE.read_text(encoding="utf-8")
        interpolated = _create_role_sites(text)
        assert not interpolated, (
            "the password must never be interpolated into the Dockerfile's "
            "CREATE ROLE SQL text"
        )
        assert "-v pw=" in text and ":'pw'" in text, (
            "the Dockerfile's role create must use psql -v + :'pw' quoting"
        )


class TestTheTrustScoping:
    def test_the_hba_trust_line_is_scoped_to_postgres(self) -> None:
        """THE trust scoping: the pg_hba ``local ... trust`` line covers
        the postgres OS user ONLY (the audit's own fix); every other
        local connection authenticates (scram-sha-256, the PG14+
        default digest)."""
        paths = ((ENTRYPOINT, "entrypoint"), (DOCKERFILE, "Dockerfile"))
        for path, label in paths:
            text = path.read_text(encoding="utf-8")
            unscoped = (
                "local   all             all"
                "                                     trust"
            )
            assert unscoped not in text, (
                f"an UNSCOPED local-all-all trust line rides {label}"
            )
        # the scoped shape: postgres-user trust + scram for the rest
        entrypoint = ENTRYPOINT.read_text(encoding="utf-8")
        assert re.search(
            r"local\s+all\s+postgres\s+trust", entrypoint
        ), "the scoped postgres-only trust line is missing"
        assert "scram-sha-256" in entrypoint, (
            "local non-postgres auth must carry scram-sha-256"
        )


class TestTheDemoOnlyDoctrine:
    def test_the_hf_doc_states_the_demo_only_posture(self) -> None:
        """The doc-truth row: the image's own doc states it is the
        demo surface, NOT the §15 hardened deployment posture."""
        text = HF_DOC.read_text(encoding="utf-8")
        assert "demo" in text.lower()
        assert "P133" in text, (
            "the P133/F-09 demo-only statement must name the sprint"
        )
