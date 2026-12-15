"""P226 (LSG9-L01 + LSG10-L01, the 2026-12-16 reports 1+2) — the
SECURITY DEFINER EXECUTE hygiene census: no definer function in the
domain schemas may carry PUBLIC EXECUTE.

The finding (report 2 verified it on a fresh v1.2.69 load; this
session re-verified it live on both databases): 7 of the 8 SECURITY
DEFINER functions retained PUBLIC EXECUTE — only the P220 pair
(``core.resolve_enforced_mfa_bindings``) was narrowed. A definer
function is an implicit privilege escalation surface: any role on the
cluster could invoke it and run its body AS the owner. The P220
remedy, applied to the remaining seven (schema rung v1.2.69):

* ``audit.append_event`` + ``audit.log_change`` (the §19 audit writer
  family — trigger-invoked, owner-privileged; the app role's explicit
  grant rides the §15 blanket function grant),
* ``core.claim_webauthn_credential``,
* ``core.list_organisation_ids``,
* ``core.list_overdue_breach_org_ids``,
* ``core.purge_expired_pdpa_tokens``,
* ``gst.list_inflight_transmission_pairs``.

The rows: (1) the census — every definer in the domain schemas must
answer ``has_function_privilege('public', …) = false``; (2) the serving
grant — ``ledgersg_app`` retains EXECUTE on the set the runtime calls
(the blanket §15 grant + the explicit per-function grants); (3) the
P220 resolver pair stays narrowed (the regression guard).
"""

from __future__ import annotations

import pytest
from django.db import connection

pytestmark = pytest.mark.django_db

_DOMAIN_SCHEMAS = ("core", "coa", "gst", "journal", "invoicing", "banking", "audit")


def _definer_rows() -> list[tuple[str, bool, bool]]:
    """(qualified name, public_exec, app_exec) for every SECURITY
    DEFINER function in the domain schemas."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT n.nspname || '.' || p.proname,
                   has_function_privilege('public', p.oid, 'EXECUTE'),
                   has_function_privilege('ledgersg_app', p.oid, 'EXECUTE')
            FROM pg_proc p
            JOIN pg_namespace n ON n.oid = p.pronamespace
            WHERE p.prosecdef
              AND n.nspname = ANY(%s)
            ORDER BY 1
            """,
            [list(_DOMAIN_SCHEMAS)],
        )
        return [(r[0], r[1], r[2]) for r in cursor.fetchall()]


class TestDefinerPrivilegesP226:
    def test_no_definer_carries_public_execute(self) -> None:
        """The census: PUBLIC EXECUTE on a SECURITY DEFINER function is
        the escalation surface the P220 rung closed for the resolver —
        the P226 rung closes it for every definer in the domain
        schemas. (RED on the unfixed tree: 7 rows answer true.)"""
        rows = _definer_rows()
        assert rows, "the schema must carry the definer family"
        offenders = [name for name, public_exec, _ in rows if public_exec]
        assert not offenders, (
            "SECURITY DEFINER functions carrying PUBLIC EXECUTE: "
            + ", ".join(offenders)
        )

    def test_the_serving_role_retains_execute(self) -> None:
        """``ledgersg_app`` keeps EXECUTE on the definer set the
        runtime invokes (the audit writer via triggers + the §19/§15
        seams) — the revoke narrows PUBLIC, never the serving grant."""
        rows = _definer_rows()
        by_name = {name: app_exec for name, _, app_exec in rows}
        # the serving set the runtime calls today (the §19 audit
        # writer pair + the §15 seams the services consult)
        serving = [
            "audit.append_event",
            "audit.log_change",
            "core.claim_webauthn_credential",
            "core.list_organisation_ids",
            "core.list_overdue_breach_org_ids",
            "core.purge_expired_pdpa_tokens",
            "core.resolve_enforced_mfa_bindings",
            "gst.list_inflight_transmission_pairs",
        ]
        for fn in serving:
            assert by_name.get(fn) is True, (
                f"{fn} must retain EXECUTE for ledgersg_app"
            )

    def test_the_p220_resolver_pair_stays_narrowed(self) -> None:
        """The regression guard: the P220 pair itself must stay
        PUBLIC-revoked (the fix must not regress its own precedent)."""
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT has_function_privilege(
                           'public', 'core.resolve_enforced_mfa_bindings(UUID)'::regprocedure::oid,
                           'EXECUTE')
                """
            )
            assert cursor.fetchone()[0] is False
