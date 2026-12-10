"""P112 probe: which except site answers a blacklisted token?"""
import os

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.testing')
django.setup()

from django.test.utils import setup_test_environment

setup_test_environment()
from django.test.runner import DiscoverRunner

r = DiscoverRunner(verbosity=0, interactive=False)
old = r.setup_databases()

from apps.core.models import AppUser
from apps.core.services.auth_service import refresh_access_token
from common.exceptions import ValidationError
from rest_framework_simplejwt.tokens import RefreshToken

u = AppUser.objects.create(email='probe@example.com', password='x', is_active=True)
refresh = RefreshToken.for_user(u)
refresh.blacklist()
try:
    refresh_access_token(str(refresh))
except ValidationError as e:
    print('message:', str(e))
    print('cause type:', type(e.__cause__).__name__ if e.__cause__ else None)

r.teardown_databases(old)
# NOTE: the scratch DB the DiscoverRunner creates is empty (the SQL-First
# schema is not loaded there) — the probe below re-runs under pytest
# instead (the repo's own fixtures load the schema).
