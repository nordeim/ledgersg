# ruff: noqa: E501
"""P239 — apply the v1.2.78 rung to BOTH live databases (the
apply_p236 pattern):

the NEW append-only gst.settlement_allocation (the M05-deeper
settlement-allocation ledger: the idempotency UNIQUE
(return_id, idempotency_key), the PAYMENT/REFUND directions,
the POSTED/REVERSED statuses, the reverses_allocation_id
controlled-correction link) + the NEW
gst.enforce_allocation_append_only trigger (DELETE never
applies; UPDATE is the POSTED→REVERSED flip ONLY; the
correction INSERT needs a POSTED same-return target) + THREE
org-scoped RLS policies (SELECT/INSERT/UPDATE — NO DELETE,
append-only) + the audit trigger + the index + the explicit
ledgersg_app grant.

Both databases: ledgersg_dev (the dev substrate) and
test_ledgersg_dev (the pytest target — the gate censuses run
there). The census MOVES 42/141 → 43/144: one table, three
policies (the first object move since P197).
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

_SANDBOX_PSQL = (
    "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"
)


def _resolve_psql() -> str:
    """PG_BIN, then the sandbox rootless path, then the PATH's own
    psql — any host's binary (the family's portability contract;
    P298/Wave C: the pre-fix hard absolute answered only the author
    sandbox — report 2026-12-23_2's M-02 class)."""
    env_bin = os.environ.get("PG_BIN")
    if env_bin:
        return env_bin
    if Path(_SANDBOX_PSQL).exists():
        return _SANDBOX_PSQL
    which = shutil.which("psql")
    if which:
        return which
    print("[apply_p239_rung] FAIL: no psql found (set PG_BIN)")
    sys.exit(1)


PSQL = _resolve_psql()
DBS = ("ledgersg_dev", "test_ledgersg_dev")
# P306/Wave B — the FROM-aware era gate's single source of truth (the
# CON-M2 FROM-version residual's closure; the adoption trap honored —
# this era's genuine pre-v1.2.83 baselines are NEVER refused).
# The v1.2.78 settlement-allocation ledger rung MOVES the census
# 42/141 → 43/144 (ONE table + THREE policies): the FROM-pair AND
# the post-pair both ride FROM_PAIRS (the awaiting baseline and the
# idempotent re-run shape).
RUNG_VERSION = "1.2.78"
FROM_PAIRS = ((42, 141), (43, 144))

# P306/Wave B (the p244/p245 idiom): the sibling-module import rides
# the sys.path bootstrap so runpy.run_path from any cwd resolves it.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import era_gated_databases  # noqa: E402

STATEMENTS = """
-- the P239 v1.2.78 rung (idempotent — the apply_p236 pattern)

CREATE TABLE IF NOT EXISTS gst.settlement_allocation (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id                UUID NOT NULL REFERENCES core.organisation(id) ON DELETE CASCADE,
    return_id             UUID NOT NULL REFERENCES gst."return"(id) ON DELETE CASCADE,
    idempotency_key       VARCHAR(120) NOT NULL,
    allocation_type       VARCHAR(12) NOT NULL CHECK (allocation_type IN ('PAYMENT', 'REFUND')),
    amount                NUMERIC(19,4) NOT NULL CHECK (amount > 0),
    payment_date          DATE NOT NULL,
    payment_reference     VARCHAR(100) NOT NULL,
    status                VARCHAR(10) NOT NULL DEFAULT 'POSTED' CHECK (status IN ('POSTED', 'REVERSED')),
    reverses_allocation_id UUID REFERENCES gst.settlement_allocation(id),
    recorded_by           UUID REFERENCES core.app_user(id) ON DELETE SET NULL,
    recorded_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (return_id, idempotency_key)
);

DROP TRIGGER IF EXISTS trg_settlement_allocation_updated_at ON gst.settlement_allocation;
CREATE TRIGGER trg_settlement_allocation_updated_at
    BEFORE UPDATE ON gst.settlement_allocation
    FOR EACH ROW EXECUTE FUNCTION core.set_updated_at();

CREATE OR REPLACE FUNCTION gst.enforce_allocation_append_only()
RETURNS trigger AS $$
DECLARE
    v_target_status  TEXT;
    v_target_return   UUID;
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION
            'gst.settlement_allocation % is append-only — settlement evidence is immutable (P239): DELETE never applies; a mistaken allocation is REVERSED by a correction row (reverses_allocation_id), never erased.',
            OLD.id;
    ELSIF TG_OP = 'UPDATE' THEN
        IF NOT (OLD.status = 'POSTED' AND NEW.status = 'REVERSED') THEN
            RAISE EXCEPTION
                'gst.settlement_allocation % UPDATE refused — the ONLY legal mutation is the POSTED to REVERSED correction flip (P239); REVERSED is terminal and a POSTED row''s figures are immutable.',
                OLD.id;
        END IF;
        IF to_jsonb(OLD) - 'status' - 'updated_at'
           IS DISTINCT FROM to_jsonb(NEW) - 'status' - 'updated_at'
        THEN
            RAISE EXCEPTION
                'gst.settlement_allocation % UPDATE refused — a column beside status/updated_at drifted (P239: the correction flip is the sole mutation; amounts, dates and references never rewrite).',
                OLD.id;
        END IF;
        RETURN NEW;
    ELSE  -- INSERT
        IF NEW.reverses_allocation_id IS NOT NULL THEN
            SELECT status, return_id
              INTO v_target_status, v_target_return
              FROM gst.settlement_allocation
             WHERE id = NEW.reverses_allocation_id;
            IF NOT FOUND OR v_target_status <> 'POSTED' OR v_target_return <> NEW.return_id THEN
                RAISE EXCEPTION
                    'gst.settlement_allocation INSERT refused — the reverses target % must be a POSTED row on the SAME return (P239: the wrong-return and double-reversal forgeries refuse at the source).',
                    NEW.reverses_allocation_id;
            END IF;
        END IF;
        RETURN NEW;
    END IF;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_settlement_allocation_append_only ON gst.settlement_allocation;
CREATE TRIGGER trg_settlement_allocation_append_only
    BEFORE INSERT OR UPDATE OR DELETE ON gst.settlement_allocation
    FOR EACH ROW EXECUTE FUNCTION gst.enforce_allocation_append_only();

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'gst' AND c.relname = 'settlement_allocation'
          AND NOT c.relrowsecurity
    ) THEN
        ALTER TABLE gst.settlement_allocation ENABLE ROW LEVEL SECURITY;
        ALTER TABLE gst.settlement_allocation FORCE ROW LEVEL SECURITY;
        RAISE NOTICE '§P239: RLS enabled on gst.settlement_allocation';
    END IF;
END;
$$;

DROP POLICY IF EXISTS rls_select_settlement_allocation ON gst.settlement_allocation;
DROP POLICY IF EXISTS rls_insert_settlement_allocation ON gst.settlement_allocation;
DROP POLICY IF EXISTS rls_update_settlement_allocation ON gst.settlement_allocation;

CREATE POLICY rls_select_settlement_allocation ON gst.settlement_allocation
    FOR SELECT USING (org_id = core.current_org_id());
CREATE POLICY rls_insert_settlement_allocation ON gst.settlement_allocation
    FOR INSERT WITH CHECK (org_id = core.current_org_id());
CREATE POLICY rls_update_settlement_allocation ON gst.settlement_allocation
    FOR UPDATE USING (org_id = core.current_org_id());

DROP TRIGGER IF EXISTS trg_audit_settlement_allocation ON gst.settlement_allocation;
CREATE TRIGGER trg_audit_settlement_allocation
    AFTER INSERT OR UPDATE OR DELETE ON gst.settlement_allocation
    FOR EACH ROW EXECUTE FUNCTION audit.log_change();

CREATE INDEX IF NOT EXISTS idx_settlement_allocation_return
    ON gst.settlement_allocation (org_id, return_id);

GRANT SELECT, INSERT, UPDATE ON gst.settlement_allocation TO ledgersg_app;
REVOKE DELETE ON gst.settlement_allocation FROM ledgersg_app;
"""


