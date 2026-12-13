"""
P193 (report 1's L-2) — the health endpoint's detail blocks are
token-gated: an externally reachable deployment can shrink the public
body to ``{status}``-plus-connectivity with ONE knob, without breaking
the in-network Docker healthcheck or the standing P134/P153 pins.

The audit's live finding: the public ``/health/`` disclosed the
``audit_emit`` counters and the ``breach_corpus.{password,email}``
loaded flags — aggregate integers and booleans (the P134/P153
unauthenticated-hygiene doctrine: no payloads, no org identifiers),
but still internals an internet-facing host need not show, AND the
flags revealed the breach-screening corpora were NOT loaded on the
live host.

The gate's shape (default-OPEN — the dev-parity + Docker-contract
preservation):
  * ``HEALTH_DETAIL_TOKEN`` UNSET (the default): the full detail body
    renders exactly as today (every standing pin, the Docker
    healthcheck and the sandbox readiness gate hold);
  * ``HEALTH_DETAIL_TOKEN`` SET: the detail blocks (``audit_emit``,
    ``breach_corpus``) render ONLY when the request carries the
    matching ``X-Health-Token`` header — the public body shrinks to
    the status + connectivity + version trio.

The in-network Docker healthcheck (``check_docker_health.py``) sends
the header; the z-sandbox + backend compose files SET the knob.
"""

import pytest
from django.test import RequestFactory, override_settings

pytestmark = pytest.mark.django_db


def _get_health():
    from config.urls import health_check

    request = RequestFactory().get("/api/v1/health/")
    return health_check(request)


class TestHealthDetailGateP193:
    def test_unset_token_keeps_the_full_detail_default_open(self) -> None:
        """The default-OPEN contract: with HEALTH_DETAIL_TOKEN unset
        (the dev/Docker parity default) the body carries the full
        detail — every standing pin (P134's audit_emit block, P153's
        breach_corpus gauge) holds unchanged."""
        with override_settings(HEALTH_DETAIL_TOKEN=""):
            response = _get_health()
            body = __import__("json").loads(response.content)
            assert body["status"] == "healthy"
            assert "audit_emit" in body, (
                "the default-open body keeps the P134 block — the "
                "Docker healthcheck and the readiness gates read it"
            )
            assert "breach_corpus" in body, (
                "the default-open body keeps the P153 gauge"
            )

    def test_set_token_shrinks_the_bare_public_body(self) -> None:
        """RED for L-2: with the token SET, a bare request gets the
        shrunk body — no audit_emit counters, no breach_corpus flags
        (the public posture report 1 asked for)."""
        with override_settings(HEALTH_DETAIL_TOKEN="op-sec-193"):
            response = _get_health()
            body = __import__("json").loads(response.content)
            assert body["status"] == "healthy"
            assert body["database"] == "connected"
            assert "audit_emit" not in body, (
                "a token-gated deployment's PUBLIC body carries no "
                "emission counters (report 1's L-2)"
            )
            assert "breach_corpus" not in body, (
                "the breach-corpus loaded flags are operational "
                "internals — behind the gate"
            )

    def test_matching_header_restores_the_detail(self) -> None:
        """The in-network healthcheck path: the matching X-Health-Token
        header restores the full detail (check_docker_health.py's own
        contract)."""
        from config.urls import health_check

        with override_settings(HEALTH_DETAIL_TOKEN="op-sec-193"):
            request = RequestFactory().get(
                "/api/v1/health/", HTTP_X_HEALTH_TOKEN="op-sec-193"
            )
            response = health_check(request)
            body = __import__("json").loads(response.content)
            assert "audit_emit" in body
            assert "breach_corpus" in body

    def test_wrong_header_keeps_the_shrunk_body(self) -> None:
        """A wrong token is the shrunk body (never a 403 — the health
        endpoint must answer probes from every layer, including the
        unauthenticated uptime pollers)."""
        from config.urls import health_check

        with override_settings(HEALTH_DETAIL_TOKEN="op-sec-193"):
            request = RequestFactory().get(
                "/api/v1/health/", HTTP_X_HEALTH_TOKEN="wrong-token"
            )
            response = health_check(request)
            body = __import__("json").loads(response.content)
            assert body["status"] == "healthy"
            assert "audit_emit" not in body

    def test_the_503_body_shrinks_under_the_gate_no_typeerror(self) -> None:
        """The DB-down world under the gate: the 503 body carries the
        generic status WITHOUT the detail blocks — and never the
        None-indexing TypeError (the mypy ratchet's own catch: the
        pre-fix except-branch indexed the None audit_emit unconditionally,
        turning a DB outage into a 500 crash under the token gate)."""
        import json
        from unittest.mock import patch

        from django.db import DatabaseError

        class _Down:
            def cursor(self) -> None:
                raise DatabaseError("simulated outage")

            def enter_allow_sharing(self) -> None:
                pass

        from config.urls import health_check

        with (
            override_settings(HEALTH_DETAIL_TOKEN="op-sec-193"),
            patch("config.urls.connection", _Down()),
        ):
            request = RequestFactory().get("/api/v1/health/")
            response = health_check(request)
            body = json.loads(response.content)
            assert body["status"] == "unhealthy"
            assert body["database"] == "disconnected"
            assert "audit_emit" not in body, (
                "the gated 503 body carries no counters — the public "
                "shrink doctrine holds in the DB-down world too"
            )
            assert "breach_corpus" not in body

    def test_the_503_body_keeps_the_detail_when_open(self) -> None:
        """The default-open DB-down contract (the P134 doctrine): the
        metrics read ONCE outside the try, so the 503 body carries the
        blocks when the gate is open."""
        import json
        from unittest.mock import patch

        from django.db import DatabaseError

        class _Down:
            def cursor(self) -> None:
                raise DatabaseError("simulated outage")

            def enter_allow_sharing(self) -> None:
                pass

        from config.urls import health_check

        with (
            override_settings(HEALTH_DETAIL_TOKEN=""),
            patch("config.urls.connection", _Down()),
        ):
            request = RequestFactory().get("/api/v1/health/")
            response = health_check(request)
            body = json.loads(response.content)
            assert body["status"] == "unhealthy"
            assert "audit_emit" in body, (
                "the default-open 503 body keeps the P134 block (the "
                "read-once-outside-the-try doctrine)"
            )
            assert "breach_corpus" in body

    def test_the_knob_is_templated_in_env_example(self) -> None:
        """The knob's documentation pin: `.env.example` carries the
        templated HEALTH_DETAIL_TOKEN with the before-you-expose
        doctrine (the env-sweep gate family's own contract)."""
        from pathlib import Path

        env_example = Path(__file__).resolve().parents[2] / ".env.example"
        text = env_example.read_text()
        assert "HEALTH_DETAIL_TOKEN" in text, (
            "the knob must be templated in .env.example (the P130 "
            "env-sweep doctrine: every settings-read knob is "
            "documented)"
        )
