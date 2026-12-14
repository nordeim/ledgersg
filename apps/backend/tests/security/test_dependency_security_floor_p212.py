"""P212 — the dependency-security floor (the standing pip-audit
posture check's seven-CVE register, surfaced at the P211 tree).

The register (pip-audit 2.10.1 on the venv, `--skip-editable`,
"Found 7 known vulnerabilities in 1 package" — django 6.0.10, every
row fixed in the 6.0.11 patch release of the same 6.0.x line):

- CVE-2026-132092 — SQL injection in the ``range`` and ``in``
  lookups under query aliases (the ORM lookup path every
  django-filter surface rides);
- CVE-2026-132809 — gis ``OGRGeometry.wkb`` undersized buffer
  (inert here — no contrib.gis);
- CVE-2026-115868 — ``truncatechars_html`` /
  ``django.utils.text.Truncator.chars()``;
- CVE-2026-127929 + CVE-2026-119642 — the admin changelist
  view-permission pair (inert in production — ``ENABLE_ADMIN``
  defaults false);
- CVE-2026-124827 — gis ``RasterField`` file creation (inert);
- CVE-2026-125673 — ``UpdateCacheMiddleware`` / ``cache_page``
  (inert — not in this stack's middleware chain).

The exposure read is honest in the plan (§0a): four rows are inert
at this tree, but the ``range``/``in``-lookup row touches live
query construction, and the same-line patch bump closes all seven
at minimal framework risk. The npm side measured clean in-step
(``npm audit``: 0 vulnerabilities, prod + full).

This suite pins (the P70 precedent's shape — a posture closure
earns its own standing row):

1. the CVE floor — the INSTALLED Django meets 6.0.11 (RED at
   6.0.10, the pre-bump tree measured);
2. the manifest↔venv coherence — the pyproject's ``django==X`` pin
   equals the INSTALLED version (the root-requirements stub's own
   lesson class: a manifest that contradicts the environment is a
   silent-drift trap; the row is the control pre- AND post-bump);
3. the floor constant's own self-check — the register's floor
   parses as (6, 0, 11).
"""

from __future__ import annotations

import re
from pathlib import Path

import django
from django.test import SimpleTestCase

PYPROJECT = Path(__file__).resolve().parents[2] / "pyproject.toml"

# The seven-CVE register's floor — the patch release that fixes all
# seven rows (every advisory's fix_versions includes it).
DJANGO_CVE_FLOOR = (6, 0, 11)


def _installed_version() -> tuple[int, int, int]:
    version = django.get_version()
    match = re.match(r"^(\d+)\.(\d+)\.(\d+)", version)
    if match is None:  # pragma: no cover — the guard for a non-semver dev build
        raise AssertionError(f"unparseable Django version: {version!r}")
    first, second, third = (int(part) for part in match.groups())
    return (first, second, third)


def _manifest_pin() -> tuple[str, str]:
    """The pyproject's django row — (the pinned version, the raw line)."""
    text = PYPROJECT.read_text(encoding="utf-8")
    match = re.search(r'"django==([0-9][^"]*)"', text)
    if match is None:
        raise AssertionError("the pyproject carries no exact django pin")
    return match.group(1), match.group(0)


class TestDependencySecurityFloorP212(SimpleTestCase):
    def test_the_installed_django_meets_the_cve_floor(self) -> None:
        installed = _installed_version()
        self.assertGreaterEqual(
            installed,
            DJANGO_CVE_FLOOR,
            "the installed Django is below the seven-CVE floor "
            f"{DJANGO_CVE_FLOOR} — the P212 register (see the module "
            "docstring): the pip-audit posture check found "
            "CVE-2026-132092 / -132809 / -115868 / -127929 / "
            "-119642 / -124827 / -125673 all fixed in 6.0.11",
        )

    def test_the_manifest_pins_the_installed_django(self) -> None:
        pinned, raw = _manifest_pin()
        installed = _installed_version()
        pinned_parts = tuple(int(p) for p in pinned.split(".")[:3])
        self.assertEqual(
            pinned_parts,
            installed[:3],
            f"the pyproject pin {raw} contradicts the installed "
            f"{django.get_version()} — the manifest↔venv drift class "
            "(the P9/S-4 root-stub's own lesson: one manifest, and "
            "the venv agrees with it)",
        )

    def test_the_floor_constant_parses(self) -> None:
        self.assertEqual(DJANGO_CVE_FLOOR, (6, 0, 11))
