"""P348 (the z-sandbox alignment cross-check): the owner's verify harness
pins its expected rung — the corpus gates must pin that pin.

``docker/z-dev-sandbox-verify.sh`` + ``z-dev-sandbox-verify.env`` (the
owner's five-commit up/down/verify wrapper family) assert ``EXPECT_RUNG``
against the live container. Nothing else in the corpus reaches that env
file — the count-parity gate covers the runner and the README, but the
verify family's expectations are covered by no gate, so a future rung
landing without the docker env moving would drift silently (the exact
class the P84 corpus-truth doctrine closes everywhere else). This gate
pins ``EXPECT_RUNG`` to the schema header's declared version — born green
at v1.2.109; its red day is the next rung landing without the env moving.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
ENV = REPO / "docker" / "z-dev-sandbox-verify.env"
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"


class TestZSandboxVerifyRungParityP348:
    def test_the_verify_envs_expected_rung_equals_the_schema_header(self) -> None:
        env = ENV.read_text(encoding="utf-8")
        m = re.search(r"^EXPECT_RUNG=(\S+)", env, re.MULTILINE)
        assert m, "docker/z-dev-sandbox-verify.env must carry EXPECT_RUNG"
        header = SCHEMA.read_text(encoding="utf-8")[:4000]
        h = re.search(r"Version:\s*(\d+\.\d+\.\d+)", header)
        assert h, "the schema header must declare its version"
        assert m.group(1) == h.group(1), (
            f"the verify env's EXPECT_RUNG ({m.group(1)}) must equal the "
            f"schema header's version ({h.group(1)}) — the next rung landing "
            "must move docker/z-dev-sandbox-verify.env with it (the P84 "
            "corpus-truth doctrine, extended to the owner's verify family)"
        )

    def test_the_oldest_rung_expectation_is_present_and_shaped(self) -> None:
        env = ENV.read_text(encoding="utf-8")
        m = re.search(r"^EXPECT_OLDEST_RUNG=(\S+)", env, re.MULTILINE)
        assert m, "the verify env must carry EXPECT_OLDEST_RUNG (the ladder's start)"
        assert re.fullmatch(r"\d+\.\d+\.\d+", m.group(1)), (
            "EXPECT_OLDEST_RUNG must be a plain dotted version (the verify "
            "script's own numeric-sort doctrine — the lexicographic trap)"
        )
