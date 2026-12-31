"""P150 / Leg A — the privileged-seam MFA enforcement (audit 2's H-01,
the register's #1: "the single largest residual authentication risk").

The residual (confirmed at source at ``1108fe55``): the P139 escalation
seam already refuses a factor-less member escalated into the
privileged class (the typed ``privileged_mfa_required``), and the seven
CONTROL flags + ``Role.is_privileged`` exist — but the factor-less
actor who ALREADY holds a privileged role (the org-creation bootstrap
Owner — the Owner role carries every flag — or a grandfathered
pre-P139 membership) passes every sensitive seam silently
(``require_step_up``'s factor-less early return). A phished password
yields fraudulent filing and payments with no further challenge.

The fix (the audit's own shape, on the P149 sid plumbing):
``core.app_user.mfa_enrolment_deadline`` — the 14-day grandfather
stamp; the gate's factor-less path gains the privileged check: a
privileged factor-less actor past the deadline (or without one) gets
the typed ``MfaEnrolmentRequired`` refusal whose details carry the
enrolment remedy; within the window the actor passes (the countdown);
the unprivileged creation tier stays silent (the zero-regression
contract).
"""

import re
import uuid
from datetime import timedelta
from pathlib import Path

import pytest
from django.utils import timezone

from apps.core.models import AppUser, Organisation, Role, UserOrganisation
from apps.core.services import mfa_service
from common.exceptions import MfaEnrolmentRequired

pytestmark = pytest.mark.django_db


def _user(email: str) -> AppUser:
    # P197 in-step (the verified-email gates): VERIFIED by default — the
    # P150 grandfather posture (the org-creation/refresh gates).
    from django.utils import timezone as dj_tz

    user = AppUser.objects.create(
        id=uuid.uuid4(), email=email, full_name=f"P150 {email}", is_active=True,
        email_verified_at=dj_tz.now(),
    )
    user.set_password("testpassword123")
    user.save()
    return user


def _privileged_role(org: Organisation, name: str = "Owner") -> Role:
    return Role.objects.create(
        org=org,
        name=name,
        can_manage_org=True,
        can_manage_users=True,
        can_approve_invoices=True,
        can_void_invoices=True,
        can_manage_banking=True,
        can_file_gst=True,
        can_export_data=True,
    )


def _unprivileged_role(org: Organisation) -> Role:
    return Role.objects.create(
        org=org,
        name="Bookkeeper",
        can_create_invoices=True,
        can_create_journals=True,
        can_view_reports=True,
    )


def _member(user: AppUser, role: Role) -> UserOrganisation:
    return UserOrganisation.objects.create(
        user=user, org=role.org, role=role, is_default=True, accepted_at=timezone.now()
    )


def _org(name: str) -> Organisation:
    """A bare org — the role container (no GST registration: the
    fixture needs no gst_reg_number/date pair for the DB CHECK)."""
    return Organisation.objects.create(name=name, uen=f"UEN-{name[:8]}")


