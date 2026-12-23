#!/usr/bin/env python3
# ruff: noqa: E501 — the rung DDL mirrors the schema file's own P286 block byte-for-byte
"""P286 — the v1.2.98 rung's apply script (the registered rung family,
docs/REMEDIATION_PLAN_2026-12-22_P286.md §1 Wave D).

The P286 wave added the rung's forms to
``apps/backend/database_schema.sql`` itself; this script applies the
same rung to HELD volumes (the apply family's own portability
contract — an upgraded database must never reach the 1.2.98 label
without the objects):

  §P286/D1 — the six auth-table DELETE REVOKEs (report 5's H-04
  extension): totp_device, totp_recovery_code, webauthn_credential,
  webauthn_challenge, password_reset_token,
  email_verification_token. No production code path deletes these
  rows (tokens consume via used-shaped flags, devices revoke softly)
  — the least-privilege answer is the REVOKE, not a policy granting a
  capability nothing exercises.

  §P286/D2 — the one-default invariant (report 4's F-M01 schema
  half): the duplicate ADJUDICATION first (demote all-but-newest per
  user — a pre-P285 held volume can carry legacy multi-default rows),
  then the partial unique index
  ``uq_user_organisation_one_default (user_id) WHERE is_default``.

  §P286/D3 — journal.entry's org FK CASCADE → RESTRICT (report 5's
  registered L-01): the immutable GL never reads as
  org-delete-cascadable; the no-delete trigger stays belt-and-braces;
  the retention path is untouched (per-row, its own role + guards).

CENSUS: HOLDS 48 objects / 158 policies (a REVOKE, an index, and an
FK action move no pg_policies rows).

Usage:
    python3 scripts/apply_p286_rung.py

Environment (the apply family's own portability contract):
    PG_BIN (the sandbox rootless path, then shutil.which('psql'))
    PGHOST (127.0.0.1)   PGUSER (ledgersg)
    PGDATABASE (ledgersg_dev)   PGTESTDATABASE (test_ledgersg_dev)
    PGPASSWORD — REQUIRED
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

# P295/Wave F2 (the register's standing row — the P289/L-2 class
# closed family-wide): the shared ordered-history pre-flight gate.
# The loop idiom rides gated_databases; an already-ahead volume is
# SKIPPED typed (the DDL never moves an object a newer rung governs),
# a refused volume is fatal, an all-ahead run answers exit 3 before
# any stamp.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rung_pre_flight import gated_databases  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
STAMP = REPO / "scripts" / "_stamp_schema_rung.py"

_RUNG_DDL = """
-- (a) the six REVOKEs (idempotent — a REVOKE of a privilege the role
-- lacks is a no-op)
REVOKE DELETE ON core.totp_device FROM ledgersg_app;
REVOKE DELETE ON core.totp_recovery_code FROM ledgersg_app;
REVOKE DELETE ON core.webauthn_credential FROM ledgersg_app;
REVOKE DELETE ON core.webauthn_challenge FROM ledgersg_app;
REVOKE DELETE ON core.password_reset_token FROM ledgersg_app;
REVOKE DELETE ON core.email_verification_token FROM ledgersg_app;

-- (b1) the duplicate adjudication — keep exactly ONE default per user
UPDATE core.user_organisation m
SET is_default = FALSE, updated_at = now()
WHERE m.is_default
  AND m.id <> (
      SELECT k.id FROM core.user_organisation k
      WHERE k.user_id = m.user_id AND k.is_default
      ORDER BY COALESCE(k.accepted_at, k.created_at) DESC,
               k.created_at DESC, k.id DESC
      LIMIT 1
  );

-- (b2) the one-default partial unique index
CREATE UNIQUE INDEX IF NOT EXISTS uq_user_organisation_one_default
    ON core.user_organisation (user_id) WHERE is_default;

