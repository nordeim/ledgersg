"""P177 / Leg A — the reminder-recipient RLS repair (the cycle's live
find: the P176 filing-due reminder flow is dead-on-arrival under the
app-role serving deployment).

The finding (confirmed by execution at ``4b780237``): the P176
service queries the milestone returns INSIDE the per-org
``tenant_context`` window but calls ``_filing_capable_emails(org_id)``
OUTSIDE it — ``set_config(..., true)`` is transaction-scoped, the GUC
reverts when the with-block commits, and the
``core.user_organisation`` SELECT policy
(``org_id = core.current_org_id() OR user_id = core.current_user_id()``)
admits ZERO rows under the NULL GUC pair. Under the contained stack's
serving role (``DB_USER=ledgersg_app`` — the compose deployment), every
org answers "no filing-capable member": the sweep logs the
unstaffed-milestone warning and sends NOTHING, every day, forever.
Dev/pytest never see this (the superuser connection bypasses RLS —
the exact P174 blind spot, in the P176 code's own blast radius).

The proof shape (the P160/P174 two-connection convention):

- **The live-DB rows**: the OWNER connection seeds an org + a
  filing-capable member; the APP connection (``ledgersg_app``, the
  RLS-subject role) runs the recipient query the way the worker's
  post-commit state runs it — NO GUC — and answers ZERO rows (the
  blindness pinned); the SAME query inside the tenant window answers
  the member (the seam pinned).
- **The source-order gate**: the service's recipient call must sit
  INSIDE the ``with tenant_context(...)`` block (the breach-clock
  sweep's own shape — ALL RLS-bound reads ride the window). Under the
  superuser connection the ORM rows cannot discriminate (RLS is
  bypassed); the source gate is the honest discriminating pin (the
  P174 dispatch-spy doctrine).
- **The greeting row**: the template's dead ``user_name`` variable
  (always "Hello there" — one email goes to MANY recipients; a
  per-user greeting is structurally impossible) becomes the honest
  ``Hello,``.
"""

from __future__ import annotations

import os
import uuid
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import psycopg
import pytest
from django.conf import settings
from django.test import TestCase
from django.utils import timezone

from apps.core.models import AppUser, GSTReturn, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db

REPO_ROOT = Path(__file__).resolve().parents[4]
BACKEND = Path(__file__).resolve().parents[2]
SERVICE_SRC = (
    BACKEND / "apps" / "gst" / "services" / "filing_reminder_service.py"
).read_text(encoding="utf-8")

# P215/CR-3: the host segment honours the TEST_PG_HOST env seam — the
# test-invocation-only knob for hosts where PostgreSQL is reached off
# loopback (the Unix-socket CageFS class the Hostinger VPS documents:
# TEST_PG_HOST=<the socket directory>). Env unset: the byte-identical
# loopback DSN (the concatenation form keeps the {db} placeholder and
# the literal 5432 port untouched).
_PG_TEST_HOST = os.environ.get("TEST_PG_HOST", "127.0.0.1")
_PG_TEST_PORT = os.environ.get("TEST_PG_PORT", "5432")

# the APP-ROLE connection (the RLS-subject role — the `ledgersg` owner
# role bypasses RLS, so the live-DB proofs must run as ledgersg_app;
# the P160 suite's own DSN shape, the dev-parity password the sandbox
# skill documents)
APP_DSN = (
    "host=" + _PG_TEST_HOST + " port=" + _PG_TEST_PORT + " dbname={db} user=ledgersg_app "
    "password=CHANGE_ME_IN_PRODUCTION"
)
# the OWNER-role connection (seeding + the sweep — the P160 suite's
# own two-connection shape)
OWNER_DSN = (
    "host=" + _PG_TEST_HOST + " port=" + _PG_TEST_PORT + " dbname={db} user=ledgersg "
    "password=ledgersg_secret_to_change"
)

# The SQL the ORM generates for _filing_capable_emails (values_list of
# user__email with the role + user join filters) — the exact query the
# service runs, replicated here so the two-connection proof pins the
# production failure, not an approximation of it.
RECIPIENT_SQL = """
SELECT au.email
FROM core.user_organisation uo
JOIN core.role r ON r.id = uo.role_id
JOIN core.app_user au ON au.id = uo.user_id
WHERE uo.org_id = %s::uuid
  AND r.can_file_gst IS TRUE
  AND au.is_active IS TRUE
  AND au.email <> ''
"""


