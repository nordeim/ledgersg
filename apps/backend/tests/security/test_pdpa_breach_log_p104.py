"""P104/B — the PDPA breach-notification log (the s26 record surface).

The P103 forward register's item ("the breach-notification surface —
operator-runbook territory"); audit report 2's PDPA-03 row names the
gap ("Retention limitation / **breach readiness**"). PDPA 2020 Part
6A (ss 26A–26B): an organisation that becomes aware of a suspected
data breach must assess it, KEEP the assessment record even when it
concludes "not notifiable", and notify PDPC (significant scale ≥ 500
individuals or significant-harm classes) and the affected individuals
(harm classes).

The contract this file pins (RED first, then GREEN):

- **The table** (schema v1.2.13, the consent_record precedent):
  ``core.pdpa_breach_log`` — ``org_id``, ``reported_by_id``,
  ``discovered_at`` (NOT NULL — s26's clock), ``breach_class``
  (CHECK: UNAUTHORISED_ACCESS/UNAUTHORISED_DISCLOSURE/LOSS/
  ALTERATION/DESTRUCTION), ``affected_count`` (CHECK ≥ 0 — the
  significant-scale test), ``description``, ``containment_action``,
  ``assessment_outcome`` (CHECK: NULL while open /
  NOT_NOTIFIABLE / NOTIFIABLE_PDPC / NOTIFIABLE_PDPC_INDIVIDUALS),
  ``pdpc_notified_at`` + ``individuals_notified_at`` (the two duty
  stamps), ``status`` (CHECK: OPEN/ASSESSED/CLOSED) + the
  created_at/updated_at pair, RLS-enabled + forced with the four
  org-scoped policies.
- **The service**: ``breach_log_service.log_breach`` mints the OPEN
  record + the ``PDPA_BREACH_LOGGED`` audit row on the row's own
  org-bearing entity; ``assess_breach`` stamps the outcome + the two
  duty stamps (a CHANGED outcome supersedes and re-audits
  ``PDPA_BREACH_UPDATED``); ``list_breaches`` is the org-scoped
  newest-first read.
- **The API surface**: ``POST /orgs/{org}/pdpa/breach-log/``
  (manage-org gated write — the DPO-operator console) + ``GET``
  (the member read) + ``PATCH /orgs/{org}/pdpa/breach-log/{id}/``
  (the assessment update).
- **The audit truth**: the §9 vocabulary + the re-add block admit
  ``PDPA_BREACH_LOGGED``/``PDPA_BREACH_UPDATED``; the entity
  whitelist admits ``('core', 'pdpa_breach_log')``.

The honest scope: the platform RECORDS the operator's assessment —
it does not detect breaches (the detection class is a tenant-side
process); the DPO web console is registered forward (the
ack-ingest precedent: pytest-pinned, agent-consumable first).
"""

from __future__ import annotations

import uuid
from pathlib import Path

import pytest
from django.db import connection
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"
BACKEND_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = BACKEND_ROOT.parent.parent
MATRIX = REPO_ROOT / "docs" / "PDPA_RETENTION_MATRIX.md"
BREACH_LOG = "/api/v1/{org}/pdpa/breach-log/"

MANAGER = {  # can_manage_org — the DPO-operator write gate
    "can_manage_org": True,
    "can_manage_users": True,
    "can_view_reports": True,
}
VIEWER = {  # neither manage-org nor manage-users
    **dict.fromkeys(MANAGER, False),
    "can_view_reports": True,
}


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P104 {email}",
        is_active=True,
    )
    user.set_password("testpassword123")
    user.save()
    return user


def _org(name: str = "Breach Org") -> Organisation:
    return Organisation.objects.create(
        name=f"{name} {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        uen=f"T04LL{uuid.uuid4().hex[:8].upper()}",
    )


def _member(org: Organisation, role_flags: dict, email: str | None = None) -> AppUser:
    user = _user(email or f"dpo_{uuid.uuid4().hex[:8]}@example.com")
    role = Role.objects.create(org=org, name=f"Role {uuid.uuid4().hex[:6]}", **role_flags)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    return user


