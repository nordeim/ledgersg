
from __future__ import annotations

import os
from pathlib import Path

import psycopg
import pytest


def load_env(file_path: str = ".env") -> dict[str, str]:
    """
    Read environment variables from a .env file WITHOUT touching the
    process environment (P308/Wave D — the F2a leak class, the
    fresh-eyes audit's F-7: rows planted into os.environ mid-session
    are the P62/BE-C1 hazard shape; the diagnostic reads its
    coordinates through the returned overlay instead).
    Avoids dependency on potentially conflicted 'decouple' package.
    """
    rows: dict[str, str] = {}
    env_path = Path(file_path)
    if not env_path.exists():
        print(f"Warning: {file_path} not found. Using system environment variables.")
        return rows

    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, value = line.split("=", 1)
                # Remove quotes if present
                value = value.strip().strip("'").strip('"')
                rows[key.strip()] = value
    return rows


def test_database_connection() -> None:
    """
    Meticulously verify the database connection using environment variables.

    An APP-LANE live diagnostic (P308/Wave D): the coordinates resolve
    through the app's own lane — an exported OS env var wins, the
    .env row second (the decouple precedence the live app rides) —
    never the TEST_PG_HOST test seam (this measures the app's own
    coordinates). Failure paths answer pytest.fail — never sys.exit
    (a mid-test exit kills the whole session).
    """
    # Read .env rows without mutating the process env (P308 hygiene)
    overlay = load_env()

    def _resolve(key: str, default: str | None = None) -> str | None:
        # the exported env wins (the decouple precedence), the .env
        # row second, the default last
        value = os.environ.get(key) or overlay.get(key) or default
        return value

    print("\n" + "=" * 60)
    print("📊 DATABASE CONNECTION STATUS REPORT")
    print("=" * 60)

    try:
        # Retrieve configuration
        db_name = _resolve("DB_NAME")
        db_user = _resolve("DB_USER")
        db_password = _resolve("DB_PASSWORD")
        db_host = _resolve("DB_HOST", "localhost")
        db_port = _resolve("DB_PORT", "5432")

        if not all([db_name, db_user, db_password]):
            missing = [
                k
                for k, v in {
                    "DB_NAME": db_name,
                    "DB_USER": db_user,
                    "DB_PASSWORD": db_password,
                }.items()
                if not v
            ]
            print(f"❌ Error: Missing required environment variables: {', '.join(missing)}")
            pytest.fail(
                f"Missing required environment variables: {', '.join(missing)}"
            )
            return  # unreachable — pytest.fail raises (type-checker)

        print(f"🔹 Target   : {db_host}:{db_port}/{db_name}")
        print(f"🔹 User     : {db_user}")

        # Construct connection string
        # Using connect_timeout=5 to prevent hanging
        conn_info = (
            f"dbname={db_name} "
            f"user={db_user} "
            f"password={db_password} "
            f"host={db_host} "
            f"port={db_port} "
            f"connect_timeout=5"
        )

        print("🔄 Attempting connection...")

        with psycopg.connect(conn_info) as conn:
            # Connection metadata
            status = conn.info.status
            print(f"✅ Status   : {status} (CONNECTION_OK)")

            with conn.cursor() as cur:
                # 1. Server Version
                cur.execute("SELECT version();")
                version = cur.fetchone()[0]
                print(f"🛡️  Server   : {version.split(',')[0]}")

                # 2. Session Info
                cur.execute(
                    "SELECT current_database(), current_user, "
                    "inet_client_addr(), inet_server_addr();"
                )
                db_actual, user_actual, client_addr, server_addr = cur.fetchone()
                print(f"📁 Database : {db_actual}")
                print(f"👤 Auth User: {user_actual}")
                print(
                    f"🌐 Topology : Client({client_addr or 'local'}) "
                    f"-> Server({server_addr or 'local'})"
                )

                # 3. Latency Check
                cur.execute("SELECT now();")
                db_time = cur.fetchone()[0]
                print(f"🕒 DB Time  : {db_time}")

        print("=" * 60)
        print("🎉 [SUCCESS] Database connectivity is optimal.")
        print("=" * 60 + "\n")

    except psycopg.OperationalError as e:
        print("\n" + "!" * 60)
        print("🚨 [FAILURE] CONNECTION ERROR")
        print("!" * 60)
        print(f"Detail: {e}")
        print("!" * 60 + "\n")
        pytest.fail(f"Database connection error: {e}")
    except Exception as e:
        print(f"\n💥 [CRITICAL] Unexpected error: {type(e).__name__}")
        print(f"Detail: {e}")
        pytest.fail(
            f"Unexpected error in the database diagnostic: "
            f"{type(e).__name__}: {e}"
        )


if __name__ == "__main__":
    test_database_connection()
