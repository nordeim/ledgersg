"""P132 / audit-2 M-02: the emit classification table + the critical
flips (RED-first).

The audit's finding: "App audit emit stays fail-open for non-critical
rows (partially remediated) … full call-site classification not
re-verified here … Fix: publish the classification table, default new
security-adjacent emissions to ``critical=True``, metric/alert on all
emit failures."

The P126 leg made the membership emissions critical (the audit's "role
changes"). This leg extends the doctrine to the remaining
SECURITY-ADJACENT sites the census found — every one a
privilege-granting, destructive, or compliance-mandated mutation:

- **the PDPA emissions** (consent grant/withdraw, subject-access,
  erasure) — an un-audited erase is exactly the PDPA accountability
  gap the s24 story forbids: the helper drops its swallow and passes
  ``critical=True`` (every call site sits inside an atomic block);
- **the breach-log emissions** — the breach record and its audit row
  become atomic (``log_breach`` wraps both in one atomic block);
- **the email-invitation pair** — the invitation issue and the claim's
  membership row are privilege grants (the same class the P126
  membership leg classified).

The observability emissions stay fail-open BY DESIGN (the
``_emit_auth_audit`` login contract — a failed login audit must never
break the login; the banking emissions — the P131 DB triggers cover
those tables, the app row is observability on top; the Peppol ACK —
the state change persists, the trail row is the copy). The full
census + the classes + the failure semantics are published as
DEPLOYMENT §12.7 (the classification table); the alerting convention
(the audit's "metric/alert" leg, in a tree with no metrics seam) is
the documented log-keyed pattern: alert on the structured marker
``"audit emission failed"`` (ERROR = a critical emission rolled a
mutation back; WARNING = an observability row was dropped).
"""

from __future__ import annotations

import uuid as _uuid
from pathlib import Path
from unittest import mock

import pytest
from django.utils import timezone

from apps.core.models import (
    AppUser,
    AuditEventLog,
    Contact,
    EmailInvitation,
    Organisation,
    PdpaBreachLog,
    Role,
    UserOrganisation,
)

pytestmark = pytest.mark.django_db

REPO_ROOT = Path(__file__).resolve().parents[4]
DEPLOYMENT = REPO_ROOT / "docs" / "DEPLOYMENT.md"


def _org(name: str = "Emit Class Org") -> Organisation:
    return Organisation.objects.create(
        name=f"{name} {_uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        uen=f"T18LL{_uuid.uuid4().hex[:8].upper()}",
    )


def _contact(org: Organisation) -> Contact:
    return Contact.objects.create(
        org=org,
        contact_type="CUSTOMER",
        name="Emit Class Contact",
        email=f"ec_{_uuid.uuid4().hex[:8]}@example.com",
    )


def _user(tag: str = "u") -> AppUser:
    return AppUser.objects.create(
        id=_uuid.uuid4(),
        email=f"p132{tag}_{_uuid.uuid4().hex[:8]}@example.com",
        full_name=f"P132 {tag}",
        is_active=True,
    )


def _membership(org, user, role_flags=None) -> UserOrganisation:
    role = Role.objects.create(
        org=org, name=f"r{_uuid.uuid4().hex[:6]}", **(role_flags or {})
    )
    return UserOrganisation.objects.create(
        org=org, user=user, role=role, is_default=True,
        invited_at=timezone.now(), accepted_at=timezone.now(),
    )


def _invite_payload(org, invited_by) -> dict:
    return {
        "org": org,
        "invited_by": invited_by,
        "email": f"inv{_uuid.uuid4().hex[:8]}@example.com",
    }


# ---------------------------------------------------------------------------
# 1. the critical flips — the fail-closed chain per site
# ---------------------------------------------------------------------------


class TestThePdpaEmissionsFlip:
    def test_a_failed_pdpa_emission_rolls_the_consent_back(
        self,
    ) -> None:
        """THE flip row: a consent grant whose audit row cannot land
        does NOT happen — the helper re-raises (the swallow is gone)
        and the caller's atomic block rolls the record back."""
        from apps.core.services import pdpa_service

        org = _org()
        contact = _contact(org)
        user = _user("pdpa")

        with (
            mock.patch.object(
                AuditEventLog,
                "emit",
                side_effect=RuntimeError("append_event down (P132 test)"),
            ) as emit_mock,
            pytest.raises(RuntimeError, match="append_event down"),
        ):
            pdpa_service.ConsentService.grant_consent(
                org.id,
                contact.id,
                user_id=user.id,
                channel="EMAIL",
            )

        assert emit_mock.call_args_list, "the emission fired"
        # the consent grant rolled back with its audit row — no live
        # consent record for the (contact, purpose, channel) survives
        from apps.core.models import ConsentRecord

        assert not ConsentRecord.objects.filter(
            contact_id=contact.id, purpose="MARKETING", channel="EMAIL"
        ).exists(), "the consent grant must roll back with its audit row"

    def test_the_pdpa_helper_requests_critical(self) -> None:
        """The helper contract: the emission is requested fail-closed."""
        from apps.core.services import pdpa_service

        org = _org()
        contact = _contact(org)
        user = _user("pdpb")

        with mock.patch.object(
            AuditEventLog, "emit", return_value=1
        ) as emit_mock:
            pdpa_service.ConsentService.grant_consent(
                org.id, contact.id, user_id=user.id, channel="EMAIL"
            )
        assert any(
            call.kwargs.get("critical") is True
            for call in emit_mock.call_args_list
        ), "the PDPA emission must be critical=True"


