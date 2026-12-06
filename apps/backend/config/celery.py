"""
Celery configuration for LedgerSG API.

Auto-discovers tasks from all apps/ modules.
"""

import logging
import os

from celery import Celery, Task
from celery.signals import setup_logging

# Set the default Django settings module
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production")

# Create Celery app
app = Celery("ledgersg")

# Configure from Django settings
app.config_from_object("django.conf:settings", namespace="CELERY")

# Auto-discover tasks from installed apps
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self: Task) -> None:
    """Debug task to verify Celery is working."""
    # P107 (audit 2's M-01): the debug print became a logger call —
    # the tree keeps zero print() in production code.
    logging.getLogger(__name__).debug("Request: %r", self.request)


@setup_logging.connect
def config_loggers(*args: object, **kwargs: object) -> None:
    """Configure logging for Celery workers."""
    from logging.config import dictConfig

    from django.conf import settings

    dictConfig(settings.LOGGING)