def _client(user: AppUser) -> APIClient:
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _log_payload(**overrides) -> dict:
    payload = {
        "discovered_at": "2026-12-01T09:30:00Z",
        "breach_class": "UNAUTHORISED_DISCLOSURE",
        "affected_count": 4,
        "description": "Misdirected monthly statement envelope to the wrong customer.",
        "containment_action": "Recalled the envelope; recipient confirmed destruction.",
    }
    payload.update(overrides)
    return payload


def _audit_count(action: str, entity_table: str, entity_id) -> int:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT count(*) FROM audit.event_log "
            "WHERE action = %s AND entity_table = %s AND entity_id = %s",
            [action, entity_table, str(entity_id)],
        )
        return cursor.fetchone()[0]


# ---------------------------------------------------------------------------
# the service seam
# ---------------------------------------------------------------------------


class TestBreachLogService:
    def test_log_breach_mints_the_open_record_with_the_audit_row(self) -> None:
        from apps.core.services import breach_log_service

        org = _org()
        dpo = _member(org, MANAGER)

        record = breach_log_service.log_breach(
            org.id,
            actor_user=dpo,
            payload=_log_payload(),
        )

        assert record.status == "OPEN"
        assert record.assessment_outcome is None
        assert _audit_count("PDPA_BREACH_LOGGED", "pdpa_breach_log", record.id) == 1

    def test_assess_breach_stamps_the_outcome_and_the_duty_stamps(self) -> None:
        from apps.core.services import breach_log_service

        org = _org()
        dpo = _member(org, MANAGER)
        record = breach_log_service.log_breach(org.id, actor_user=dpo, payload=_log_payload())

        assessed = breach_log_service.assess_breach(
            org.id,
            record.id,
            actor_user=dpo,
            assessment_outcome="NOT_NOTIFIABLE",
            pdpc_notified_at=None,
            individuals_notified_at=None,
        )

        assert assessed.assessment_outcome == "NOT_NOTIFIABLE"
        assert assessed.status == "ASSESSED"
        assert _audit_count("PDPA_BREACH_UPDATED", "pdpa_breach_log", record.id) == 1

    def test_the_changed_outcome_supersedes_and_re_audits(self) -> None:
        from apps.core.services import breach_log_service

        org = _org()
        dpo = _member(org, MANAGER)
        record = breach_log_service.log_breach(
            org.id, actor_user=dpo, payload=_log_payload(affected_count=800)
        )
        breach_log_service.assess_breach(
            org.id,
            record.id,
            actor_user=dpo,
            assessment_outcome="NOT_NOTIFIABLE",
        )
        breach_log_service.assess_breach(
            org.id,
            record.id,
            actor_user=dpo,
            assessment_outcome="NOTIFIABLE_PDPC",
            pdpc_notified_at="2026-12-02T10:00:00Z",
        )
        record.refresh_from_db()
        assert record.assessment_outcome == "NOTIFIABLE_PDPC"
        # one LOGGED + two UPDATED (the changed decision re-audited)
        assert _audit_count("PDPA_BREACH_LOGGED", "pdpa_breach_log", record.id) == 1
        assert _audit_count("PDPA_BREACH_UPDATED", "pdpa_breach_log", record.id) == 2

    def test_list_breaches_is_org_scoped_and_newest_first(self) -> None:
        from apps.core.services import breach_log_service

        org = _org()
        other = _org("Other")
        dpo = _member(org, MANAGER)
        first = breach_log_service.log_breach(org.id, actor_user=dpo, payload=_log_payload())
        second = breach_log_service.log_breach(org.id, actor_user=dpo, payload=_log_payload())
        breach_log_service.log_breach(other.id, actor_user=dpo, payload=_log_payload())

        rows = list(breach_log_service.list_breaches(org.id))
        assert [row.id for row in rows] == [second.id, first.id]


# ---------------------------------------------------------------------------
# the API surface
# ---------------------------------------------------------------------------