def apply(db: str) -> None:
    env = dict(os.environ, PGPASSWORD="ledgersg_secret_to_change")
    result = subprocess.run(
        [PSQL, "-v", "ON_ERROR_STOP=1", "-h", "127.0.0.1", "-U", "ledgersg",
         "-d", db, "-c", STATEMENTS],
        capture_output=True, text=True, env=env, check=False,
    )
    if result.returncode != 0:
        print(f"[apply_p239_rung] FAIL on {db}: {result.stderr[:800]}")
        sys.exit(1)
    # the census probe: the rung MOVES the count (one table, three
    # policies — 42/141 -> 43/144, the first object move since P197;
    # the in-suite filter shape — the Django run-syncdb intrusions
    # auth_*/token_blacklist_* in core are framework artifacts)
    probe = subprocess.run(
        [PSQL, "-tA", "-h", "127.0.0.1", "-U", "ledgersg", "-d", db, "-c",
         "SELECT (SELECT count(*) FROM information_schema.tables "
         "WHERE table_schema IN ('core','coa','gst','journal','invoicing',"
         "'banking','audit') AND table_name NOT LIKE 'auth_%' "
         "AND table_name NOT LIKE 'django_%' "
         "AND table_name NOT LIKE 'token_blacklist_%') "
         "|| '/' || (SELECT count(*) FROM pg_policies)"],
        capture_output=True, text=True, env=env, check=True,
    )
    census = probe.stdout.strip()
    if census != "43/144":
        print(f"[apply_p239_rung] CENSUS DRIFT on {db}: {census} (expected 43/144)")
        sys.exit(1)
    print(f"[apply_p239_rung] {db}: v1.2.78 rung applied, census MOVES to {census}")


if __name__ == "__main__":
    # P306/Wave B — the FROM-aware era gate (the CON-M2 FROM-version
    # residual's closure; the adoption trap honored — the pre-P244
    # family NEVER refuses a genuine pre-v1.2.83 baseline). The
    # wrong-baseline volume aborts BEFORE the DDL; the ledger-bearing
    # volume answers the typed already-ahead skip (exit 3). The gate
    # rides the script's own auth contract (the ledgersg user + its
    # own PGPASSWORD literal).
    _env = dict(os.environ, PGPASSWORD="ledgersg_secret_to_change")
    _dbs = era_gated_databases(
        list(DBS), PSQL, _env, "127.0.0.1", "ledgersg",
        RUNG_VERSION, "apply_p239_rung", FROM_PAIRS,
    )
    for name in _dbs:
        apply(name)
    print(
        f"[apply_p239_rung] done — {len(_dbs)} gated live database(s) "
        "carry the v1.2.78 rung"
    )
