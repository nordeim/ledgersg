"""P226 (LSG10-L05, the 2026-12-16 report 2) — the router boot
honesty gate: a broken module import must fail the boot loudly, and
the mounted route surface must be pinned by a census.

The finding (report 2, verified at source): ``config/urls.py`` wraps
each app include in ``with suppress(ImportError)`` — an import error
inside ``apps.gst`` or ``apps.invoicing`` removes the WHOLE module's
API while ``/health/`` stays green: a silent partial outage the
operator cannot see. The audit's remedy: "log at ERROR and fail boot
outside tests; add a route-census smoke test."

The fix: the eight suppress blocks become one seam —
``_include_org_module`` logs every ImportError at ERROR (with the
module + the exception) and RE-RAISES outside the tolerant profile
(``URLCONF_TOLERANT_IMPORTS``, True only in ``config.settings.testing``
— the suite's own module-swapping patterns keep working); the mounted
prefixes are pinned by the census rows.

The rows: the route census (every module prefix mounted — RED via the
census seam if a module silently vanished) · the re-raise contract
(a suppressed import in a NON-tolerant profile raises) · the tolerant
profile keeps the suite's own shape.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from django.test import override_settings
from django.urls import get_resolver

if TYPE_CHECKING:
    from django.urls.resolvers import URLResolver

pytestmark = pytest.mark.django_db

# the org-scoped module prefixes the router must mount (the eight
# blocks' own contract — the census the audit asked for)
_EXPECTED_ORG_PREFIXES = {
    "accounts/",  # apps.coa
    "journal-entries/",  # apps.journal
    "peppol/",  # apps.peppol
    "reports/",  # apps.reporting
    "gst/",  # apps.gst
    "invoicing/",  # apps.invoicing
    "banking/",  # apps.banking
}


# P235: the typed shape (the tests-tree mypy slice)
def _org_prefixes(resolver: URLResolver) -> set[str]:
    """Walk the /api/v1/{org_id}/ resolver's children and collect the
    literal prefixes mounted under it."""
    prefixes: set[str] = set()
    for pattern in resolver.url_patterns:
        # the org-scoped mount lives under the {org_id} converter
        pattern_str = str(pattern.pattern)
        if "<uuid:org_id>" in pattern_str or "org_id" in pattern_str:
            for child in getattr(pattern, "url_patterns", []):
                child_str = str(child.pattern)
                if child_str and not child_str.startswith("<"):
                    prefixes.add(child_str.rstrip("/$") + "/")
    return prefixes


class TestRouterBootHonestyP226:
    def test_the_route_census(self) -> None:
        """Every module prefix is mounted: a silently-dropped module
        (the suppress-block outage) fails the census."""
        resolver = get_resolver()
        found = _org_prefixes(resolver)
        missing = _EXPECTED_ORG_PREFIXES - found
        assert not missing, (
            f"org-scoped module prefixes not mounted (a module import "
            f"was silently suppressed?): {sorted(missing)}"
        )

    def test_a_broken_import_fails_the_boot_outside_tests(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The re-raise contract: in a NON-tolerant profile (the
        production/development posture), an ImportError inside a
        module include propagates — the boot fails loudly instead of
        serving a partial API behind a green health check."""
        import logging

        from config import urls as config_urls

        # a resolver-level seam: force the include of a module that
        # does not exist; the non-tolerant profile must raise
        with override_settings(URLCONF_TOLERANT_IMPORTS=False):
            logger = logging.getLogger("ledgersg")
            events: list[str] = []
            handler = logging.Handler()
            monkeypatch.setattr(
                handler, "emit", lambda record: events.append(record.getMessage())
            )
            logger.addHandler(handler)
            try:
                with pytest.raises(ImportError):
                    config_urls._include_org_module(
                        "does-not-exist/", "apps.definitely_not_a_module.urls"
                    )
                assert events, (
                    "the broken include must LOG at ERROR (the operator-"
                    "visible signal the suppress block never emitted)"
                )
            finally:
                logger.removeHandler(handler)

    def test_the_tolerant_profile_keeps_the_suite_shape(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """In the tolerant profile (``config.settings.testing``), the
        broken include logs at ERROR but does NOT raise — the suite's
        own module-swapping patterns keep working."""
        import logging

        from config import urls as config_urls

        with override_settings(URLCONF_TOLERANT_IMPORTS=True):
            logger = logging.getLogger("ledgersg")
            events: list[str] = []
            handler = logging.Handler()
            monkeypatch.setattr(
                handler, "emit", lambda record: events.append(record.getMessage())
            )
            logger.addHandler(handler)
            try:
                # must NOT raise
                config_urls._include_org_module(
                    "does-not-exist/", "apps.definitely_not_a_module.urls"
                )
                assert events, "the tolerant path still logs at ERROR"
            finally:
                logger.removeHandler(handler)
