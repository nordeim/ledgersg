"""P72/SEC — the no-dead-dependencies standing gate (the manifest surface).

The P72 finding (proven live by the session's own reference sweep): THREE
production pins in ``[project.dependencies]`` carry zero references
anywhere in the tracked tree — no import in ``apps/ common/ config/``, no
string reference in the settings, nothing in the tests. A pin that
presents to have a purpose and has none is dead weight in the shipped
production image — the same class the P68 sprint closed when it retired
the never-imported money-library pin (one dependency then; three now,
one of them carrying a live advisory in the proprietary safety DB that
the CI's own security-scan job gated on).

(The register's exact items are listed — by name, with line evidence —
in ``docs/REMEDIATION_PLAN_2026-12-01_P72.md`` §1 and the P72 report;
deliberately NOT repeated here: the gate's own corpus is adjacent to the
reference walk, so naming a REAL dead item in this file's prose or
fixtures would invite the self-contamination the P68/P69/P70/P71 gates
encoded against — synthetic names only in the fixtures below.)

The walk: parse ``[project.dependencies]`` from ``pyproject.toml``
(``tomllib`` — stdlib, no Django bootstrap: the pure file-walk idiom of
the P68–P71 gates); each distribution maps to reference tokens via the
convention map (the distribution-name -> import-module translation the
Python ecosystem forces on every auditor: a ``django-*`` distribution
imports as ``django_*``, the ``rest framework`` as ``rest_framework``…);
a pin is ALIVE when any of its tokens appears either

1. as an import in the shipped code tree (``apps/ common/ config/`` —
   ``import <token>`` / ``from <token> import …``), or
2. as a string reference inside ``config/settings/*.py`` (the Django
   convention: apps, middleware, filter backends and cache/DB/queue
   endpoints are referenced by dotted-path strings and URL values, not
   imports).

The convention map also carries the two DOCUMENTED non-import
exceptions: the DB driver (imported by Django's own postgresql base,
which our custom ``common.db.backend`` subclasses — our reference is the
ENGINE string in the settings) and the production WSGI server (invoked
by the documented deployment — DEPLOYMENT §8 — never imported by the
app). A distribution absent from the map is FLAGGED as unmapped: a new
dependency must join the map together with a verified reference, or the
gate refuses it.

The dev group is NOT walked: its tools are invoked (pytest, ruff,
mypy…), not imported — the shipped image is the audit surface.

The walk is deliberately CONSERVATIVE (an import OR a settings string
marks a pin alive; only a zero-on-both pin is flagged — the gate can
never false-flag a live dependency; a masked violation is a false
negative, not a false positive).

RED on the base tree: the register. GREEN: 0.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[2]
PYPROJECT = BACKEND_ROOT / "pyproject.toml"

# The search scopes: the SHIPPED code tree (import-form references) and
# the settings files (the Django string-reference convention).
CODE_DIRS = [BACKEND_ROOT / "apps", BACKEND_ROOT / "common", BACKEND_ROOT / "config"]
SETTINGS_DIR = BACKEND_ROOT / "config" / "settings"

# The convention map: distribution -> the tokens that evidence a live
# reference. The dotted tokens are searched as exact substrings in the
# settings; identifier tokens additionally match import statements.
CONVENTION_TOKENS: dict[str, tuple[str, ...]] = {
    # framework
    "django": ("django",),
    "djangorestframework": ("rest_framework",),
    "djangorestframework-simplejwt": ("rest_framework_simplejwt",),
    "django-cors-headers": ("corsheaders",),
    "django-filter": ("django_filters",),
    "django-csp": ("csp",),
    # the DB driver: imported by Django's own postgresql base (subclassed
    # by our common/db/backend) — the settings ENGINE string is our ref
    "psycopg": ("common.db.backend",),
    # async / queue
    "celery": ("celery",),
    "django-celery-beat": ("django_celery_beat",),
    # P97/A15: the AP-secret envelope — common/ap_crypto.py imports
    # cryptography.fernet (verified; the sealed AP credential seam).
    "cryptography": ("cryptography",),
    # P136/H-02: the TOTP (RFC-6238) second factor — the mfa_service's
    # pyotp imports (the maintained library; verified at the seam).
    "pyotp": ("pyotp",),
    # P139/H-02: the WebAuthn/passkey second factor — the
    # webauthn_service's webauthn imports (the maintained library;
    # verified at the seam, both ceremonies probe-verified live).
    "webauthn": ("webauthn",),
    "redis": ("redis",),
    "django-ratelimit": ("django_ratelimit",),
    # serialization / validation / PDF / XML
    "pydantic": ("pydantic",),
    "weasyprint": ("weasyprint",),
    "lxml": ("lxml",),
    # utilities
    "python-decouple": ("decouple",),
    "whitenoise": ("whitenoise",),
    "structlog": ("structlog",),
    "sentry-sdk": ("sentry_sdk",),
    "argon2-cffi": ("argon2",),
    "requests": ("requests",),
}

# The documented non-import exceptions (a reference exists OUTSIDE the
# code tree — the deployment flow itself):
#   gunicorn — the production WSGI server, invoked by the documented
#   deployment (DEPLOYMENT.md §8) — never imported by the app.
DEPLOYMENT_TOOLS = ("gunicorn",)

# The distribution-name grammar: name, optional extras, then the
# specifier. Captures the name of a PEP 508 requirement line.
_REQUIREMENT_NAME = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)")


def _parse_name(requirement: str) -> str:
    """The distribution name of a PEP 508 requirement line."""
    match = _REQUIREMENT_NAME.match(requirement.strip())
    if match is None:
        return ""
    name = match.group(1)
    # trailing dashes/dots cannot end a distribution name
    return name.rstrip("-.")


def _py_sources(roots: list[Path]) -> list[Path]:
    """Every .py file under the search roots (sorted for determinism)."""
    out: list[Path] = []
    for root in roots:
        if root.is_dir():
            out.extend(sorted(root.rglob("*.py")))
    return out


def _token_referenced(
    token: str,
    code_sources: list[tuple[Path, str]],
    settings_text: str,
) -> bool:
    """A token is referenced when an import names it in the code tree,
    or it appears as a string reference inside the settings files."""
    pattern = re.compile(r"^\s*(?:from|import)\s+" + re.escape(token) + r"\b", re.MULTILINE)
    for _path, source in code_sources:
        if pattern.search(source):
            return True
    return token in settings_text


def _dead_dependencies(
    pyproject: Path = PYPROJECT,
    code_dirs: list[Path] | None = None,
    settings_dir: Path | None = None,
) -> list[str]:
    """The production pins with zero references in the shipped tree.

    An unmapped distribution is flagged with a distinct prefix so a new
    dependency cannot slip past the gate unverified.
    """
    code_dirs = code_dirs if code_dirs is not None else CODE_DIRS
    settings_dir = settings_dir if settings_dir is not None else SETTINGS_DIR
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    requirements: list[str] = data.get("project", {}).get("dependencies", [])
    code_sources = [
        (p, p.read_text(encoding="utf-8", errors="replace")) for p in _py_sources(code_dirs)
    ]
    settings_text = ""
    if settings_dir.is_dir():
        for f in sorted(settings_dir.rglob("*.py")):
            settings_text += f.read_text(encoding="utf-8", errors="replace")
    dead: list[str] = []
    for requirement in requirements:
        dist = _parse_name(requirement)
        if not dist:
            dead.append(f"unparsable:{requirement}")
            continue
        if dist in DEPLOYMENT_TOOLS:
            continue
        tokens = CONVENTION_TOKENS.get(dist)
        if tokens is None:
            dead.append(f"unmapped:{dist}")
            continue
        if not any(_token_referenced(t, code_sources, settings_text) for t in tokens):
            dead.append(dist)
    return sorted(dead)


def test_no_dead_production_dependencies() -> None:
    """No production dependency may be zero-referenced in the shipped
    tree — a pin with no import and no settings reference is dead weight
    in the production image (the P72 register's own class)."""
    offenders = _dead_dependencies()
    assert not offenders, (
        "Production dependencies with zero references found (no import in "
        "apps/common/config, no string reference in the settings — dead "
        "weight in the shipped image; the P72 register's class; the "
        f"disposition is Delete): {offenders}. An `unmapped:` entry is a "
        "NEW dependency: add it to the convention map together with a "
        "verified reference before it can ship."
    )


@pytest.mark.parametrize(
    "requirement,expected",
    [
        # the plain exact-pin form
        ("SYNTH-PKG==1.0.0", "SYNTH-PKG"),
        # extras are not part of the name
        ("SYNTH-PKG[extra]==2.0", "SYNTH-PKG"),
        # range specifiers
        ("SYNTH-PKG>=2.32,<3", "SYNTH-PKG"),
        # underscored and dotted names survive
        ("synth_pkg.x==1.2", "synth_pkg.x"),
        # unparsable garbage is flagged as such
        ("", ""),
    ],
)
def test_the_requirement_name_parse(requirement: str, expected: str) -> None:
    assert _parse_name(requirement) == expected


def test_the_walk_flags_only_zero_reference_pins(tmp_path: Path) -> None:
    """The reference walk on a synthetic manifest: a pin whose token is
    imported is alive; a pin whose token appears only in the settings
    strings is alive; a pin with neither is flagged. Synthetic names
    ONLY (the self-contamination lesson)."""
    code = tmp_path / "apps" / "mod"
    code.mkdir(parents=True)
    (code / "alive.py").write_text("import synth_imported\n", encoding="utf-8")
    (code / "dead.py").write_text("print('no imports here')\n", encoding="utf-8")
    settings = tmp_path / "config" / "settings"
    settings.mkdir(parents=True)
    (settings / "base.py").write_text(
        'MIDDLEWARE = ["synth_stringref.middleware.M"]\n', encoding="utf-8"
    )
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        "[project]\ndependencies = [\n"
        '  "synth-imported==1.0",\n'
        '  "synth-stringref==1.0",\n'
        '  "synth-dead==1.0",\n'
        "]\n",
        encoding="utf-8",
    )
    token_map_backup = dict(CONVENTION_TOKENS)
    CONVENTION_TOKENS.update(
        {
            "synth-imported": ("synth_imported",),
            "synth-stringref": ("synth_stringref",),
            "synth-dead": ("synth_dead",),
        }
    )
    try:
        dead = _dead_dependencies(
            pyproject,
            [tmp_path / "apps"],
            settings,
        )
    finally:
        CONVENTION_TOKENS.clear()
        CONVENTION_TOKENS.update(token_map_backup)
    assert dead == ["synth-dead"]


def test_the_walk_flags_unmapped_distributions(tmp_path: Path) -> None:
    """A distribution absent from the convention map is flagged as
    unmapped — a new dependency must join the map with a verified
    reference (synthetic name only)."""
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        '[project]\ndependencies = ["synth_unmapped_pkg==1.0"]\n',
        encoding="utf-8",
    )
    dead = _dead_dependencies(pyproject, [tmp_path], tmp_path)
    assert dead == ["unmapped:synth_unmapped_pkg"]


def test_the_deployment_tool_allowlist(tmp_path: Path) -> None:
    """The documented deployment tool is not flagged — the production
    WSGI server is invoked by the deployment flow, never imported
    (synthetic manifest; the real allowlist is the single documented
    entry)."""
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text('[project]\ndependencies = ["gunicorn==1.0"]\n', encoding="utf-8")
    dead = _dead_dependencies(pyproject, [tmp_path], tmp_path)
    assert dead == []
