"""P234 / Leg A — the corpus-pins extension, round two (the surfaces
the p233 gate family still missed; the plan:
``docs/REMEDIATION_PLAN_2026-12-16_P234.md``).

The finding (confirmed at source this session, surface-by-surface):
the p233 pins killed the drift class on the surfaces they cover —
but four more living surfaces drifted through the same escape (no
pin) plus the env-parity family the owner's standing
``.env.example``-matches-the-codebase deliverable names:

- DEPLOYMENT §9's ``test:e2e:full`` row: "74 specs: 15 always + 59
  backend-gated" (the manifest says 86, 15+71) — the P233 re-aim
  fixed the §9 VITEST row (pinned by g3) but this e2e row in the
  same block escaped;
- the z-sandbox SKILL's §0.1 target sentence: "the **P232**
  upstream brief … moves the target to **4081 / 1314 / 86** at
  **v1.2.74**" — internally contradictory (4081/v1.2.75 is the
  P233 brief; the refresh summary's own P232 row says 4061 at
  v1.2.74);
- ``apps/web/.env.example``'s e2e header: "48 of the 63" (the
  manifest says 71 of the 86);
- the root ``.env.example`` index map: NINE settings-read backend
  vars missing (WEBAUTHN_ORIGIN, WEBAUTHN_RP_ID, MFA_ENCRYPTION_KEY,
  MFA_ENCRYPTION_KEY_PREVIOUS, BREACH_PASSWORD_CORPUS_FILE,
  BREACH_EMAIL_CORPUS_FILE, BREACH_CORPUS_MAX_BYTES,
  HEALTH_DETAIL_TOKEN, TRUSTED_PROXIES) against the index's own
  "every live variable, verified against the code" claim;
- ``apps/web/.env.example``'s e2e section: three vars the tooling
  reads (E2E_BACKEND_LOG, E2E_FORCED_RESET_EMAIL,
  E2E_FORCED_RESET_PASSWORD) undocumented.

The fix: the surfaces re-aimed + THIS gate pins them — the next
count change or env-var landing without a matching surface edit
FAILS the suite.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[4]
DEPLOYMENT = REPO / "docs" / "DEPLOYMENT.md"
Z_SANDBOX_SKILL = REPO / "docker" / "z-sandbox-tests-execution_SKILL.md"
WEB_ENV_EXAMPLE = REPO / "apps" / "web" / ".env.example"
ROOT_ENV_EXAMPLE = REPO / ".env.example"
MANIFEST = REPO / "scripts" / "status_manifest.json"

# the nine backend vars the root index map must carry (every var
# config/settings/*.py reads that apps/backend/.env.example documents
# — the P134-P193 waves landed them; the index's own header claims
# "every live variable")
_THE_NINE = (
    "WEBAUTHN_RP_ID",
    "WEBAUTHN_ORIGIN",
    "MFA_ENCRYPTION_KEY",
    "MFA_ENCRYPTION_KEY_PREVIOUS",
    "BREACH_PASSWORD_CORPUS_FILE",
    "BREACH_EMAIL_CORPUS_FILE",
    "BREACH_CORPUS_MAX_BYTES",
    "HEALTH_DETAIL_TOKEN",
    "TRUSTED_PROXIES",
)


def _manifest() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return data


class TestCorpusPinsP234:
    """The surfaces the p233 family missed, pinned."""

    def test_p1_deployment_section9_e2e_row_carries_the_manifest(self) -> None:
        """DEPLOYMENT §9's ``test:e2e:full`` row carries the
        manifest's e2e total with the always/gated split (the exact
        row the P233 re-aim missed one block below the vitest row it
        fixed)."""
        m = _manifest()
        total = m["e2e"]
        always = m["e2e_always"]
        gated = m["e2e_gated"]
        text = DEPLOYMENT.read_text(encoding="utf-8")
        row = re.search(
            r"npm run test:e2e:full\s+#\s*(\d+) specs:\s*(\d+) always"
            r"\s*\+\s*(\d+) backend-gated",
            text,
        )
        assert row, "the §9 test:e2e:full expect-row must exist"
        assert int(row.group(1)) == total, (
            f"the §9 e2e row must carry the manifest total ({total}) — "
            f"found {row.group(1)}"
        )
        assert int(row.group(2)) == always, (
            f"the §9 e2e row must carry the manifest always split "
            f"({always}) — found {row.group(2)}"
        )
        assert int(row.group(3)) == gated, (
            f"the §9 e2e row must carry the manifest gated split "
            f"({gated}) — found {row.group(3)}"
        )

    def test_p2_z_sandbox_skill_target_sentence_is_consistent(self) -> None:
        """The z-sandbox SKILL §0.1 "moves the target to" sentence
        carries the CURRENT brief's figures at the CURRENT schema
        version — the P233 label with the P232 figures (the
        internally-contradictory shape) fails; the schema version is
        pinned to the schema header's own line. P303 re-aim: the
        verb accepts BOTH forms — "moves the target to" (the
        count-changing waves) and "the target HOLDS at" (the
        counts-HOLD doc-side waves, P303 the first: a hold wave
        that wrote "moves to" would itself be the overstatement
        class the wave polices)."""
        schema_text = (
            REPO / "apps" / "backend" / "database_schema.sql"
        ).read_text(encoding="utf-8")
        header = re.search(r"Version:\s+(\d+\.\d+\.\d+)", schema_text)
        assert header, "the schema header must carry its version"
        schema_version = header.group(1)

        text = Z_SANDBOX_SKILL.read_text(encoding="utf-8")
        sentence = re.search(
            r"the (?:\*\*)?P(\d+)(?:\*\*)? upstream brief.*?"
            r"(?:moves the target\s+to|the target\s+HOLDS\s+at) \*\*"
            r"(\d+) / (\d+) / (\d+)\*\*"
            r" at \*\*v(\d+\.\d+\.\d+)\*\*",
            text,
            re.DOTALL,
        )
        assert sentence, "the §0.1 target sentence must exist"
        m = _manifest()
        assert sentence.group(2) == str(m["backend"]), (
            f"the target sentence must carry the manifest backend count "
            f"({m['backend']}) — found {sentence.group(2)}"
        )
        assert sentence.group(3) == str(m["web_unit"]), (
            f"the target sentence must carry the manifest web count "
            f"({m['web_unit']}) — found {sentence.group(3)}"
        )
        assert sentence.group(4) == str(m["e2e"]), (
            f"the target sentence must carry the manifest e2e count "
            f"({m['e2e']}) — found {sentence.group(4)}"
        )
        assert sentence.group(5) == schema_version, (
            f"the target sentence must carry the schema header's version "
            f"({schema_version}) — found {sentence.group(5)}"
        )

    def test_p3_web_env_example_e2e_header_carries_the_manifest(self) -> None:
        """``apps/web/.env.example``'s e2e tooling header carries the
        manifest's gated/total figures (the "48 of the 63" P13-era
        shape is dead)."""
        m = _manifest()
        text = WEB_ENV_EXAMPLE.read_text(encoding="utf-8")
        header = re.search(
            r"backend-dependent e2e specs \(\s*(\d+) of the (\d+)", text
        )
        assert header, "the e2e tooling header must carry its counts"
        assert int(header.group(1)) == m["e2e_gated"], (
            f"the header must carry the manifest gated count "
            f"({m['e2e_gated']}) — found {header.group(1)}"
        )
        assert int(header.group(2)) == m["e2e"], (
            f"the header must carry the manifest e2e total "
            f"({m['e2e']}) — found {header.group(2)}"
        )

    def test_p4_root_env_index_carries_every_backend_var(self) -> None:
        """The root ``.env.example`` index map (its own header:
        "every live variable, verified against the code") carries
        the nine P134-P193 backend vars — the map cannot silently
        drift below the app template again."""
        text = ROOT_ENV_EXAMPLE.read_text(encoding="utf-8")
        # the map section: between the backend header and the web
        # SECTION DIVIDER (the plain "apps/web/.env.local" string also
        # appears in the file's top boilerplate — split on the divider)
        map_section = text.split("── apps/web/.env.local", 1)[0]
        missing = [
            var for var in _THE_NINE if var not in map_section
        ]
        assert not missing, (
            "the root index's backend map must carry every live "
            f"backend var — missing: {', '.join(missing)}"
        )

    def test_p5_web_env_example_documents_the_e2e_tooling_vars(self) -> None:
        """``apps/web/.env.example``'s e2e section documents the three
        vars the tooling actually reads (the runner's log path + the
        forced-reset journey's credential pair) — the P141/P199-era
        additions."""
        text = WEB_ENV_EXAMPLE.read_text(encoding="utf-8")
        for var in (
            "E2E_BACKEND_LOG",
            "E2E_FORCED_RESET_EMAIL",
            "E2E_FORCED_RESET_PASSWORD",
        ):
            assert var in text, (
                f"the web template must document {var} — the e2e "
                "tooling reads it"
            )
