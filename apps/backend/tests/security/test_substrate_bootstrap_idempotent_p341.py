"""
P341 — the substrate bootstrap must be idempotent for the STANDING
(already-verified) demo identity.

Found while restoring the canonical demo world on a live stack: the
script's header promises "Every step is idempotent (reuse what exists)",
but the re-run against a demo identity whose address is ALREADY verified
failed at the verify step with ``FAIL: no verification token … (register
+ resend both silent)`` — or, when an older token still sat in the log,
``FAIL: the verification confirm was rejected twice`` (the spent token
was replayed). The register is calm (P196: it never mints tokens for an
existing address) and the resend for a verified address is silent BY
DESIGN, so the ceremony can never mint a token for that identity — yet
the login would have succeeded (P197: the login ceremony is
verified-gated, so a successful login IS the proof).

The rows drive the REAL script against a stub API through the REAL
``bash`` path: the standing-identity stub answers the login and emits
no token, so the pre-fix script dies before step 1.
"""

from __future__ import annotations

import json
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from collections.abc import Iterator

REPO_ROOT = Path(__file__).resolve().parents[4]
SCRIPT = REPO_ROOT / "scripts" / "bootstrap_demo_substrate_session40.sh"


class _Stub(BaseHTTPRequestHandler):
    """The standing-identity world: register calm, resend calm, login OK."""

    def log_message(self, *_: object) -> None:  # silence
        return

    def _answer(self, payload: dict[str, object], status: int = 200) -> None:
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:  # noqa: N802 — http.server's contract
        length = int(self.headers.get("Content-Length") or 0)
        self.rfile.read(length)
        if self.path == "/api/v1/auth/login/":
            self._answer({"tokens": {"access": "STUB-ACCESS", "refresh": "STUB-REFRESH"}})
        elif self.path == "/api/v1/auth/verify-email/confirm/":
            # the token in the log is SPENT (or unknown) — a typed refusal
            self._answer({"error": {"code": "invalid_token", "message": "spent"}}, status=400)
        elif self.path.startswith("/api/v1/auth/"):
            # register / verify-email (resend) — the calm envelopes, no token
            self._answer({"detail": "calm"})
        else:
            self._answer({})

    def do_GET(self) -> None:  # noqa: N802
        if self.path.startswith("/api/v1/organisations/"):
            # an existing org — the reuse path ends the run at the next
            # step (the stub carries no contact), which is all the rows
            # need: they assert on the step-1 lines.
            self._answer(
                {"results": [{"id": "STUB-ORG", "name": "Ledger Demo Pte Ltd"}], "count": 1}
            )
        else:
            self._answer({"results": [], "count": 0})


@pytest.fixture(scope="module")
def stub_base() -> Iterator[str]:
    # VPS host fix (test-only, restored after the battery): hosts with dead
    # loopback TCP (the CageFS class) cannot curl a 127.0.0.1-bound stub
    # in-process — bind every interface and hand the script the public-IP
    # hairpin form instead
    server = ThreadingHTTPServer(("0.0.0.0", 0), _Stub)  # noqa: S104 — a test value, not a bind
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://194.164.64.163:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


def _run(base: str, backend_log: str) -> subprocess.CompletedProcess[str]:
    assert SCRIPT.exists(), SCRIPT
    return subprocess.run(
        ["bash", str(SCRIPT), base],
        capture_output=True,
        text=True,
        timeout=90,
        env={
            # VPS host fix (test-only, restored after the battery): hosts
            # without a system python3 (the CageFS class) resolve the script's
            # `python3` through the venv that runs this suite instead
            "PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin",
            "E2E_DEMO_EMAIL": "standing-demo@example.sg",
            "E2E_DEMO_PASSWORD": "demo1234pass",
            "E2E_BACKEND_LOG": backend_log,
        },
        check=False,
    )


def test_the_standing_verified_identity_skips_the_token_ceremony(
    stub_base: str, tmp_path: Path
) -> None:
    """No token anywhere in the log: the successful login is the proof."""
    log = tmp_path / "backend.log"
    log.write_text("an old log with no verification link\n", encoding="utf-8")
    done = _run(stub_base, str(log))
    out = done.stdout + done.stderr
    assert "[substrate] step 1 — user OK" in out, out[-600:]
    assert "no verification token" not in out, out[-600:]
    assert "rejected twice" not in out, out[-600:]


def test_a_spent_token_in_the_log_does_not_block_the_standing_identity(
    stub_base: str, tmp_path: Path
) -> None:
    """The log-rotation twin: a spent token from an earlier registration
    still sits in the log; replaying it is refused and must not end the
    run when the login already proves the address."""
    log = tmp_path / "backend.log"
    log.write_text(
        "verify-email?token=SPENTTOKENSPENTTOKENSPENTTOKENSPENTTOKEN\n", encoding="utf-8"
    )
    done = _run(stub_base, str(log))
    out = done.stdout + done.stderr
    assert "[substrate] step 1 — user OK" in out, out[-600:]
    assert "rejected twice" not in out, out[-600:]
