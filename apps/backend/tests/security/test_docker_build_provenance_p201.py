"""P201 — the backend Docker family's build-provenance batch.

The D8 remediation (audits 2026-12-12_5 R5-I4 / _6 LSG-L-01) gave the
health body an honest version (the installed package, never a hardcoded
literal) and the ``LEDGERSG_BUILD_SHA`` env knob — the deploy-provenance
surface. The backend Docker family predates the knob: the compose anchor
never forwards it, the Dockerfile never bakes it, the orchestrator's
``version`` probe never surfaces it, and the health checker's API row
prints the raw body without the provenance pair.

The batch (the contained stack answers "what am I running" end to end):
the compose anchor forwards ``LEDGERSG_DOCKER_BUILD_SHA`` (the ``up``
operator's knob, empty default — the health key stays absent on a dev
stack), the Dockerfile gains the ``ARG``/``ENV`` bake (``docker compose
build --build-arg LEDGERSG_BUILD_SHA=$(git rev-parse HEAD)`` puts the
commit INSIDE the image, so the health body self-reports the exact tree
the image was built from), the orchestrator's ``version`` entry surfaces
the checkout SHA + the LIVE container's provenance pair, and the health
checker parses the body's ``version``/``build_sha`` into its detail line
(fail-soft — a proxy's HTML page is not a provenance claim).
"""

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

BACKEND = Path(__file__).resolve().parents[2]
COMPOSE = BACKEND / "docker-compose.yml"
DOCKERFILE = BACKEND / "Dockerfile"
ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"
HEALTH_CHECK = BACKEND / "tests" / "check_docker_health.py"
TEST_DB_BOOT = BACKEND / "docker-initdb" / "02-test-db.sh"


def _compose() -> str:
    return COMPOSE.read_text()


def _orchestrator() -> str:
    return ORCHESTRATOR.read_text()


class TestDockerBuildProvenanceP201:
    def test_the_compose_build_anchor_forwards_the_build_sha_knob(self) -> None:
        """The Dockerfile's ARG needs the knob at BUILD time. The shared
        build anchor forwards the operator's ``LEDGERSG_DOCKER_BUILD_SHA``
        (empty default) into the ARG — and the runtime env anchor must
        NOT re-declare ``LEDGERSG_BUILD_SHA``: an empty runtime
        re-declaration would clobber the image's ENV bake and muddy the
        provenance claim (what the image IS beats what the operator
        told the container)."""
        text = _compose()
        head = text.split("services:")[0]
        assert re.search(r"^x-backend-build: &backend-build", head, re.MULTILINE), (
            "the build config must live once (the x-backend-build "
            "anchor — the P94 deduplication convention, extended)"
        )
        assert 'LEDGERSG_BUILD_SHA: "${LEDGERSG_DOCKER_BUILD_SHA:-}"' in head, (
            "the build anchor must forward the knob into the Dockerfile's "
            "ARG (the build-time bake; empty default — the D8 additive "
            "contract: absent knob, absent build_sha key)"
        )
        env_anchor = re.search(
            r"^x-backend-env: &backend-env\n(.*?)(?=^\S)", text, re.DOTALL | re.MULTILINE
        )
        assert env_anchor, "the x-backend-env anchor must head docker-compose.yml"
        assert "LEDGERSG_BUILD_SHA" not in env_anchor.group(1), (
            "the RUNTIME anchor must not re-declare LEDGERSG_BUILD_SHA — "
            "an empty re-declaration clobbers the image's ENV bake and "
            "the health body would stop self-reporting the built commit"
        )

    def test_the_dockerfile_bakes_the_build_arg(self) -> None:
        """``docker compose build`` must be able to put the commit SHA
        INSIDE the image (the ARG/ENV pair) — the build-provenance the
        health body then self-reports at runtime."""
        text = DOCKERFILE.read_text()
        assert re.search(r"^ARG LEDGERSG_BUILD_SHA", text, re.MULTILINE), (
            "the Dockerfile must declare ARG LEDGERSG_BUILD_SHA (the "
            "build-time input: --build-arg LEDGERSG_BUILD_SHA=<sha>)"
        )
        assert re.search(
            r"^ENV LEDGERSG_BUILD_SHA", text, re.MULTILINE
        ), "the Dockerfile must ENV-persist the ARG into the runtime layer"

    def test_the_orchestrator_version_probe_surfaces_provenance(self) -> None:
        """The ``version`` subcommand — the agent's "what am I running"
        answer — must carry the checkout's SHA and probe the LIVE api
        container's health body for the version/build_sha pair (the
        image-vs-checkout drift a stale image otherwise hides)."""
        text = _orchestrator()
        assert 'git -C "${SCRIPT_DIR}/../.." rev-parse HEAD' in text, (
            "the version probe must report the CHECKOUT's SHA (git "
            "rev-parse HEAD — the tree the operator is running from)"
        )
        assert "build_sha" in text, (
            "the version probe must surface the live container's "
            "build_sha (the image's own provenance claim)"
        )
        assert re.search(
            r'docker exec "\$\{API_CONTAINER\}" python -c', text
        ), (
            "the provenance probe reads the LIVE api container's health "
            "body (a docker exec + python urllib), not the file system"
        )

    def test_the_orchestrator_up_bakes_the_checkout_sha(self) -> None:
        """The seamless contract: ``up`` defaults the knob to the
        CHECKOUT's SHA when the operator did not set one — every
        container the stack raises self-reports the exact tree the
        operator is running from, with no manual --build-arg."""
        text = _orchestrator()
        default_bake = re.search(
            r"LEDGERSG_DOCKER_BUILD_SHA[^\n]*rev-parse HEAD", text
        )
        assert default_bake, (
            "the orchestrator's up path must default "
            "LEDGERSG_DOCKER_BUILD_SHA from git rev-parse (the checkout "
            "SHA — the seamless bake; empty outside a git tree, "
            "fail-soft)"
        )

    def test_the_initdb_comment_carries_the_p201_in_step_row(self) -> None:
        """02-test-db.sh's expected-pair comment must carry the v1.2.58
        in-step row (the cross-type overlap rung was TRIGGER-BODY-ONLY —
        the pair HOLDS at 42/141; the comment names the wave so the
        next rung's author finds the trail."""
        text = TEST_DB_BOOT.read_text()
        assert "v1.2.58" in text, (
            "the 02-test-db.sh expected-pair comment must name the "
            "v1.2.58 rung (trigger-body-only — the pair HOLDS at 42/141)"
        )
        assert "42/141" in text, "the expected pair stays 42/141 post-P201"


