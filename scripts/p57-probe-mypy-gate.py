#!/usr/bin/env python3
"""P57/BE-M1 live gate verification — the mypy ratchet's standing proof.

The register carried "CI hardening (the mypy gate)" and "the ruff
semantic batch — its mypy-gate conversation stays the registered
precondition" for 20+ sprints while the tooling sat unused (mypy +
strict mode + the django/drf plugins were installed and configured all
along; `make typecheck` exited 1 at an unmeasured, unpinned mass). This
sprint closed the precondition with a real artifact: the measured
baseline, the two-tree scope decision, the shrink-only ratchet, the CI
step, and the first slice (config/ to zero).

Three scenarios:

(S1) the ratchet passes at the pinned baseline — the count reported,
     never grown. The pin: scripts/.mypy_baseline (measured 898 this
     sprint, re-pinned 860 after the config/ slice).

(S2) the regression-catch — the gate's RED-proof, by execution: a temp
     module with a DELIBERATE type error is injected into the scope;
     the ratchet MUST exit 1 naming the growth (+ the injected file in
     the finding list); after the removal the ratchet MUST pass again.
     A gate that cannot fail is not a gate.

(S3) the first slice stands: the config/ tree is annotation-clean (the
     production-scope run's config-prefixed findings == 0; the slice =
     the urls.py + ratelimits.py + celery.py annotations + the two
     documented suppressions in pyproject [the un-stubbed imports; the
     split-settings star-import contract]).

Usage: python3 scripts/p57-probe-mypy-gate.py
   (the backend venv with mypy must exist; the dev env vars must be
   set for the django-stubs plugin — the script sets the dev defaults
   itself, matching the ratchet's own subprocess env inheritance)
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RATCHET = REPO / "scripts" / "mypy_ratchet.py"
BASELINE = REPO / "scripts" / ".mypy_baseline"
INJECTED = REPO / "apps" / "backend" / "common" / "_p57_ratchet_redproof.py"

# The dev-stack env the django-stubs plugin needs (the settings module
# reads DB_* / REDIS_URL at import time with defaults; the ratchet's
# subprocess inherits this).
ENV = {
    **os.environ,
    "DB_NAME": "ledgersg_dev",
    "DB_USER": "ledgersg",
    "DB_PASSWORD": "ledgersg_secret_to_change",
    "DB_HOST": "127.0.0.1",
    "DB_PORT": "5432",
    "REDIS_URL": "redis://127.0.0.1:6379/0",
}


def fail(msg: str) -> None:
    print(f"\nPROBE FAIL — {msg}")
    sys.exit(1)


def run_ratchet() -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(RATCHET)], capture_output=True, text=True, env=ENV
    )


def count_config_findings() -> int:
    proc = subprocess.run(
        [
            str(REPO / "apps" / "backend" / ".venv" / "bin" / "mypy"),
            "apps",
            "common",
            "config",
            "--exclude=/tests/",
        ],
        cwd=REPO / "apps" / "backend",
        capture_output=True,
        text=True,
        env=ENV,
    )
    return sum(
        1
        for ln in proc.stdout.splitlines()
        if ln.startswith("config/") and " error: " in ln
    )


def main() -> int:
    # ---------- S1: the ratchet passes at the pin --------------------------
    r1 = run_ratchet()
    pin = BASELINE.read_text().strip() if BASELINE.exists() else "UNPINNED"
    if r1.returncode != 0:
        fail(f"S1 the ratchet FAILS on the current tree: {r1.stdout.strip()[:400]}")
    print(f"[S1] the ratchet passes — {r1.stdout.strip().splitlines()[0]} (the pin: {pin})")

    # ---------- S2: the regression-catch (the gate's RED-proof) ------------
    if INJECTED.exists():
        INJECTED.unlink()
    INJECTED.write_text(
        '"""P57 RED-proof artifact — a DELIBERATE type error, injected only to\n'
        'prove the ratchet FAILS on a regression (removed right after).\n'
        'A gate that cannot fail is not a gate."""\n'
        "\n"
        "def _broken() -> int:\n"
        '    x: str = "not an int"\n'
        "    return x\n"
    )
    try:
        r2 = run_ratchet()
        if r2.returncode == 0:
            fail(
                "S2 the ratchet PASSED with an injected type error — the gate "
                "cannot catch regressions (a gate that cannot fail is not a gate)"
            )
        head = [ln for ln in r2.stdout.splitlines() if ln.strip()][0]
        if "_p57_ratchet_redproof" not in r2.stdout:
            fail(
                "S2 the ratchet failed but did not surface the injected file in "
                "its finding list — the diagnostics are incomplete"
            )
        print(f"[S2] the regression-catch — the injected error flipped the gate: {head}")
    finally:
        INJECTED.unlink()
    r3 = run_ratchet()
    if r3.returncode != 0:
        fail(f"S2 the ratchet did not recover after the cleanup: {r3.stdout.strip()[:300]}")
    print("[S2] the cleanup — the ratchet passes again at the pin")

    # ---------- S3: the config/ slice stands -------------------------------
    cfg = count_config_findings()
    if cfg != 0:
        fail(
            f"S3 the config/ tree reports {cfg} finding(s) — the first slice "
            "(the annotations + the documented suppressions) has regressed"
        )
    print("[S3] the config/ slice stands — the production-scope run's config findings: 0")

    # ---------- S4: the no-mypy interpreter fails LOUD ----------------------
    # P61/BE-P61-C1: `python -m mypy` under an interpreter with NO mypy
    # exits rc=1 with zero stdout — the pre-P61 gate counted 0 error
    # lines and printed "RATCHET OK" over a run that measured nothing
    # (proven on the base tree with /usr/bin/python3). The S4 proof:
    # find an interpreter that cannot import mypy (the CI missed-install
    # shape), run the ratchet under it, and REQUIRE the loud failure.
    import shutil  # noqa: PLC0415 — a probe-local import keeps S4 self-contained

    probe_py = None
    for py in (shutil.which("python3"), "/usr/bin/python3", "/usr/bin/python"):
        if not py:
            continue
        can_import = subprocess.run(
            [py, "-c", "import mypy"], capture_output=True
        ).returncode == 0
        if not can_import:
            probe_py = py
            break
    if probe_py is None:
        fail(
            "S4 skipped-proof: every interpreter on this host CAN import "
            "mypy (the no-mypy shape cannot be staged — point the probe at "
            "a bare python)"
        )
    r4 = subprocess.run([probe_py, str(RATCHET)], capture_output=True, text=True)
    if r4.returncode == 0:
        fail(
            "S4 the ratchet PASSED under a no-mypy interpreter — the P61-C1 "
            "false green is back (a gate passing over a run that measured "
            "nothing)"
        )
    if "no-mypy" not in r4.stdout:
        fail(
            "S4 the no-mypy failure is not the loud message: "
            f"{r4.stdout.strip()[:200]}"
        )
    print(
        f"[S4] the no-mypy interpreter ({probe_py}) fails loud — the "
        "rc=1-with-zero-findings shape is a hard FAIL, not a 0-count pass"
    )

    print(
        "\nPROBE PASS — the mypy gate is real (the P57/BE-M1 + the P61/C1):\n"
        "             the pin is enforced (the count may never grow), the\n"
        "             regression-catch is proven by execution (the injected\n"
        "             error flipped the gate, the cleanup restored it), the\n"
        "             first slice (config/ annotation-clean) stands, and\n"
        "             the no-mypy interpreter fails loud (the rc=1-with-\n"
        "             zero-findings shape is a hard FAIL, never a 0-count\n"
        "             pass — the P61-C1 seam closed)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
