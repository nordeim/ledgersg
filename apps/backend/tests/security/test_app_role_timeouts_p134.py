"""P134 — the app-role DB timeouts (audit 1's F-05, the executable half).

The 2026-12-07 independent audit (finding F-05, Medium): "One DB
transaction spans the entire org-scoped request … Slow external calls
hold locks and connections; a handful of slow PDF/AP requests can
exhaust the pool and stall unrelated tenants. This is also a
lock-duration risk for ``select_for_update`` paths … Fix: Keep the
middleware, but move non-DB I/O … Set ``statement_timeout`` /
``idle_in_transaction_session_timeout`` on the app role. Add a
query/time budget test for the PDF route."

P134's re-validation census: the SMTP half is already Celery-deferred
(``send_invoice_email_task`` via ``queue_task``), the Peppol AP half
likewise (``transmit_peppol_invoice_task``), and ``queue_task`` itself
defers non-eager via ``transaction.on_commit`` — the I/O deferral
groundwork landed with P7/P18. The remaining executable half — the
DB-level bound the audit names — is this rung (schema v1.2.30):

- ``ALTER ROLE ledgersg_app SET statement_timeout = '30s'`` — any
  single OLTP statement that exceeds 30s is a pathological query (the
  heaviest live shape — the F5 compute at dev-catalogue scale —
  completes in well under a second); the guard is a failure bound,
  not a latency target.
- ``ALTER ROLE ledgersg_app SET idle_in_transaction_session_timeout
  = '60s'`` — the C-03 request-spanning transaction (kept by the
  audit's own fix: SET LOCAL is transaction-scoped) held across a
  hung render or an abandoned connection is bounded; an honest PDF
  render completes in ~1-3s in dev.

The rung is role-level only: NO table DDL, NO policy change (35 domain
objects / 117 policies unchanged). The dev backend connects as
``ledgersg`` (superuser) — the rung does not touch the dev server or
the pytest suite's own connection; the rls_smoke stack (ledgersg_app)
and the Docker app container carry fast queries only — the generous
bounds never bite the honest path (re-proven live by rls_smoke 13/13
post-rung).

The PDF-route time budget test (the audit's third named half) rides
``tests/performance/test_pdf_route_time_budget_p134.py``.
"""

import re
from pathlib import Path

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCHEMA = BACKEND_ROOT / "database_schema.sql"


# ---------------------------------------------------------------------------
# 1. the LIVE database — the role carries both guards (the rung's
#    ground truth; the dev-parity connection convention from the RLS suite)
# ---------------------------------------------------------------------------
@pytest.mark.django_db
def test_the_live_role_carries_both_timeouts() -> None:
    """RED for P134: ``pg_roles.rolconfig`` for ledgersg_app must carry
    both named guards — the pre-rung role answers an empty rolconfig."""
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT rolconfig FROM pg_roles WHERE rolname = 'ledgersg_app'"
        )
        row = cursor.fetchone()
    assert row is not None, "ledgersg_app must exist in the live database"
    config = row[0] or []
    # pg_catalog unquotes the GUC values: {statement_timeout=30s,...}
    as_text = " ".join(str(item) for item in config)
    assert "statement_timeout=30s" in as_text, (
        f"ledgersg_app must carry statement_timeout=30s (the audit's named "
        f"guard); rolconfig is {config!r}"
    )
    assert "idle_in_transaction_session_timeout=60s" in as_text, (
        f"ledgersg_app must carry idle_in_transaction_session_timeout=60s "
        f"(the audit's named guard); rolconfig is {config!r}"
    )