# ---------------------------------------------------------------------------
# 1. the source-order gate — the recipient read rides the tenant window
# ---------------------------------------------------------------------------


def _line_indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _function_lines(name: str) -> list[str]:
    lines = SERVICE_SRC.splitlines()
    start = next(
        i for i, line in enumerate(lines) if line.startswith(f"def {name}(")
    )
    body: list[str] = []
    for line in lines[start + 1 :]:
        if line and not line.startswith((" ", "\t", "#", ")")):
            break
        body.append(line)
    return body


class TestTheSourceOrderGate:
    def test_the_recipient_call_sits_inside_the_tenant_window(self) -> None:
        """The P174 doctrine in the service's own body: EVERY RLS-bound
        read rides the per-org ``tenant_context`` window. The recipient
        call must be indented INSIDE the ``with`` block (the pre-P177
        shape called it at loop-body indent, one dedent OUTSIDE — the
        GUC had already reverted)."""
        body = _function_lines("send_filing_due_reminders")
        with_idx = next(
            i for i, line in enumerate(body) if "with tenant_context(" in line
        )
        call_idx = next(
            i
            for i, line in enumerate(body)
            if "_filing_capable_emails(" in line
        )
        assert call_idx > with_idx, (
            "the recipient read must come after the window opens "
            "(the pre-P177 shape queried outside it)"
        )
        assert _line_indent(body[call_idx]) > _line_indent(body[with_idx]), (
            "the recipient read must sit INSIDE the with-block "
            "(indentation deeper than the `with` statement) — the GUC "
            "is transaction-scoped and reverts on commit"
        )

    def test_the_recipient_read_precedes_the_loop_body_dedent(self) -> None:
        """The ordering pin: both RLS-bound reads (milestones + the
        recipients) complete INSIDE the window, BEFORE the loop-body
        accounting (``orgs_with_milestones += 1``) — the pre-P177
        shape called the recipient read after the guard, outside the
        window."""
        body = _function_lines("send_filing_due_reminders")
        call_idx = next(
            i
            for i, line in enumerate(body)
            if "_filing_capable_emails(" in line
        )
        counter_idx = next(
            i
            for i, line in enumerate(body)
            if "orgs_with_milestones += 1" in line
        )
        assert call_idx < counter_idx, (
            "the recipient read must complete inside the tenant window, "
            "before the loop-body accounting (the pre-P177 shape read "
            "recipients OUTSIDE the window — RLS-blind under the "
            "app-role deployment)"
        )


# ---------------------------------------------------------------------------
# 2. the live-DB proof — the app-role blindness + the window seam
#    (the P160/P174 suite's own two-connection shape)
# ---------------------------------------------------------------------------


