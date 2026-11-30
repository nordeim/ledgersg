#!/usr/bin/env python3
"""P58/BE-P58-C1+C2 — the ratchet's own truths, RED-first.

S1 (the C1 RED->GREEN proof): the ratchet must run from ANY interpreter,
not only apps/backend/.venv/bin/mypy. The CI shape (pip install -e ".[dev]"
into the setup-python interpreter, no .venv) must work. The RED: run the
CURRENT ratchet with the venv path poisoned — it crashes FileNotFoundError
(a traceback, not a gate verdict). The GREEN: the fixed ratchet runs under
the same poison because it resolves mypy via sys.executable -m mypy.

S2 (the C2 RED->GREEN proof): a crashed mypy must FAIL the gate, not
false-green it. The RED: run the ratchet with a broken mypy invocation
(an unparseable config) — the current code counts 0 stdout errors and
prints RATCHET OK. The GREEN: the fixed ratchet detects the crash
(returncode not in {0,1}) and exits 1.

S3: the baseline-read guard (a corrupt pin file is a clean gate failure,
not a ValueError traceback).
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RATCHET = REPO / "scripts" / "mypy_ratchet.py"
VENV_MYPY = REPO / "apps" / "backend" / ".venv" / "bin" / "mypy"


def run_ratchet(env_extra=None, label=""):
    env = os.environ.copy()
    env.pop("MYPY_CONFIG_FILE", None)
    if env_extra:
        env.update(env_extra)
    proc = subprocess.run(
        [sys.executable, str(RATCHET)],
        capture_output=True, text=True, env=env, timeout=600,
    )
    out = (proc.stdout + proc.stderr).strip()
    print(f"--- {label} (rc={proc.returncode}) ---")
    print(out[:600])
    return proc.returncode, out


def s1_venv_shape():
    """C1: the ratchet must not depend on the .venv/bin/mypy path."""
    # Prove the shape exists: if the venv mypy is absent, the OLD ratchet
    # cannot even start. Simulate by renaming it away briefly.
    if VENV_MYPY.exists():
        backup = VENV_MYPY.with_suffix(".mypy-hidden")
        shutil.move(str(VENV_MYPY), str(backup))
        try:
            rc, out = run_ratchet(label="S1a: venv mypy HIDDEN (the CI shape)")
            ok = rc in (0, 1) and "Traceback" not in out and "FileNotFoundError" not in out
        finally:
            shutil.move(str(backup), str(VENV_MYPY))
    else:
        rc, out = run_ratchet(label="S1a: no venv mypy at all (the CI shape)")
        ok = rc in (0, 1) and "Traceback" not in out and "FileNotFoundError" not in out
    print(f"S1 {'PASS' if ok else 'FAIL'} — the ratchet runs without the .venv mypy path")
    return ok


def s2_crashed_mypy():
    """C2: a crashed mypy must FAIL (rc=1), never RATCHET OK.

    The crash shape (proven live): a plugin-import failure makes mypy
    exit 2 with the error on STDERR and ZERO ` error: ` lines on stdout —
    the old ratchet counted 0 stdout errors and printed RATCHET OK (the
    false green). The injection: swap the real plugins line in
    apps/backend/pyproject.toml for a nonexistent plugin (appending a
    second [mypy] table would be a TOML duplicate-key error mypy
    silently ignores — the swap is the real poison), run the ratchet,
    restore.
    """
    backend = REPO / "apps" / "backend"
    pyproject = backend / "pyproject.toml"
    original = pyproject.read_text()
    real = 'plugins = ["mypy_django_plugin.main", "mypy_drf_plugin.main"]'
    poisoned = 'plugins = ["nonexistent.plugin.thing"]'
    try:
        if real not in original:
            print("S2 FAIL — the real plugins line moved; update this probe")
            return False
        pyproject.write_text(original.replace(real, poisoned))
        rc, out = run_ratchet(label="S2: crashed mypy (rc must be 1, must NOT say RATCHET OK)")
    finally:
        pyproject.write_text(original)
    ok = rc == 1 and "RATCHET OK" not in out
    print(f"S2 {'PASS' if ok else 'FAIL'} — a crashed mypy fails the gate")
    return ok


def s3_baseline_guard():
    """L5: a corrupt baseline is a clean gate failure."""
    baseline = REPO / "scripts" / ".mypy_baseline"
    original = baseline.read_text()
    try:
        baseline.write_text("not-a-number\n")
        rc, out = run_ratchet(label="S3: corrupt baseline (clean FAIL expected)")
    finally:
        baseline.write_text(original)
    ok = rc == 1 and "Traceback" not in out and "ValueError" not in out
    print(f"S3 {'PASS' if ok else 'FAIL'} — a corrupt baseline fails cleanly")
    return ok


def s4_substrate_cycle():
    """C3+M1+H2 (the GREEN side): mint the p47-shaped drift through the
    real services, compact with the FIXED compactor, and verify the full
    contract — 0 orphaned REVERSAL entries, 12 canonical JEs, clean exit —
    then run the reset gate (which now asserts the journal) and confirm
    RESET OK on the compacted book."""
    import subprocess

    def run(cmd):
        return subprocess.run(
            [sys.executable] + cmd, capture_output=True, text=True, cwd=REPO, timeout=600
        )

    # mint + compact via the C3 harness (its --expect-fixed mode)
    harness = run([str(REPO / "scripts" / "p58_red_c3.py"), "--expect-fixed"])
    compact_ok = "GREEN check: PASS" in harness.stdout
    print(f"--- S4a: mint drift -> compact (fixed) ---\n{harness.stdout.strip()[-400:]}")
    # the reset gate on the compacted book
    reset = run([str(REPO / "scripts" / "reset_substrate.py")])
    print(f"--- S4b: the reset gate on the compacted book (rc={reset.returncode}) ---")
    print((reset.stdout + reset.stderr).strip()[-300:])
    reset_ok = reset.returncode == 0 and "RESET OK" in reset.stdout
    ok = compact_ok and reset_ok
    print(
        f"S4 {'PASS' if ok else 'FAIL'} — the orphan-free compaction "
        "+ the journal-asserting gate"
    )
    return ok


def s5_gc_guard():
    """M2 (the GREEN side): a probe user invited into the demo org must
    make the GC REFUSE (exit 1, nothing deleted); the cleanup restores
    the isolated world and the GC runs clean again."""
    import subprocess

    sys.path.insert(0, str(REPO / "apps" / "backend"))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
    import django  # noqa: E402

    django.setup()
    import logging

    logging.disable(logging.CRITICAL)
    from apps.core.models import AppUser, UserOrganisation

    guard_email = "p58-probe-guard@ledgersg.example.sg"
    AppUser.objects.filter(email=guard_email).delete()
    probe = AppUser.objects.create(email=guard_email, full_name="P58 Guard Probe")
    demo = AppUser.objects.filter(email="demo@ledgersg.sg").first()
    demo_org = UserOrganisation.objects.filter(user=demo).first().org
    role = UserOrganisation.objects.filter(org=demo_org).first().role
    UserOrganisation.objects.create(user=probe, org=demo_org, role=role)

    def run_gc():
        return subprocess.run(
            [sys.executable, str(REPO / "scripts" / "gc_probe_orgs.py")],
            capture_output=True, text=True, cwd=REPO, timeout=300,
        )

    refused = run_gc()
    print(f"--- S5a: GC with a shared-org probe user (rc={refused.returncode}) ---")
    print((refused.stdout + refused.stderr).strip()[-300:])
    guard_ok = refused.returncode == 1 and "BLAST-RADIUS REFUSED" in refused.stdout
    # nothing was deleted: the demo org still has its memberships
    demo_intact = UserOrganisation.objects.filter(user=demo, org=demo_org).exists()
    # cleanup: drop the test membership + user, the GC runs clean again
    AppUser.objects.filter(email=guard_email).delete()
    clean = run_gc()
    print(f"--- S5b: GC on the restored isolated world (rc={clean.returncode}) ---")
    clean_ok = clean.returncode == 0
    ok = guard_ok and demo_intact and clean_ok
    print(
        f"S5 {'PASS' if ok else 'FAIL'} — the blast-radius guard refuses, "
        "the demo org survives, the isolated GC runs"
    )
    return ok


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    steps = [
        ("s1", s1_venv_shape),
        ("s2", s2_crashed_mypy),
        ("s3", s3_baseline_guard),
        ("s4", s4_substrate_cycle),
        ("s5", s5_gc_guard),
    ]
    results = []
    for name, fn in steps:
        if only and only != name:
            results.append(None)
            continue
        results.append(fn())
    passed = sum(1 for r in results if r is True)
    total = sum(1 for r in results if r is not None)
    print(f"\nP58 PROBE: {passed}/{total}")
    sys.exit(0 if passed == total else 1)
