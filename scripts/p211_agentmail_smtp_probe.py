#!/usr/bin/env python3
"""P211 Leg D — the live SMTP proof (the owner's side, this sandbox).

F-09 waited on the owner's SMTP side through P207/P209/P210; this
session the owner supplied the live credentials (AgentMail). This probe
is the live evidence: it opens the SSL session to the relay,
authenticates, sends the three notification-shaped payloads to the
owner's OWN inbox (self-addressed — zero third parties), and verifies
arrival through IMAP.

Credential handling (the P95 doctrine):
- every value comes from ENV ONLY — never a literal, never echoed;
- the transcript prints hosts/ports/subjects/envelope IDs, never the
  password;
- the caller exports the env rows from a private file and shreds it.

Usage (from the repo root):

    export P211_SMTP_HOST=smtp.agentmail.to P211_SMTP_PORT=465
    export P211_SMTP_USER=<the inbox address>
    export P211_SMTP_PASSWORD=<the provider API key>
    export P211_IMAP_HOST=imap.agentmail.to P211_IMAP_PORT=993
    python3 scripts/p211_agentmail_smtp_probe.py

Exit 0 = the SMTP handshake + login + the three sends + the IMAP
arrival check all passed (F-09's live evidence). Exit 1 = failure (the
transcript names the step).
"""
import imaplib
import os
import smtplib
import ssl
import sys
import time
import uuid
from email.message import EmailMessage

REQUIRED = ("P211_SMTP_USER", "P211_SMTP_PASSWORD")


def _fail(step: str, exc: BaseException | None = None) -> None:
    detail = f" — {type(exc).__name__}" if exc is not None else ""
    print(f"[probe] FAILED at: {step}{detail}")
    sys.exit(1)


def main() -> None:
    host = os.environ.get("P211_SMTP_HOST", "smtp.agentmail.to")
    port = int(os.environ.get("P211_SMTP_PORT", "465"))
    user = os.environ.get("P211_SMTP_USER", "")
    password = os.environ.get("P211_SMTP_PASSWORD", "")
    imap_host = os.environ.get("P211_IMAP_HOST", "imap.agentmail.to")
    imap_port = int(os.environ.get("P211_IMAP_PORT", "993"))
    if not user or not password:
        _fail("env rows missing (P211_SMTP_USER / P211_SMTP_PASSWORD)")

    subjects = [
        "Security alert: your LedgerSG authenticator is locked",
        "Security alert: multi-factor authentication was disabled",
        "Security alert: a recovery code was used",
    ]
    marker = f"P211-PROBE-{uuid.uuid4().hex[:12]}"
    bodies = [
        "The P211 live-proof payload (the device-lock notification "
        "shape): the unlock window and the recovery-code escape ride "
        "the production template's own copy class.",
        "The P211 live-proof payload (the MFA-disable notification "
        "shape): the out-of-band confirmation the audit asked for.",
        "The P211 live-proof payload (the recovery-code-use "
        "notification shape): '7 recovery codes remain on your "
        "account.'",
    ]

    print(f"[probe] SMTP: {host}:{port} SSL — user set: {bool(user)}")

    # 1. the SSL handshake + login + the three sends
    context = ssl.create_default_context()
    try:
        with smtplib.SMTP_SSL(host, port, context=context, timeout=30) as smtp:
            smtp.set_debuglevel(0)
            smtp.login(user, password)
            print("[probe] SMTP login OK (the API-key-as-password shape)")
            for subject, body in zip(subjects, bodies):
                msg = EmailMessage()
                msg["Subject"] = f"[{marker}] {subject}"
                msg["From"] = user
                msg["To"] = user  # self-addressed — zero third parties
                msg.set_content(body + f"\n\nMarker: {marker}\n")
                smtp.send_message(msg)
                print(f"[probe] sent: {subject}")
    except Exception as exc:  # noqa: BLE001 — the transcript names the step
        _fail("the SMTP session (handshake/login/send)", exc)

    # 2. the IMAP arrival check (the delivered evidence) — the search
    # retries: the delivery/index latency ran past the first 5-second
    # window in the live run (the messages landed ~10s after the send)
    print(f"[probe] IMAP: {imap_host}:{imap_port} — waiting for delivery")
    found = 0
    try:
        for attempt in range(6):
            time.sleep(5)
            with imaplib.IMAP4_SSL(imap_host, imap_port) as imap:
                imap.login(user, password)
                imap.select("INBOX")
                # SUBJECT criteria (the server's supported form — the
                # HEADER Subject variant answers NO on this provider)
                status, data = imap.search(None, f'SUBJECT "{marker}"')
                if status == "OK" and data and data[0].split():
                    found = len(data[0].split())
                    break
                imap.logout()
    except Exception as exc:  # noqa: BLE001 — the transcript names the step
        _fail("the IMAP session", exc)
    if not found:
        _fail(
            "the IMAP arrival check — the marker did not land within "
            "the retry window (searched the INBOX for the probe marker)"
        )
    print(f"[probe] IMAP arrival OK — {found} marker message(s) found")

    print(
        "[probe] PASSED — the SMTP handshake + login + the three "
        "notification-shaped sends + the IMAP arrival check: F-09's "
        "live evidence complete (the relay works; the notification "
        "payloads transmit; the delivery is verifiable)"
    )


if __name__ == "__main__":
    main()