class TestTheBreachEmissionsFlip:
    def test_a_failed_breach_emission_rolls_the_record_back(self) -> None:
        """The breach record and its audit row are atomic — a breach
        that cannot be audited does not land."""
        from apps.core.services import breach_log_service

        org = _org()
        actor = _user("br")

        with (
            mock.patch.object(
                AuditEventLog,
                "emit",
                side_effect=RuntimeError("append_event down (P132 test)"),
            ) as emit_mock,
            pytest.raises(RuntimeError, match="append_event down"),
        ):
            breach_log_service.log_breach(
                org.id,
                actor_user=actor,
                payload={
                    "discovered_at": timezone.now(),
                    "breach_class": "LOSS",
                    "affected_count": 1,
                    "description": "P132 test breach",
                    "containment_action": "",
                },
            )

        assert emit_mock.call_args_list
        assert not PdpaBreachLog.objects.filter(org=org).exists(), (
            "the breach record must roll back with its audit row"
        )

    def test_the_breach_helper_requests_critical(self) -> None:
        from apps.core.services import breach_log_service

        org = _org()
        actor = _user("br2")

        with mock.patch.object(
            AuditEventLog, "emit", return_value=1
        ) as emit_mock:
            breach_log_service.log_breach(
                org.id,
                actor_user=actor,
                payload={
                    "discovered_at": timezone.now(),
                    "breach_class": "LOSS",
                    "affected_count": 1,
                    "description": "P132 test breach 2",
                    "containment_action": "",
                },
            )
        assert any(
            call.kwargs.get("critical") is True
            for call in emit_mock.call_args_list
        )


class TestTheInvitationEmissionsFlip:
    def test_a_failed_invitation_emission_rolls_the_invite_back(self) -> None:
        """The invitation is a privilege grant — the issue whose audit
        row cannot land does not happen."""
        from apps.core.services import email_invitation_service

        org = _org()
        inviter = _user("inv")
        _membership(org, inviter, {"can_manage_users": True})
        role = Role.objects.create(org=org, name=f"m{_uuid.uuid4().hex[:6]}")

        with (
            mock.patch.object(
                AuditEventLog,
                "emit",
                side_effect=RuntimeError("append_event down (P132 test)"),
            ) as emit_mock,
            pytest.raises(RuntimeError, match="append_event down"),
        ):
            email_invitation_service.invite_unregistered(
                org=org,
                invited_by=inviter,
                email=f"x{_uuid.uuid4().hex[:8]}@example.com",
                role_id=role.id,
            )

        assert emit_mock.call_args_list
        assert not EmailInvitation.objects.filter(org=org).exists(), (
            "the invitation must roll back with its audit row"
        )

    def test_the_invitation_emission_requests_critical(self) -> None:
        from apps.core.services import email_invitation_service

        org = _org()
        inviter = _user("inv2")
        _membership(org, inviter, {"can_manage_users": True})
        role = Role.objects.create(org=org, name=f"m2{_uuid.uuid4().hex[:6]}")

        with mock.patch.object(
            AuditEventLog, "emit", return_value=1
        ) as emit_mock:
            email_invitation_service.invite_unregistered(
                org=org,
                invited_by=inviter,
                email=f"y{_uuid.uuid4().hex[:8]}@example.com",
                role_id=role.id,
            )
        assert any(
            call.kwargs.get("critical") is True
            for call in emit_mock.call_args_list
        )


class TestTheObservabilityEmissionsStayFailOpen:
    def test_the_auth_emission_still_swallows(self, test_user) -> None:
        """The classification's documented fail-open row: the auth
        LOGIN emissions keep the loud-swallow contract — a failed login
        audit must never break the login."""
        from rest_framework.test import APIRequestFactory

        from apps.core.views.auth import _emit_auth_audit

        request = APIRequestFactory().post(
            "/api/v1/auth/login/", {}, REMOTE_ADDR="192.0.2.9"
        )
        with mock.patch.object(
            AuditEventLog,
            "emit",
            side_effect=RuntimeError("append_event down (P132 test)"),
        ):
            _emit_auth_audit(test_user, "LOGIN", request)  # no raise

    def test_the_default_emit_contract_still_swallows(self) -> None:
        """The classification's other documented fail-open row: the
        banking/Peppol emissions ride the DEFAULT (non-critical) emit
        contract — the P126 loud-swallow pin, re-proven here for the
        classification's own gate."""
        with mock.patch(
            "apps.core.models.audit_event_log.connection.cursor",
            side_effect=RuntimeError("append_event down"),
        ):
            result = AuditEventLog.emit(
                user_id=None,
                action="UPDATE",
                entity_schema="banking",
                entity_table="payment",
                entity_id=None,
            )
        assert result is None, "the default (observability) contract holds"


# ---------------------------------------------------------------------------
# 2. the classification table — the published census
# ---------------------------------------------------------------------------


class TestTheClassificationTable:
    def test_the_deployment_carries_the_classification_section(self) -> None:
        doc = DEPLOYMENT.read_text(encoding="utf-8")
        assert "12.7" in doc, "DEPLOYMENT §12.7 must exist"
        assert "emit classification" in doc.lower(), (
            "the classification table's section must be findable by name"
        )

    def test_the_table_classifies_the_census_sites(self) -> None:
        doc = DEPLOYMENT.read_text(encoding="utf-8")
        # the critical classes: membership (P126) + the P132 flips
        for marker in (
            "pdpa_service",
            "breach_log_service",
            "email_invitation_service",
            "membership_service",
        ):
            assert marker in doc, (
                f"the classification table must name {marker}"
            )
        # the observability classes + the alerting convention
        assert "audit emission failed" in doc, (
            "the alerting convention must name the log marker"
        )

    def test_the_default_rule_for_new_emissions(self) -> None:
        doc = DEPLOYMENT.read_text(encoding="utf-8")
        assert "critical=True" in doc, (
            "the default rule for NEW security-adjacent emissions must be "
            "published (the audit's own ask)"
        )