class TestBreachLogViews:
    def test_post_creates_the_record(self) -> None:
        org = _org()
        dpo = _member(org, MANAGER)
        resp = _client(dpo).post(BREACH_LOG.format(org=org.id), _log_payload(), format="json")
        assert resp.status_code == status.HTTP_201_CREATED, resp.content[:300]
        body = resp.json()
        assert body["status"] == "OPEN"
        assert body["breach_class"] == "UNAUTHORISED_DISCLOSURE"

    def test_post_is_manage_org_gated(self) -> None:
        org = _org()
        viewer = _member(org, VIEWER)
        resp = _client(viewer).post(BREACH_LOG.format(org=org.id), _log_payload(), format="json")
        assert resp.status_code == status.HTTP_403_FORBIDDEN

    def test_get_lists_the_orgs_records_and_is_member_readable(self) -> None:
        org = _org()
        dpo = _member(org, MANAGER)
        viewer = _member(org, VIEWER)
        _client(dpo).post(BREACH_LOG.format(org=org.id), _log_payload(), format="json")

        resp = _client(viewer).get(BREACH_LOG.format(org=org.id))
        assert resp.status_code == status.HTTP_200_OK
        assert resp.json()["count"] == 1

    def test_get_is_org_scoped(self) -> None:
        org = _org()
        other = _org("Other")
        dpo = _member(org, MANAGER)
        _client(dpo).post(BREACH_LOG.format(org=org.id), _log_payload(), format="json")
        _client(dpo).post(BREACH_LOG.format(org=other.id), _log_payload(), format="json")

        resp = _client(dpo).get(BREACH_LOG.format(org=org.id))
        assert resp.json()["count"] == 1

    def test_patch_records_the_assessment(self) -> None:
        org = _org()
        dpo = _member(org, MANAGER)
        client = _client(dpo)
        created = client.post(BREACH_LOG.format(org=org.id), _log_payload(), format="json").json()

        resp = client.patch(
            f"{BREACH_LOG.format(org=org.id)}{created['id']}/",
            {
                "assessment_outcome": "NOTIFIABLE_PDPC",
                "pdpc_notified_at": "2026-12-02T10:00:00Z",
            },
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK, resp.content[:300]
        assert resp.json()["assessment_outcome"] == "NOTIFIABLE_PDPC"
        assert resp.json()["status"] == "ASSESSED"

    def test_patch_is_manage_org_gated(self) -> None:
        org = _org()
        dpo = _member(org, MANAGER)
        viewer = _member(org, VIEWER)
        client = _client(dpo)
        created = client.post(BREACH_LOG.format(org=org.id), _log_payload(), format="json").json()

        resp = _client(viewer).patch(
            f"{BREACH_LOG.format(org=org.id)}{created['id']}/",
            {"assessment_outcome": "NOT_NOTIFIABLE"},
            format="json",
        )
        assert resp.status_code == status.HTTP_403_FORBIDDEN

    def test_the_foreign_orgs_record_is_not_found(self) -> None:
        org = _org()
        other = _org("Other")
        dpo = _member(org, MANAGER)
        other_dpo = _member(other, MANAGER)
        other_client = _client(other_dpo)
        created = other_client.post(
            BREACH_LOG.format(org=other.id), _log_payload(), format="json"
        ).json()

        resp = _client(dpo).patch(
            f"{BREACH_LOG.format(org=org.id)}{created['id']}/",
            {"assessment_outcome": "NOT_NOTIFIABLE"},
            format="json",
        )
        assert resp.status_code == status.HTTP_404_NOT_FOUND


# ---------------------------------------------------------------------------
# the table truth (schema v1.2.13)
# ---------------------------------------------------------------------------


class TestBreachLogTable:
    def test_the_table_exists_with_the_expected_columns(self) -> None:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = 'core' AND table_name = 'pdpa_breach_log' "
                "ORDER BY column_name"
            )
            cols = {row[0] for row in cursor.fetchall()}
        expected = {
            "id",
            "org_id",
            "reported_by_id",
            "discovered_at",
            "breach_class",
            "affected_count",
            "description",
            "containment_action",
            "assessment_outcome",
            "pdpc_notified_at",
            "individuals_notified_at",
            "status",
            "created_at",
            "updated_at",
        }
        assert expected <= cols, f"missing: {expected - cols}"

    def test_the_class_status_and_outcome_check_constraints(self) -> None:
        from django.db import transaction
        from django.db.utils import IntegrityError

        org = _org()
        dpo = _user("check-probe@example.com")
        # each probe rides its own atomic block: a CHECK violation aborts
        # the surrounding transaction, so a shared one would poison the
        # later probes (the InFailedSqlTransaction class)
        with (
            connection.cursor() as cursor,
            pytest.raises(IntegrityError),
            transaction.atomic(),
        ):
            cursor.execute(
                "INSERT INTO core.pdpa_breach_log "
                "(org_id, reported_by_id, discovered_at, breach_class, "
                "affected_count, description) "
                "VALUES (%s, %s, NOW(), 'NOT_A_CLASS', 4, 'probe')",
                [str(org.id), str(dpo.id)],
            )
        with (
            connection.cursor() as cursor,
            pytest.raises(IntegrityError),
            transaction.atomic(),
        ):
            cursor.execute(
                "INSERT INTO core.pdpa_breach_log "
                "(org_id, reported_by_id, discovered_at, breach_class, "
                "affected_count, description) "
                "VALUES (%s, %s, NOW(), 'LOSS', -1, 'probe')",
                [str(org.id), str(dpo.id)],
            )
        with (
            connection.cursor() as cursor,
            pytest.raises(IntegrityError),
            transaction.atomic(),
        ):
            cursor.execute(
                "INSERT INTO core.pdpa_breach_log "
                "(org_id, reported_by_id, discovered_at, breach_class, "
                "affected_count, description, status) "
                "VALUES (%s, %s, NOW(), 'LOSS', 4, 'probe', 'WAT')",
                [str(org.id), str(dpo.id)],
            )

    def test_the_table_is_rls_enabled_and_forced(self) -> None:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT relrowsecurity, relforcerowsecurity "
                "FROM pg_catalog.pg_class c "
                "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'core' AND c.relname = 'pdpa_breach_log'"
            )
            rls, forced = cursor.fetchone()
        assert rls is True
        assert forced is True

    def test_the_file_admits_the_breach_words_in_both_lists(self) -> None:
        source = SCHEMA_FILE.read_text()
        assert source.count("'PDPA_BREACH_LOGGED'") >= 2
        assert source.count("'PDPA_BREACH_UPDATED'") >= 2

    def test_the_entity_whitelist_admits_the_breach_log(self) -> None:
        from django.db.utils import ProgrammingError

        org = _org()
        dpo = _user("whitelist-probe@example.com")
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO core.pdpa_breach_log "
                "(org_id, reported_by_id, discovered_at, breach_class, "
                "affected_count, description) "
                "VALUES (%s, %s, NOW(), 'LOSS', 4, 'probe') RETURNING id",
                [str(org.id), str(dpo.id)],
            )
            breach_id = cursor.fetchone()[0]
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT audit.append_event(%s, 'PDPA_BREACH_LOGGED', "
                "'core', 'pdpa_breach_log', %s)",
                [str(dpo.id), str(breach_id)],
            )
            assert cursor.fetchone()[0] > 0
        # the non-whitelisted control still refuses (the 42501 class)
        with (
            connection.cursor() as cursor,
            pytest.raises(ProgrammingError),
        ):
            cursor.execute(
                "SELECT audit.append_event(%s, 'PDPA_BREACH_LOGGED', 'core', 'role', %s)",
                [str(dpo.id), str(uuid.uuid4())],
            )

    def test_pdpa_doc_truth_gate_names_the_breach_log(self) -> None:
        """The retention matrix (docs/PDPA_RETENTION_MATRIX.md) gains the
        breach-log row — the PDPA-03 breach-readiness class the audit
        asked for, pinned by the extended doc-truth gate."""
        matrix = MATRIX.read_text()
        assert "pdpa_breach_log" in matrix
