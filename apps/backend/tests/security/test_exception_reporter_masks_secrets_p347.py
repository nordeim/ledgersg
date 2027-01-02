"""P347 (12-31_2 C-01b's code-level half): the DEBUG technical-500
settings frame masks the Redis/Celery URLs.

Django's default ``SafeExceptionReporterFilter`` masks only the
API/AUTH/TOKEN/KEY/SECRET/PASS/SIGNATURE/HTTP_COOKIE key classes, so
``CELERY_BROKER_URL``, ``CELERY_RESULT_BACKEND`` and the ``CACHES``
``LOCATION`` (``base.py:431-432,605``) rendered VERBATIM in a DEBUG
exception report's settings frame — including an embedded Redis
password (the mirror's own ``z-dev-sandbox.env`` carries one). The
mirror-posture half of the finding stays excluded by instruction; the
reporter-filter half is code-level hardening this wave owns.
``MaskingReporterFilter`` extends the hidden-settings class — REDIS,
CELERY, DSN, AMQP, BROKER, LOCATION, ``_URL`` and CSRF join the masked
keys; over-masking is the fail-closed direction (a debug frame may hide
a harmless ``STATIC_URL``; it may never leak a credential URL).
"""

from __future__ import annotations

import importlib
from typing import TYPE_CHECKING, Any

from django.conf import settings
from django.test import SimpleTestCase

if TYPE_CHECKING:
    from django.views.debug import SafeExceptionReporterFilter


def _masking_filter() -> type[SafeExceptionReporterFilter]:
    """Resolve the filter class at CALL time.

    tests/security/test_csp_enforced_p97.py legitimately purges every
    config.settings* module from sys.modules (its boot-gate mechanism)
    and runs before this file alphabetically; a module-level import
    would bind the evicted class object and the identity row would fail
    on a stale binding. Both sides of the identity assertion resolve
    fresh here.
    """
    from config.settings.reporter_filter import MaskingReporterFilter

    return MaskingReporterFilter


class TestExceptionReporterMasksSecretsP347(SimpleTestCase):
    def test_the_filter_is_the_configured_default(self) -> None:
        path = settings.DEFAULT_EXCEPTION_REPORTER_FILTER
        assert path.endswith("MaskingReporterFilter"), path
        module_name, class_name = path.rsplit(".", 1)
        resolved: Any = getattr(importlib.import_module(module_name), class_name)
        assert resolved is _masking_filter()

    def test_the_redis_and_celery_urls_mask_with_their_passwords(self) -> None:
        reporter = _masking_filter()()
        substitute = reporter.cleansed_substitute
        assert (
            reporter.cleanse_setting("CELERY_BROKER_URL", "redis://:hunter2@redis:6379/0")
            == substitute
        )
        assert (
            reporter.cleanse_setting("CELERY_RESULT_BACKEND", "redis://:pw@redis:6379/0")
            == substitute
        )

    def test_the_cache_location_masks_inside_the_dict_walk(self) -> None:
        reporter = _masking_filter()()
        caches = {"default": {"LOCATION": "redis://:pw@redis:6379/1"}}
        cleansed = reporter.cleanse_setting("CACHES", caches)
        assert isinstance(cleansed, dict)
        inner = cleansed["default"]
        assert isinstance(inner, dict)
        assert inner["LOCATION"] == reporter.cleansed_substitute

    def test_harmless_settings_stay_visible(self) -> None:
        reporter = _masking_filter()()
        assert reporter.cleanse_setting("DEBUG", True) is True
        assert reporter.cleanse_setting("TIME_ZONE", "Asia/Singapore") == "Asia/Singapore"