class TestTheEnrolmentGateP150:
    def test_the_factorless_privileged_actor_is_refused(self) -> None:
        """THE fix: a privileged role-holder with no second factor is
        refused at the sensitive seam with the typed
        ``mfa_enrolment_required`` (the audit's own code name) — no
        more single-factor filing/payments for the control class."""
        user = _user("privileged-nofactor@p150.test")
        _member(user, _privileged_role(_org("h01-refuse")))
        with pytest.raises(MfaEnrolmentRequired):
            mfa_service.require_step_up(user.id, scope="filing")

    def test_the_grandfather_window_passes(self) -> None:
        """The 14-day enrolment window: the grandfathered privileged
        actor passes while the deadline is in the future (the
        countdown — the enrolment demand comes at expiry)."""
        user = _user("privileged-grace@p150.test")
        _member(user, _privileged_role(_org("h01-grace")))
        AppUser.objects.filter(pk=user.pk).update(
            mfa_enrolment_deadline=timezone.now() + timedelta(days=7)
        )
        mfa_service.require_step_up(user.id, scope="filing")  # silent in-window

    def test_the_unprivileged_factorless_actor_stays_silent(self) -> None:
        """The zero-regression contract: the creation tier (invoices /
        journals / reports — NOT the control class) is never forced
        into MFA; the audit's own scoping."""
        user = _user("bookkeeper-nofactor@p150.test")
        _member(user, _unprivileged_role(_org("h01-quiet")))
        mfa_service.require_step_up(user.id, scope="filing")  # silent

    def test_the_elapsed_deadline_refuses(self) -> None:
        """Past the 14-day window the grandfather ends — the refusal
        (the enrolment demand) replaces the silent pass."""
        user = _user("privileged-elapsed@p150.test")
        _member(user, _privileged_role(_org("h01-elapsed")))
        AppUser.objects.filter(pk=user.pk).update(
            mfa_enrolment_deadline=timezone.now() - timedelta(days=1)
        )
        with pytest.raises(MfaEnrolmentRequired):
            mfa_service.require_step_up(user.id, scope="payments")

    def test_the_refusal_carries_the_remedy(self) -> None:
        """The typed envelope IS the disclosure: the details carry the
        scope + the remaining window (when one exists) — the client
        renders the enrolment prompt straight from them."""
        user = _user("privileged-details@p150.test")
        _member(user, _privileged_role(_org("h01-details")))
        AppUser.objects.filter(pk=user.pk).update(
            mfa_enrolment_deadline=timezone.now() - timedelta(days=1)
        )
        with pytest.raises(MfaEnrolmentRequired) as excinfo:
            mfa_service.require_step_up(user.id, scope="role_grants")
        # the refusal IS the disclosure: the scope + the enrolment
        # remedy ride details (the client renders the prompt from them)
        assert excinfo.value.details["scope"] == "role_grants"
        assert excinfo.value.details["enrolment"] == "/api/v1/auth/mfa/"

    def test_the_factor_holding_privileged_actor_rides_the_sid_window(self) -> None:
        """The P149 semantics are UNCHANGED for the enrolled actor:
        the stamp + the sid must match (a privileged user with a
        factor never sees the enrolment gate)."""
        from apps.core.models import TotpDevice

        user = _user("privileged-factor@p150.test")
        _member(user, _privileged_role(_org("h01-factor")))
        TotpDevice.objects.create(
            user=user, secret="seed", confirmed_at=timezone.now()
        )
        AppUser.objects.filter(pk=user.pk).update(
            mfa_step_up_at=timezone.now(),
            mfa_step_up_sid="sid-a",
            # P202 in-step: the filing scope rides the stamp — the
            # crown jewel demands its own window (the R5-I2 triple).
            mfa_step_up_scope="filing",
        )
        mfa_service.require_step_up(user.id, scope="filing", sid="sid-a")
        from common.exceptions import MfaStepUpRequired

        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(user.id, scope="filing", sid="sid-b")


class TestTheBootstrapSeedingP150:
    def test_the_org_creation_stamps_the_deadline(self) -> None:
        """The org-creation bootstrap: the brand-new Owner (factor-less
        by construction — a brand-new user cannot have a second factor
        yet) gets the 14-day enrolment window stamped at grant time."""
        from apps.core.services.organisation_service import create_organisation

        user = _user("bootstrap-owner@p150.test")
        create_organisation(user=user, name="Bootstrap Org")
        user.refresh_from_db()
        assert user.mfa_enrolment_deadline is not None, (
            "the bootstrap stamps the enrolment deadline"
        )
        remaining = user.mfa_enrolment_deadline - timezone.now()
        assert timedelta(days=13) < remaining <= timedelta(days=14)


class TestTheRungSourceGatesP150:
    def test_the_model_carries_the_deadline_column(self) -> None:
        model = (Path("apps/core/models/app_user.py")).read_text(encoding="utf-8")
        assert "mfa_enrolment_deadline" in model, "the model column"

    def test_the_gate_asks_the_privileged_class(self) -> None:
        svc = (Path("apps/core/services/mfa_service.py")).read_text(encoding="utf-8")
        gate = re.search(
            r"def require_step_up.*?(?=\ndef |\Z)", svc, re.S
        ).group(0)
        assert "privileged" in gate, "the gate's factor-less path checks the class"
        helper = re.search(
            r"def _gate_privileged_enrolment.*?(?=\ndef |\Z)", svc, re.S
        ).group(0)
        assert "MfaEnrolmentRequired" in helper, "the typed refusal"

    def test_the_schema_rung_carries_the_column(self) -> None:
        sql = (Path("database_schema.sql")).read_text(encoding="utf-8")
        assert "mfa_enrolment_deadline" in sql, "the v1.2.39 column"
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
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in sql, "the header bump"