-- (c) the journal.entry org FK swap — drop whatever org FK the volume
-- carries (the fresh load's inline RESTRICT included — idempotent),
-- re-add as RESTRICT. A dirty volume (orphaned entries — the test
-- DB's committed-outside-the-test-transaction rows) falls back to
-- NOT VALID: the forward protection holds (every VALID reference
-- RESTRICTS the org delete), and NO statutory record is ever deleted
-- to make a constraint land.
DO $$
DECLARE
    fk_name TEXT;
    orphan_count BIGINT;
BEGIN
    FOR fk_name IN
        SELECT conname FROM pg_constraint
        WHERE conrelid = 'journal.entry'::regclass
          AND contype = 'f'
          AND confrelid = 'core.organisation'::regclass
          AND conkey = ARRAY[
              (SELECT attnum FROM pg_attribute
               WHERE attrelid = 'journal.entry'::regclass
                 AND attname = 'org_id')
          ]::smallint[]
    LOOP
        EXECUTE format('ALTER TABLE journal.entry DROP CONSTRAINT %I', fk_name);
    END LOOP;
    BEGIN
        ALTER TABLE journal.entry ADD CONSTRAINT journal_entry_org_id_fkey
            FOREIGN KEY (org_id) REFERENCES core.organisation(id)
            ON DELETE RESTRICT;
    EXCEPTION WHEN foreign_key_violation THEN
        SELECT count(*) INTO orphan_count FROM journal.entry e
        WHERE NOT EXISTS (
            SELECT 1 FROM core.organisation o WHERE o.id = e.org_id
        );
        RAISE NOTICE
            'P286/D3: % orphaned journal.entry rows — the FK lands NOT VALID (forward-enforced; validate after the cleanup)',
            orphan_count;
        ALTER TABLE journal.entry ADD CONSTRAINT journal_entry_org_id_fkey
            FOREIGN KEY (org_id) REFERENCES core.organisation(id)
            ON DELETE RESTRICT NOT VALID;
    END;
END $$;
"""

# the fail-closed postconditions (the rung is NEVER stamped over a
# database that lacks its objects)
_VERIFY_ORPHAN_GRANTS = (
    "SELECT count(*) FROM pg_tables t "
    "JOIN information_schema.role_table_grants g "
    "  ON g.table_schema = t.schemaname "
    " AND g.table_name = t.tablename "
    " AND g.grantee = 'ledgersg_app' "
    " AND g.privilege_type = 'DELETE' "
    "WHERE t.schemaname IN "
    "  ('core','coa','gst','journal','invoicing','banking','audit') "
    # the framework tables (migrate-created in core — auth_group and
    # kin) ride the §15c deliberate framework grants, outside the
    # domain census (the z-sandbox SKILL's census convention)
    "AND t.tablename NOT LIKE 'django_%' "
    "AND t.tablename NOT LIKE 'auth_%' "
    "AND t.tablename NOT LIKE 'token_blacklist_%' "
    "AND NOT EXISTS ("
    "  SELECT 1 FROM pg_policies p "
    "  WHERE p.schemaname = t.schemaname "
    "   AND p.tablename = t.tablename AND p.cmd = 'DELETE')"
)
_VERIFY_INDEX = (
    "SELECT count(*) FROM pg_indexes "
    "WHERE schemaname = 'core' "
    "AND tablename = 'user_organisation' "
    "AND indexname = 'uq_user_organisation_one_default'"
)
_VERIFY_FK = (
    "SELECT count(*) FROM pg_constraint "
    "WHERE conrelid = 'journal.entry'::regclass "
    "AND contype = 'f' "
    "AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%' "
    "AND confrelid = 'core.organisation'::regclass"
)
# P287/B1 (the P286 self-audit's M-1): the convalidated companion —
# the FK probe above matches VALID and NOT VALID alike (the def
# string is identical), so a dirty volume's NOT VALID landing was
# indistinguishable from a clean one. This probe REPORTS the
# validated state (informational, never gating — NOT VALID is the
# documented fallback for a dirty held volume, but the operator
# must be able to SEE it).
_PROBE_FK_CONVALIDATED = (
    "SELECT convalidated FROM pg_constraint "
    "WHERE conrelid = 'journal.entry'::regclass "
    "AND contype = 'f' "
    "AND pg_get_constraintdef(oid) LIKE '%ON DELETE RESTRICT%' "
    "AND confrelid = 'core.organisation'::regclass"
)
_VERIFY_ONE_DEFAULT = (
    "SELECT count(*) FROM ("
    "  SELECT user_id FROM core.user_organisation "
    "  WHERE is_default GROUP BY user_id HAVING count(*) > 1"
    ") d"
)


def _psql() -> str:
    for candidate in (
        os.environ.get("PG_BIN", ""),
        shutil.which("psql") or "",
    ):
        if not candidate:
            continue
        cand = Path(candidate)
        if cand.is_file():
            return str(cand)
        # P296/C (the L-1b doctrine completed — one convention
        # across every seam): a DIRECTORY-shaped PG_BIN resolves
        # the join (the stamper's own dual tolerance), and every
        # finally-selected path is validated a FILE — a directory
        # never becomes argv[0], a phantom join never skips the
        # which fallback and the typed refusal
        if cand.is_dir() and (cand / "psql").is_file():
            return str(cand / "psql")
    print("[apply_p286_rung] psql not found (PG_BIN / PATH)")
    raise SystemExit(2)


def apply(db: str, psql: str, env: dict[str, str]) -> None:
    args = [psql, "-v", "ON_ERROR_STOP=1", "-h",
            os.environ.get("PGHOST", "127.0.0.1"),
            "-U", os.environ.get("PGUSER", "ledgersg"), "-d", db]
    run = subprocess.run(
        args + ["-c", _RUNG_DDL],
        env=env, capture_output=True, text=True,
    )
    if run.returncode != 0:
        print(
            f"[apply_p286_rung] {db}: the rung DDL FAILED (fatal): "
            f"{run.stderr[:500]}"
        )
        raise SystemExit(1)
    # P287/B1 (the self-audit's M-1): the rung DDL's NOTICE lines
    # (the NOT VALID fallback's orphan count above all) are
    # operator-visible on SUCCESS — capture_output swallowed them
    # pre-P287, and a dirty volume stamped indistinguishably from a
    # clean one.
    if run.stderr.strip():
        print(
            f"[apply_p286_rung] {db}: the rung DDL's own notices: "
            f"{run.stderr.strip()}"
        )
    checks = {}
    for name, sql in (
        ("orphan_grants", _VERIFY_ORPHAN_GRANTS),
        ("index", _VERIFY_INDEX),
        ("fk", _VERIFY_FK),
        ("one_default", _VERIFY_ONE_DEFAULT),
    ):
        proc = subprocess.run(
            args + ["-tAc", sql],
            env=env, capture_output=True, text=True,
        )
        if proc.returncode != 0:
            print(
                f"[apply_p286_rung] {db}: the {name} postcondition "
                f"probe itself failed (fatal): {proc.stderr[:300]}"
            )
            raise SystemExit(1)
        checks[name] = proc.stdout.strip()
    # P287/B1: the convalidated companion (informational — NOT
    # VALID is the documented dirty-volume fallback, but it must be
    # SEEN, never inferred)
    # P288/B1 (the P287 self-audit's SB-L1): the wording is
    # THREE-WAY — a PROBE FAILURE ("?") is its own UNKNOWN state
    # with the probe's stderr printed, never the CONFIRMED NOT
    # VALID wording (an unobserved state asserted as fact).
    fk_state = subprocess.run(
        args + ["-tAc", _PROBE_FK_CONVALIDATED],
        env=env, capture_output=True, text=True,
    )
    if fk_state.returncode == 0:
        convalidated = fk_state.stdout.strip()
        probe_note = ""
    else:
        convalidated = "?"
        probe_note = (
            f" (probe failed: {fk_state.stderr.strip()[:200]})"
        )
    if (
        checks["orphan_grants"] != "0"
        or checks["index"] != "1"
        or checks["fk"] != "1"
        or checks["one_default"] != "0"
    ):
        print(
            f"[apply_p286_rung] {db}: verification FAILED {checks!r} "
            "— investigate before any stamp"
        )
        raise SystemExit(1)
    if convalidated == "t":
        fk_wording = "the FK VALIDATED"
    elif convalidated == "f":
        fk_wording = (
            "the FK NOT VALID (the dirty-volume fallback — the "
            "orphan count is in the notices above; run VALIDATE "
            "CONSTRAINT journal_entry_org_id_fkey after the cleanup)"
        )
    else:
        fk_wording = (
            "the FK validated-state UNKNOWN — the probe itself "
            f"failed{probe_note}; inspect pg_constraint by hand "
            "before trusting the landing"
        )
    print(
        f"[apply_p286_rung] {db}: the registered rung in place "
        "(the six REVOKEs + the one-default index + the RESTRICT FK; "
        f"{fk_wording})"
    )


RUNG_VERSION = "1.2.98"  # P295/F2: the one source of truth (the stamp and the gate read the same literal)


def main() -> None:
    env = dict(os.environ)
    if not env.get("PGPASSWORD"):
        print("[apply_p286_rung] PGPASSWORD required")
        raise SystemExit(2)
    psql = _psql()
    for db in gated_databases(
        [        os.environ.get("PGDATABASE", "ledgersg_dev"),
        os.environ.get("PGTESTDATABASE", "test_ledgersg_dev"),
    ],
        psql, env, RUNG_VERSION, "apply_p286",
    ):
        apply(db, psql, env)
    stamp = subprocess.run(
        [sys.executable, str(STAMP), "--applied-by", "apply_p286_rung",
         "--rung-version", RUNG_VERSION],
        env=env, capture_output=True, text=True,
    )
    print(stamp.stdout.strip())
    if stamp.returncode == 3:
        # the typed already-ahead outcome (the stamper's exit code 3 —
        # never a combined-stdout phrase match)
        print(
            "[apply_p286_rung] the ledger already carries a newer "
            "rung — the documented already-ahead posture (warning, "
            "not fatal)"
        )
    elif stamp.returncode != 0:
        print(
            f"[apply_p286_rung] STAMP FAILED (fatal): "
            f"{stamp.stderr[:500] or stamp.stdout[:500]}"
        )
        raise SystemExit(1)
    print(
        "[apply_p286_rung] done — both databases carry the v1.2.98 "
        "registered rung"
    )


if __name__ == "__main__":
    main()