@pytest.mark.django_db
def test_the_fresh_app_role_connection_sees_the_timeouts() -> None:
    """RED for P134: a FRESH connection as ledgersg_app (the deployed
    posture — the role-level SET is the connection default) must answer
    ``SHOW statement_timeout`` with 30s. The dev-parity password
    convention from the RLS suite (documented, gated there)."""
    import psycopg
    from django.conf import settings

    db = settings.DATABASES["default"]
    conn = psycopg.connect(
        host=db["HOST"],
        port=db["PORT"],
        dbname=db["NAME"],
        user="ledgersg_app",
        password="CHANGE_ME_IN_PRODUCTION",
    )
    try:
        # pg_settings carries the value in MILLISECONDS — unambiguous;
        # SHOW normalizes 60s to "1min", so the ms column is the pin.
        stmt_ms = int(
            conn.execute(
                "SELECT setting FROM pg_settings WHERE name = 'statement_timeout'"
            ).fetchone()[0]
        )
        idle_ms = int(
            conn.execute(
                "SELECT setting FROM pg_settings "
                "WHERE name = 'idle_in_transaction_session_timeout'"
            ).fetchone()[0]
        )
    finally:
        conn.close()
    assert stmt_ms == 30_000, (
        f"a fresh ledgersg_app connection must inherit statement_timeout=30s; "
        f"got {stmt_ms}ms"
    )
    assert idle_ms == 60_000, (
        f"a fresh ledgersg_app connection must inherit "
        f"idle_in_transaction_session_timeout=60s; got {idle_ms}ms"
    )


# ---------------------------------------------------------------------------
# 2. the schema file — the rung block + the version pins
# ---------------------------------------------------------------------------
def test_the_schema_file_carries_the_rung() -> None:
    """RED for P134: the two ALTER ROLE … SET lines + the end-of-file
    ladder position (the p104 convention: after the P133 rung)."""
    sql = SCHEMA.read_text(encoding="utf-8")
    assert (
        "ALTER ROLE ledgersg_app SET statement_timeout = '30s';" in sql
    ), "the v1.2.30 rung must carry the statement_timeout guard"
    assert (
        "ALTER ROLE ledgersg_app SET idle_in_transaction_session_timeout = '60s';"
        in sql
    ), "the v1.2.30 rung must carry the idle_in_transaction guard"
    # the end-of-file ladder position: the P134 rung rides AFTER the
    # P133 rung block (the last trigger of which is peppol_transmission_log)
    p133_pos = sql.find("trg_audit_peppol_transmission_log")
    rung_pos = sql.find("ALTER ROLE ledgersg_app SET statement_timeout")
    assert 0 < p133_pos < rung_pos, (
        "the P134 rung must ride after the P133 rung (the p104 "
        "end-of-file ladder convention the p110 fresh-boot gate enforces)"
    )


def test_the_version_header_carries_v130() -> None:
    """RED for P134: the header version + the changelog's newest row."""
    sql = SCHEMA.read_text(encoding="utf-8")
    header = re.search(r"Version:\s+([0-9.]+)", sql)
    # P156 in-step: v1.2.41 -> v1.2.42 (the partial-exemption rung, M-09).
    # P158 in-step: v1.2.42 -> v1.2.52 (the attributable-RC catalogue rung, L-07).
    # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder rung — ADD COLUMN ONLY).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# the census HOLDS at 45/150: an index adds neither a table
# nor a policy).
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 45/150).
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 45/150 -> 46/151).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
    # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
    # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
    # linkage re-pointing guard; the census HOLDS 48/157).
    # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
    # P310 in-step: the v1.2.102 apportionment rung re-pin.
    # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
    assert header and header.group(1) == "1.2.109", (
        f"the schema header must carry 1.2.30 (the P134 rung); got "
        f"{header.group(1) if header else None!r}"
    )
    assert "v1.2.30 (2026-12-08)" in sql, (
        "the changelog's newest row must be the P134 rung"
    )
    assert "P134" in sql, "the changelog row must name the sprint"


# ---------------------------------------------------------------------------
# 3. the doctrine rows — the deferral census the rung's comment pins
# ---------------------------------------------------------------------------
def test_the_rung_comment_names_the_deferral_census() -> None:
    """RED for P134: the rung's comment must name the honest scope —
    SMTP/AP already Celery/on_commit-deferred (the P7/P18 groundwork);
    this rung is the DB-level bound. The census pins against drift
    (a future in-request SMTP send reintroduces the F-05 surface)."""
    sql = SCHEMA.read_text(encoding="utf-8")
    assert "send_invoice_email_task" in sql or "SMTP" in sql or "Celery" in sql, (
        "the rung comment must name the deferral census (the honest-scope row)"
    )
