"""
Custom PostgreSQL database backend for LedgerSG.

Configures search_path for multi-schema architecture.
"""

from typing import Any

from django.db.backends.postgresql import base


class DatabaseWrapper(base.DatabaseWrapper):
    """PostgreSQL backend with schema configuration."""

    def get_connection_params(self) -> dict[str, Any]:
        """Get connection parameters with schema configuration."""
        conn_params = super().get_connection_params()
        conn_params.setdefault("options", "")

        # Set search path for multi-schema architecture
        search_path_option = "-c search_path=core,coa,gst,journal,invoicing,banking,audit,public"
        if conn_params["options"]:
            conn_params["options"] += f" {search_path_option}"
        else:
            conn_params["options"] = search_path_option

        # Add timeout and application name
        conn_params["options"] += " -c statement_timeout=30000"
        conn_params["options"] += " -c application_name=ledgersg_api"

        return conn_params

    def get_new_connection(self, conn_params: dict[str, Any]) -> Any:
        """Create a new connection. No DDL, ever.

        P264/F-2 (the PR-2/PR-3 validated row + N-11): schema creation
        is a deploy-time concern (the SQL-First rung ladder), never a
        request-time fallback. The pre-P264 blanket except reinterpreted
        credential, network and connection-limit failures as "missing
        schemas" and retried them with CREATE SCHEMA plus
        GRANT USAGE ... TO PUBLIC — widening schema usage to every role
        in the cluster and masking the real failure class.

        The stated premise was never a real PostgreSQL behaviour either:
        a search_path naming absent schemas is silently ignored at
        connect, so "connection fails due to missing schemas" cannot
        occur. A deployment whose database genuinely lacks a domain
        schema now fails CLOSED at boot instead (ledgersg.E101, the
        production checks block) — never a silently-recreated empty
        schema at request time.
        """
        return super().get_new_connection(conn_params)