def _load_health_check() -> Any:
    spec = importlib.util.spec_from_file_location("check_docker_health", HEALTH_CHECK)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class _FakeResponse:
    """urllib's context-manager response stand-in — the bounded read."""

    def __init__(self, body: str, status: int = 200) -> None:
        self._body = body.encode()
        self.status = status

    def read(self, size: int = -1) -> bytes:  # noqa: ARG002 — urllib's shape
        return self._body

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, *args: object) -> None:
        return None


class TestHealthCheckProvenanceParsingP201:
    def test_the_api_row_surfaces_the_provenance_pair(self) -> None:
        """A JSON health body carrying version + build_sha must land in
        the CheckResult detail (the operator's at-a-glance "what build
        is this" answer), next to the raw prefix the row always had."""
        module = _load_health_check()

        body = json.dumps(
            {
                "status": "healthy",
                "database": "connected",
                "version": "1.0.0",
                "build_sha": "deadbeefcafe",
            }
        )

        class _Opener:  # the stubbed urllib layer — no network
            @staticmethod
            def urlopen(request: object, timeout: int = 10) -> _FakeResponse:
                return _FakeResponse(body)

        module.urllib.request.urlopen = _Opener.urlopen
        result = module._api_health("http://127.0.0.1:9/health/")
        assert result.ok is True
        assert "version=1.0.0" in result.detail, (
            "the api row's detail must carry the parsed version (the D8 "
            "surface — the installed package's version)"
        )
        assert "build_sha=deadbeefcafe" in result.detail, (
            "the api row's detail must carry the parsed build_sha when "
            "the body carries it (the deploy-provenance knob)"
        )

    def test_the_parse_is_fail_soft_off_json_and_absent_sha(self) -> None:
        """The honest degradation pair: a non-JSON body (a proxy's HTML
        error page) keeps the bare 200 prefix — no fabricated
        provenance; a JSON body WITHOUT build_sha (the dev default —
        the knob unset) reports the version alone, never a fabricated
        SHA."""
        module = _load_health_check()

        class _OpenerHTML:  # the proxy's error page — not a health body
            @staticmethod
            def urlopen(request: object, timeout: int = 10) -> _FakeResponse:
                return _FakeResponse("<html>502 Bad Gateway</html>")

        module.urllib.request.urlopen = _OpenerHTML.urlopen
        html_result = module._api_health("http://127.0.0.1:9/health/")
        assert html_result.ok is True
        assert "version=" not in html_result.detail, (
            "an HTML body is not a provenance claim — the parse must "
            "fail soft, never fabricate"
        )

        no_sha = json.dumps(
            {"status": "healthy", "database": "connected", "version": "1.0.0"}
        )

        class _OpenerNoSha:  # the dev default — the knob unset
            @staticmethod
            def urlopen(request: object, timeout: int = 10) -> _FakeResponse:
                return _FakeResponse(no_sha)

        module.urllib.request.urlopen = _OpenerNoSha.urlopen
        bare = module._api_health("http://127.0.0.1:9/health/")
        assert bare.ok is True
        assert "version=1.0.0" in bare.detail
        assert "build_sha=" not in bare.detail, (
            "the absent knob's body carries NO build_sha key — the row "
            "must not report one (the D8 additive contract)"
        )

    def test_the_self_test_covers_the_provenance_parse(self) -> None:
        """``--self-test`` (the P93 gate's daemonless lane) must exercise
        the provenance parse — a regression in the suffix would
        otherwise pass the existing closed-port rows."""
        result = subprocess.run(  # noqa: S603 — constant args: the repo's own checker
            [sys.executable, str(HEALTH_CHECK), "--self-test"],
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == 0, (
            "the self-test must stay green with the provenance rows "
            f"({result.stdout[-400:]!r})"
        )
        assert "provenance" in result.stdout.lower(), (
            "the self-test must NAME the provenance row it exercised "
            "(a silent skip is not a proof)"
        )

    def test_the_orchestrator_stays_syntax_clean(self) -> None:
        """The standing bash -n gate (P93's class) — the version probe's
        new legs must not regress it."""
        result = subprocess.run(  # noqa: S603 — constant args: the repo's own orchestrator
            ["bash", "-n", str(ORCHESTRATOR)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, f"orchestrator syntax error: {result.stderr}"
