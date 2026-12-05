"""Django app configuration for common module.

P71: the scaffold-era schema-creation signal handler + its wiring are
deleted — dead wiring under the SQL-First posture (migrations are never
run; the schema is the shipped ``database_schema.sql``, loaded via psql
per docs/DEPLOYMENT.md §4; pytest runs under ``--no-migrations``). The
handler never fired under any documented flow, and its SQL carried
``GRANT USAGE ... TO PUBLIC`` grants the RLS design never makes. Pinned
by the standing gate ``tests/security/test_no_dead_migrations_p71.py``.
"""

from django.apps import AppConfig


class CommonConfig(AppConfig):
    """Configuration for common Django app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "common"
    verbose_name = "Common"
