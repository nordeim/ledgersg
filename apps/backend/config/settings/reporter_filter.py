"""P347 (12-31_2 C-01b's code-level half): the masked exception reporter.

Django's default ``SafeExceptionReporterFilter`` hides only the
API/AUTH/TOKEN/KEY/SECRET/PASS/SIGNATURE/HTTP_COOKIE settings classes,
so a DEBUG technical-500 settings frame rendered the Celery/Redis
wiring — ``CELERY_BROKER_URL``, ``CELERY_RESULT_BACKEND`` and the
``CACHES`` ``LOCATION`` — verbatim, including an embedded Redis
password. ``MaskingReporterFilter`` extends the hidden class with the
URL-bearing credential keys this stack actually carries; over-masking
is the fail-closed direction (a debug frame may hide a harmless
``STATIC_URL``; it may never leak a credential URL).

Wired as ``DEFAULT_EXCEPTION_REPORTER_FILTER`` in ``base.py`` — every
settings tier inherits it. The mirror-posture half of the finding
(DEBUG on, dev secrets on the demo deployment) stays excluded by the
owner's standing instruction.
"""

from __future__ import annotations

import re

from django.views.debug import SafeExceptionReporterFilter


class MaskingReporterFilter(SafeExceptionReporterFilter):
    """The default filter plus the Redis/Celery/DSN credential keys.

    The base class's own pattern (Django 6.0: ``API|AUTH|TOKEN|KEY|
    SECRET|PASS|SIGNATURE|HTTP_COOKIE``) is re-declared here rather than
    concatenated off the lazy-compiled proxy, so the masked class set is
    readable in one place; every added token only masks MORE.
    """

    hidden_settings = re.compile(
        r"API|AUTH|TOKEN|KEY|SECRET|PASS|SIGNATURE|HTTP_COOKIE|CSRF"
        r"|REDIS|CELERY|DSN|AMQP|BROKER|LOCATION|_URL",
        re.IGNORECASE,
    )
