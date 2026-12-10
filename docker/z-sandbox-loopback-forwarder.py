#!/usr/bin/env python3
"""Loopback forwarder for the z-dev-sandbox api container (test runs only).

Why it exists: several backend tests hardcode the host-sandbox topology --
direct psycopg connections to host=127.0.0.1 port=5432 (the MFA RLS
policies suites) and a cache LOCATION of redis://localhost:6379/1
(config/settings/testing.py). Inside the api container neither service
listens on loopback: PostgreSQL is the `db` service and Redis is the
`redis` service (the latter with requirepass, which the hardcoded
no-auth URL cannot present).

This stdlib-only forwarder bridges the gap for the duration of a test
run, without touching any application/test code:

  127.0.0.1:5432  ->  db:5432      (plain TCP relay)
  127.0.0.1:6379  ->  redis:6379   (relay with a one-shot AUTH injection:
                                    the password is read from
                                    Z_SANDBOX_REDIS_PASSWORD, sent before
                                    relaying, and its +OK consumed here so
                                    client-visible RESP framing is intact)

Run inside the api container, kill it when the suite finishes:
  docker exec -d -e Z_SANDBOX_REDIS_PASSWORD=... z_sandbox_api \
      python3 /repo/docker/z-sandbox-loopback-forwarder.py
"""
import os
import select
import socket
import sys
import threading

REDIS_HOST = os.environ.get("LOOPBACK_REDIS_HOST", "redis")
REDIS_PORT = int(os.environ.get("LOOPBACK_REDIS_PORT", "6379"))
REDIS_PASSWORD = os.environ.get("Z_SANDBOX_REDIS_PASSWORD", "")
DB_HOST = os.environ.get("LOOPBACK_DB_HOST", "db")
DB_PORT = int(os.environ.get("LOOPBACK_DB_PORT", "5432"))


def relay(a: socket.socket, b: socket.socket) -> None:
    try:
        while True:
            readable, _, _ = select.select([a, b], [], [], 30)
            if not readable:
                continue
            for src in readable:
                data = src.recv(65536)
                if not data:
                    return
                (b if src is a else a).sendall(data)
    except OSError:
        pass
    finally:
        for sock in (a, b):
            try:
                sock.close()
            except OSError:
                pass


def handle(client: socket.socket, target_host: str, target_port: int,
           auth_password: str) -> None:
    try:
        upstream = socket.create_connection((target_host, target_port), timeout=10)
    except OSError as exc:
        print(f"[forwarder] upstream {target_host}:{target_port} unreachable: {exc}",
              file=sys.stderr, flush=True)
        client.close()
        return
    if auth_password:
        # One-shot AUTH before relaying; consume its +OK so the client's
        # own command/response stream stays aligned.
        upstream.sendall(f"AUTH {auth_password}\r\n".encode())
        upstream.settimeout(10)
        try:
            resp = upstream.recv(65536)
            if not resp.startswith(b"+OK"):
                print(f"[forwarder] AUTH rejected: {resp[:80]!r}",
                      file=sys.stderr, flush=True)
        except OSError as exc:
            print(f"[forwarder] AUTH failed: {exc}", file=sys.stderr, flush=True)
        upstream.settimeout(None)
    relay(client, upstream)


def serve(listen_port: int, target_host: str, target_port: int,
          auth_password: str) -> None:
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", listen_port))
    srv.listen(64)
    print(f"[forwarder] 127.0.0.1:{listen_port} -> {target_host}:{target_port}"
          f"{' (AUTH injected)' if auth_password else ''}", flush=True)
    while True:
        client, _ = srv.accept()
        threading.Thread(
            target=handle, args=(client, target_host, target_port, auth_password),
            daemon=True,
        ).start()


if __name__ == "__main__":
    threading.Thread(target=serve, args=(5432, DB_HOST, DB_PORT, ""),
                     daemon=True).start()
    # Optional plain HTTP relay (web container, e2e runs): the browser
    # and the test runner speak to http://127.0.0.1:8000 — the only
    # Host Django's development ALLOWED_HOSTS accepts — while the api
    # service itself is reachable as api:8000 on the compose network.
    if os.environ.get("LOOPBACK_HTTP"):
        threading.Thread(target=serve, args=(8000, "api", 8000, ""),
                         daemon=True).start()
    serve(6379, REDIS_HOST, REDIS_PORT, REDIS_PASSWORD)
