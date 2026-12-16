"""P227 / Leg A — the router core-seam gate (V5, this session's own
find): the CORE org-scoped include must fail the boot as loudly as
the seven module includes — the residual silent-swallow seam of the
P226 router-boot-honesty row (LSG10-L05).

The finding (confirmed at source): ``config/urls.py``'s core block
imported ``org_scoped_urlpatterns`` from ``apps.core.urls`` under a
bare ``except ImportError: logger.exception(...)`` — no re-raise, no
tolerant-profile check — and the P226 route census skipped the core
``""`` prefix. A refactor that loses the name unmounts the whole
core org-scoped API (org-detail/settings/policies/members/pdpa/
audit-log/fiscal) while ``/health/`` stays green: the exact
silent-partial-outage class the P226 row claimed eliminated.

The fix: the core include rides the same ``_include_org_module``
semantics (ERROR log + re-raise outside tests; tolerant + ERROR log
inside ``URLCONF_TOLERANT_IMPORTS``) and the census pins the core
prefix alongside the seven module prefixes.
"""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.django_db

# the core org-scoped surface the census pins (a representative
# resident of apps.core.urls' org_scoped_urlpatterns — the prefix
# mounts at "" so the route names ARE the pin)
_CORE_ORG_ROUTE_NAMES = (
    "org-detail",
    "org-settings",
    "org-policy-list",
    "org-members",
    "org-audit-log",
    "org-fiscal-years",
)


def _named_routes() -> set[str]:
    """Every named route across the resolver tree."""
    from django.urls import URLPattern, URLResolver, get_resolver

    named: set[str] = set()

    # P235: the typed shape (the tests-tree mypy slice — the p207
    # resolver-walk idiom)
    def walk(patterns: list[URLPattern | URLResolver]) -> None:
        for pattern in patterns:
            if hasattr(pattern, "url_patterns"):
                walk(pattern.url_patterns)
            elif getattr(pattern, "name", None):
                # the hasattr guard above narrowed pattern to
                # URLPattern; the truthy elif guarantees the str arm
                assert pattern.name is not None
                named.add(pattern.name)

    walk(get_resolver().url_patterns)
    return named


class TestRouterCoreSeamP227:
    """V5: the core include is loud on failure and pinned by the
    census."""

    def test_the_core_org_scoped_routes_are_mounted(self) -> None:
        """The census row the P226 gate skipped: the core ``""``
        prefix's own routes resolve (an unmounted core surface fails
        here, not just in an integration test)."""
        named = _named_routes()
        missing = [name for name in _CORE_ORG_ROUTE_NAMES if name not in named]
        assert not missing, (
            f"the core org-scoped routes are not mounted: {missing} — "
            "the core include's ImportError is being swallowed (the "
            "V5 residual seam)"
        )

    def test_the_core_include_uses_the_loud_seam(self) -> None:
        """The source pin: the core block rides the loud/tolerant seam
        — the same URLCONF_TOLERANT_IMPORTS semantics as the module
        includes (ERROR log + re-raise outside tests), never a bare
        swallowed ``except ImportError``."""
        from pathlib import Path

        urls_py = Path(__file__).resolve().parents[2] / "config" / "urls.py"
        text = urls_py.read_text(encoding="utf-8")
        # the pre-P227 core swallow block is gone (the old shape's
        # from-import + append under a bare except)
        assert "core_org_urls\n\n    # Include core org-scoped" not in text, (
            "the pre-P227 core from-import block must be gone"
        )
        # the core loader carries the tolerant-profile seam + the
        # re-raise (the loud semantics — one shared contract)
        core_block = text.split("_load_core_org_patterns")[1]
        assert "URLCONF_TOLERANT_IMPORTS" in core_block, (
            "the core include must ride the URLCONF_TOLERANT_IMPORTS "
            "seam — the shared loud/tolerant semantics (V5)"
        )
        assert "raise" in core_block, (
            "outside the tolerant profile the core include failure "
            "must re-raise (a loud boot, never a silent partial API)"
        )

    def test_the_tolerant_profile_still_boots_the_test_resolver(self) -> None:
        """The control: under the testing profile the resolver builds
        (this suite runs with URLCONF_TOLERANT_IMPORTS) and the core
        routes still mount — the tolerant arm skips only a BROKEN
        module, never a healthy one."""
        from django.conf import settings

        assert getattr(settings, "URLCONF_TOLERANT_IMPORTS", False), (
            "the test settings carry the tolerant profile (the P226 "
            "shape)"
        )
        assert "org-detail" in _named_routes()