class TestTheLiveDbRecipientBlindnessP177(TestCase):
    """RLS is the isolation layer, not the ORM — the exact production
    failure (the worker's post-commit NULL-GUC recipient query) + the
    window seam, pinned as one pair."""

    def test_the_recipient_query_is_blind_without_the_window(self) -> None:
        """The exact P177 finding, pinned: the recipient query with NO
        GUC (the worker's resting state — the post-tenant_context-commit
        state) answers ZERO rows under the serving role; the SAME query
        inside the tenant window answers the member. The window is the
        seam; the P176 service queried outside it."""
        org_id = uuid.uuid4()
        user_id = uuid.uuid4()
        email = f"p177-filer-{org_id.hex[:8]}@p177.test"
        db = settings.DATABASES["default"]["NAME"]
        with psycopg.connect(OWNER_DSN.format(db=db), autocommit=True) as owner:
            owner.execute(
                "INSERT INTO core.organisation (id, name, entity_type, "
                "gst_registered, is_active) VALUES (%s, %s, "
                "'PRIVATE_LIMITED', FALSE, TRUE)",
                [str(org_id), f"P177 Reminder RLS {org_id.hex[:8]}"],
            )
            owner.execute(
                "INSERT INTO core.app_user (id, email, password, full_name, "
                "is_active) VALUES (%s, %s, 'x', 'P177 Filer', TRUE)",
                [str(user_id), email],
            )
            owner.execute(
                "INSERT INTO core.role (org_id, name, can_file_gst) VALUES "
                "(%s, 'P177 Filer', TRUE)",
                [str(org_id)],
            )
            owner.execute(
                "INSERT INTO core.user_organisation (user_id, org_id, "
                "role_id, is_default, accepted_at) VALUES (%s, %s, (SELECT "
                "id FROM core.role WHERE org_id = %s LIMIT 1), TRUE, NOW())",
                [str(user_id), str(org_id), str(org_id)],
            )
            try:
                # the worker's post-commit state: NO GUC — the exact
                # production failure (the P176 service's recipient read)
                with psycopg.connect(
                    APP_DSN.format(db=db), autocommit=True
                ) as app:
                    blind = app.execute(
                        RECIPIENT_SQL, (str(org_id),)
                    ).fetchall()
                    self.assertEqual(
                        blind,
                        [],
                        "a NULL-GUC app-role worker reads ZERO filing-capable "
                        "members (the P177 live find — the reminder flow's "
                        "recipient query outside the tenant window)",
                    )
                # the seam: the SAME query inside the tenant window
                with (
                    psycopg.connect(APP_DSN.format(db=db)) as app,
                    app.transaction(),
                ):
                    app.execute(
                        "SELECT set_config('app.current_org_id', %s, true)",
                        [str(org_id)],
                    )
                    seen = app.execute(
                        RECIPIENT_SQL, (str(org_id),)
                    ).fetchall()
                    self.assertEqual(
                        [row[0] for row in seen],
                        [email],
                        "the tenant window opens the recipient seam (the "
                        "query the P177 repair moves INSIDE the window)",
                    )
            finally:
                owner.execute(
                    "DELETE FROM core.user_organisation WHERE org_id = %s",
                    [str(org_id)],
                )
                owner.execute(
                    "DELETE FROM core.app_user WHERE id = %s", [str(user_id)]
                )
                owner.execute(
                    "DELETE FROM core.role WHERE org_id = %s", [str(org_id)]
                )
                owner.execute(
                    "DELETE FROM core.organisation WHERE id = %s",
                    [str(org_id)],
                )


# ---------------------------------------------------------------------------
# 3. the greeting row — the template's dead user_name variable
# ---------------------------------------------------------------------------


class TestTheHonestGreeting:
    def test_the_reminder_email_greets_without_the_dead_default(self) -> None:
        """The delivery is ONE email to MANY recipients (``to=recipients``)
        — a per-user greeting is structurally impossible. The template's
        ``{{ user_name|default:"there" }}`` always renders "Hello there"
        (the service never passes ``user_name``): the honest copy greets
        ``Hello,`` — never a variable that pretends personalisation."""
        from django.core import mail

        from apps.gst.services.filing_reminder_service import (
            send_filing_due_reminders,
        )

        org = Organisation.objects.create(
            id=uuid.uuid4(),
            name=f"P177 Greeting Org {uuid.uuid4().hex[:6]}",
            legal_name="P177 Greeting Org Pte Ltd",
            uen=f"T177{uuid.uuid4().hex[:8].upper()}",
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M12345678K",
            gst_reg_date=date(2024, 1, 1),
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        user = AppUser.objects.create(
            id=uuid.uuid4(),
            email="greeting-filer@p177.test",
            full_name="P177 Greeting Filer",
            is_active=True,
        )
        user.set_password("testpassword123")
        user.save()
        role = Role.objects.create(
            org=org, name="P177 Greeting Filer", can_file_gst=True
        )
        UserOrganisation.objects.create(
            user=user, org=org, role=role, is_default=True,
            accepted_at=timezone.now(),
        )
        due = timezone.localdate() + timedelta(days=14)
        GSTReturn.objects.create(
            org=org,
            period_start=due - timedelta(days=31),
            period_end=due - timedelta(days=1),
            filing_due_date=due,
            status="COMPUTED",
            computed_at=timezone.now(),
            legacy_fallback_rows=0,
            box8_net_gst=Decimal("0"),
            box18_net_gst_copy=Decimal("0"),
            box20_total_tax=Decimal("0"),
        )
        result = send_filing_due_reminders()
        self_row = result  # the counts contract (the P176 rows pin it)
        assert self_row["reminded"] == 1
        assert len(mail.outbox) == 1
        body = mail.outbox[0].body
        assert "Hello," in body, (
            "the honest greeting (one email to many recipients — "
            "no per-user personalisation is possible)"
        )
        assert "Hello there" not in body, (
            "the dead user_name default (the service never passes the "
            "variable — the copy never claims personalisation it cannot "
            "deliver)"
        )
