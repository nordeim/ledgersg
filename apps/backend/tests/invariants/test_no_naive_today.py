"""
Timezone-aware date gate (P13/B-6).

`TIME_ZONE` is Asia/Singapore but containers run UTC: between 00:00 and
08:00 SGT the UTC date is a day behind, so any production call to
`date.today()` computes the wrong statutory date (F5 deadlines, aged
as-at defaults, converted-invoice posting dates, overdue counts). The
P11/L-3 sweep fixed the posting service but 8 production sites remained.

This gate walks the production source tree and fails on any
`date.today()` (or `datetime.today()`/`datetime.now()` naive variants)
outside the explicitly allowed files below.

P266 — the same doctrine extends to the TESTS tree (the fixture clock):
a naive ``datetime.now()``/``date.today()`` at a model-field assignment
in a fixture renders the naive value into the DB (a RuntimeWarning the
suite's default posture never fails on), so the fixture fabricates a
different clock than production runs — the 80%-of-suite-warnings
family the P266 census sized (253 bare-clock sites across the tests
tree: 161 ``datetime.now()`` + 92 ``date.today()``). The aware idioms:
``django.utils.timezone.now()`` for datetimes,
``django.utils.timezone.localdate()`` for dates.

The INTENTIONAL-naive payloads stay naive BY DESIGN and are enumerated
in TESTS_TREE_ALLOWED — each named with its reason. A naive ISO STRING
payload (the P264 ``coverage_submitted_at_naive`` refusal row) is not a
bare clock call and is never scanned.
"""

from pathlib import Path

# Files allowed to keep naive-today calls (none today — the list exists so
# a future justified exception is deliberate, not silent).
ALLOWED: dict[str, set[int]] = {}

# The tests-tree exceptions (P266): each entry names a line that keeps a
# bare clock call deliberately.
TESTS_TREE_ALLOWED: dict[str, set[int]] = {
    # the P109 gate's own docstring/gate prose (mentions the patterns,
    # never calls them)
    "tests/test_gst_read_surface_p109.py": {18, 172},
    # the P179 clock-boundary row's own prose (the historical L-01
    # finding's docstring + the assertion that BANS the naive pattern in
    # the p176 fixtures — the probe names the pattern, never calls it)
    "tests/gst/test_reminder_recipients_p179.py": {12, 149, 156},
}

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCAN_DIRS = ["apps", "common", "config"]
NAIVE_PATTERNS = (
    "date.today()",
    "datetime.today()",
    "datetime.now()",
    "datetime.utcnow()",
)


def test_no_naive_today_in_production_code() -> None:
    offenders = []
    for scan_dir in SCAN_DIRS:
        for path in (BACKEND_ROOT / scan_dir).rglob("*.py"):
            rel = str(path.relative_to(BACKEND_ROOT))
            if "tests" in path.parts or path.name.startswith("test_"):
                continue
            allowed_lines = ALLOWED.get(rel, set())
            for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if lineno in allowed_lines:
                    continue
                # commented-out code is not a call
                if line.lstrip().startswith("#"):
                    continue
                for pattern in NAIVE_PATTERNS:
                    if pattern in line:
                        offenders.append(f"{rel}:{lineno}: {line.strip()}")

    assert not offenders, (
        "Naive 'today' calls in production code — use timezone.localdate() "
        "(TIME_ZONE=Asia/Singapore vs UTC containers; P13/B-6):\n  " + "\n  ".join(offenders)
    )


def test_no_naive_clock_in_test_fixtures() -> None:
    """P266 — the fixture clock: the tests tree runs the SAME aware
    clock doctrine as production (the naive fixture renders a different
    clock than the code under test; the P264-era warnings census sized
    the family at 80% of the suite's warnings)."""
    offenders = []
    self_path = Path(__file__).resolve()
    scan_paths: list[Path] = []
    scan_paths.extend((BACKEND_ROOT / "tests").rglob("*.py"))
    for app_tests in (BACKEND_ROOT / "apps").glob("*/tests"):
        scan_paths.extend(app_tests.rglob("*.py"))
    for path in scan_paths:
        if path.resolve() == self_path:
            # the gate's own patterns/docstring prose (this file)
            continue
        rel = str(path.relative_to(BACKEND_ROOT))
        allowed_lines = TESTS_TREE_ALLOWED.get(rel, set())
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if lineno in allowed_lines:
                continue
            if line.lstrip().startswith("#"):
                continue
            for pattern in NAIVE_PATTERNS:
                if pattern in line:
                    offenders.append(f"{rel}:{lineno}: {line.strip()}")

    assert not offenders, (
        "Naive clock calls in test fixtures — use "
        "django.utils.timezone.now() / timezone.localdate() (the fixture "
        "clock must match the production clock; P266):\n  " + "\n  ".join(offenders)
    )
