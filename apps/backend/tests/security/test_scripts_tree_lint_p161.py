"""P161 / Leg D — the scripts/ lint register (the P61 remainder).

The repo-root ``scripts/`` tree sits OUTSIDE the backend gate's scope
(``ruff check .`` runs at ``apps/backend`` with its own pyproject);
the root tree was never gated. This suite pins the register's honest
shape:

- the DEFAULT-profile gate runs over ``scripts/`` from the repo root
  and passes at zero findings — the MECHANICAL classes (F401 unused
  imports, E702 one-line statements, E401 multiple-imports) are FIXED
  at the source, and the BY-DESIGN classes (E402: the probe scripts
  bootstrap django/sys.path BEFORE their imports — the documented
  probe convention) carry the scoped per-file-ignores in the root
  pyproject.toml;
- the config EXISTS (the tree is gated from now on — a new scripts/
  file that breaks the default profile fails the suite).

The STRICT profile (the backend pyproject's select set) is NOT the
register's gate: the operational scripts are probes/bootstraps by
design (S603 subprocesses, S105 literal probe tokens, the P61
register's own text); forcing the production profile onto them is a
rewrite, not a fix. The default profile + the scoped ignores is the
honest register closure.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SCRIPTS = REPO / "scripts"
PYPROJECT = REPO / "pyproject.toml"


class TestScriptsTreeLintP161:
    def test_the_root_pyproject_exists_and_gates_scripts(self) -> None:
        """RED at base: no root pyproject.toml exists."""
        assert PYPROJECT.exists(), (
            "the repo-root pyproject.toml — the scripts/ tree's gate "
            "config (the per-file-ignores for the by-design classes) — "
            "is the deliverable of this leg"
        )
        text = PYPROJECT.read_text(encoding="utf-8")
        assert "[tool.ruff]" in text or "[tool.ruff.lint" in text, (
            "the ruff config section exists"
        )
        assert "E402" in text, (
            "the scoped E402 allowance for the probe bootstrap class"
        )

    def test_scripts_default_profile_zero_findings(self) -> None:
        """The register's gate: `ruff check scripts/` from the root."""
        result = subprocess.run(
            [sys.executable, "-m", "ruff", "check", "scripts/"],
            capture_output=True,
            text=True,
            cwd=REPO,
        )
        # locate ruff if -m is unavailable: beside the RUNNING
        # interpreter first (P324/L-2 — the venv-portable shape), then
        # the repo-venv fallback
        if result.returncode != 0 and "No module named ruff" in result.stderr:
            ruff = Path(sys.executable).parent / "ruff"
            if not ruff.is_file():
                ruff = (
                    REPO
                    / "apps"
                    / "backend"
                    / ".venv"
                    / "bin"
                    / "ruff"
                )
            result = subprocess.run(
                [str(ruff), "check", "scripts/"],
                capture_output=True,
                text=True,
                cwd=REPO,
            )
        assert result.returncode == 0, (
            "the scripts/ tree fails the default-profile gate — fix the "
            f"mechanical classes:\n{result.stdout[-2000:]}"
        )
