"""P157 — the per-org MFA policy (audit 1's M-12): the
`require_mfa_for_roles` organisation setting's enforcement fan-out.

The audit's finding (report 1, M-12, Medium): "MFA is optional
everywhere; no organisation policy can require it for privileged
roles" — the fix text's own wording: "Add an org setting
``require_mfa_for_roles`` enforced at login/refresh and at
``can_file_gst`` seams."

The platform spine P157 builds on (validated at source in the plan's
§0): the P136 login TOTP gate + the P139 passkey branch (the factor
gates that own ENROLLED users), the P150 global privileged-role
enforcement (the seven-CONTROL-flag class + the 14-day
``app_user.mfa_enrolment_deadline`` window, SEAMS only), the P139
grant-seam hard gate (``privileged_mfa_required``), and the P137
step-up window. The knob M-12 adds is the ORG's own policy — the
first API consumer of ``core.organisation_setting`` (the key-value
table staged at the original schema; NO schema rung — the census
HOLDS at 39/129/34).

The contract this file pins (RED first, then GREEN):

- **The login gate**: a factor-less member holding a knob-listed role
  in a knob-on org is refused AFTER the password verdict — the typed
  ``mfa_enrolment_required`` (the P136 no-oracle doctrine: a wrong
  password answers ``invalid_credentials``, never the typed
  escalation) — unless the 14-day enrolment window is ACTIVE (the
  P150 grandfather shape; the deadline is stamped at the policy-save
  seam). Enrolled members ride the P136/P139 branches UNCHANGED; a
  member of a knob-off org is untouched (the zero-regression pin).
- **The refresh gate**: the rotation consults the same condition —
  past-window listed members' refresh refuses with the same typed
  code (a stale session cannot outlive the window).
- **The seam gate**: ``require_step_up``'s factor-less branch, after
  the P150 privileged check, refuses past-window listed actors with
  the ``MfaEnrolmentRequired`` 403 whose ``details`` name the
  enforcing orgs + roles + the enrolment remedy (the refusal IS the
  disclosure); within-window the seam passes (the P150 countdown
  semantics exactly). The P150 precedence pin: a privileged +
  listed actor's refusal carries the P150 shape (no orgs key) — the
  global gate fires first.
- **The grant-seam gate**: granting a knob-listed role in a knob-on
  org to a factor-less member refuses with ``mfa_required_for_role``
  (the P139 ``privileged_mfa_required`` copy class: enroll first,
  then the grant — no deadlock, the member can still log in).
- **The stamping**: the policy save stamps a fresh 14-day window for
  every covered factor-less member whose deadline is NULL or past
  (the re-save rescue); an ACTIVE window is never moved (the
  never-weaken rule); the knob-off save stamps nothing.
- **The bindings query**: the enforcement consult names every
  knob-on org + the listed role the actor holds (the refusal IS the
  disclosure).

Source pins: the gates live in ``auth_service.login_user`` /
``auth_service.refresh_access_token`` /
``mfa_service.require_step_up`` / ``membership_service.
change_member_role``; the service is ``org_policy_service``.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from pathlib import Path

import pytest

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"
MFA_POLICY_FILE = (
    Path(__file__).resolve().parents[2] / "apps/core/services/org_policy_service.py"
)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _user(email: str):
    # P197 in-step (the verified-email gates): VERIFIED by default — the
    # P150 grandfather posture (the unverified rows are the P197 suite's
    # own doctrine).
    from django.utils import timezone as dj_tz

    from apps.core.models import AppUser

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P157 {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),
    )
    user.set_password(_OLD_PW)
    user.save()
    return user


def _role(org, name: str, **flags):
    from apps.core.models import Role

    defaults: dict[str, bool] = {
        "can_view_reports": True,
    }
    defaults.update(flags)
    return Role.objects.create(
        org=org,
        name=name,
        description=f"P157 {name}",
        **defaults,
    )


def _accepted_member(org, user, role):
    from apps.core.models import UserOrganisation

    return UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        invited_at=datetime.now(),
        accepted_at=datetime.now(),
    )


def _org(name: str):
    from apps.core.models import Organisation

    return Organisation.objects.create(
        id=uuid.uuid4(),
        name=name,
        legal_name=f"{name} Pte Ltd",
        uen=f"P157{uuid.uuid4().hex[:6].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=False,
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _knob_on(org, roles: list[str]):
    """The knob row — the raw table shape (RED: the surface does not
    exist yet; the row is the honest substrate)."""
    from apps.core.models import OrganisationSetting

    return OrganisationSetting.objects.create(
        org=org,
        setting_key="require_mfa_for_roles",
        setting_value={"roles": roles},
        description="P157 test knob",
    )


def _deadline(user, value):
    """Set the enrolment deadline directly (the P150 column)."""
    from apps.core.models import AppUser

    AppUser.objects.filter(pk=user.pk).update(mfa_enrolment_deadline=value)


def _enroll_totp(user):
    """The P136 enrollment through the service seam."""
    import pyotp

    from apps.core.services import mfa_service

    secret = mfa_service.begin_enrollment(user, _OLD_PW)["secret"]
    mfa_service.confirm_enrollment(user, pyotp.TOTP(secret).now(), _OLD_PW)
    return secret


def _enroll_passkey(user):
    """The P139 passkey enrollment through the service seam."""
    from apps.core.services import webauthn_service
    from tests.security.software_authenticator import (
        SoftwareAuthenticator,
        b64url_decode,
    )

    authenticator = SoftwareAuthenticator(
        rp_id="localhost", origin="http://localhost:3000", user_id=user.id.bytes
    )
    begin = webauthn_service.begin_registration(user, _OLD_PW)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    payload = authenticator.registration_response(challenge)
    webauthn_service.finish_registration(user, payload, _OLD_PW)


def _substrate(
    email_domain: str, roles: list[str], knob: bool, role_name: str = "Owner"
):
    """A factor-less member + a role the knob may list. The default
    substrate's Owner role is PRIVILEGED (the P150 class); pass a
    non-privileged role_name for the knob-gate tests where the P150
    seam gate must NOT fire first."""
    user = _user(f"p157-{email_domain}@t.sg")
    org = _org(f"P157 {email_domain} org")
    flags = {"can_manage_org": True} if role_name == "Owner" else {"can_view_reports": True}
    role = _role(org, role_name, **flags)
    _accepted_member(org, user, role)
    if knob:
        _knob_on(org, roles)
    return user, org, role


# ---------------------------------------------------------------------------
# the login gate
# ---------------------------------------------------------------------------


class TestTheLoginGate:
    def test_refuses_a_factorless_listed_member_without_a_window(self) -> None:
        from apps.core.services import auth_service
        from common.exceptions import ValidationError

        user, org, _role_row = _substrate("login-null", ["Owner"], knob=True)
        _deadline(user, None)
        with pytest.raises(ValidationError) as err:
            auth_service.login_user(user.email, _OLD_PW)
        assert err.value.code == "mfa_enrolment_required"
        assert org.name in err.value.message, "the refusal names the enforcing org"
        assert "Owner" in err.value.message, "the refusal names the listed role"

    def test_refuses_a_factorless_listed_member_past_window(self) -> None:
        from datetime import timedelta

        from apps.core.services import auth_service
        from common.exceptions import ValidationError

        user, _org, _ = _substrate("login-past", ["Owner"], knob=True)
        from django.utils import timezone as dj_tz

        _deadline(user, dj_tz.now() - timedelta(days=1))
        with pytest.raises(ValidationError) as err:
            auth_service.login_user(user.email, _OLD_PW)
        assert err.value.code == "mfa_enrolment_required"

    def test_passes_within_the_window(self) -> None:
        from datetime import timedelta

        from django.utils import timezone as dj_tz

        from apps.core.services import auth_service

        user, _org, _ = _substrate("login-window", ["Owner"], knob=True)
        _deadline(user, dj_tz.now() + timedelta(days=5))
        actor, tokens = auth_service.login_user(user.email, _OLD_PW)
        assert actor.pk == user.pk
        assert "access" in tokens

    def test_the_refusal_never_leaks_the_password_verdict(self) -> None:
        from apps.core.services import auth_service
        from common.exceptions import ValidationError

        user, _org, _ = _substrate("login-oracle", ["Owner"], knob=True)
        _deadline(user, None)
        with pytest.raises(ValidationError) as err:
            auth_service.login_user(user.email, "definitely-wrong")
        assert err.value.code == "invalid_credentials", (
            "the gate sits AFTER the password verdict — a wrong password must "
            "answer invalid_credentials, never the typed escalation (the P141 "
            "no-oracle doctrine)"
        )

    def test_a_totp_enrolled_member_rides_the_p136_branch(self) -> None:
        import pyotp

        from apps.core.services import auth_service
        from common.exceptions import ValidationError

        user, _org, _ = _substrate("login-totp", ["Owner"], knob=True)
        _deadline(user, None)
        secret = _enroll_totp(user)
        # no code → the P136 mfa_required (NOT the enrolment refusal)
        with pytest.raises(ValidationError) as err:
            auth_service.login_user(user.email, _OLD_PW)
        assert err.value.code == "mfa_required"
        # the correct code completes (the NEXT timestep's code — the
        # enrollment ceremony consumed the current step's counter)
        import time

        next_step = (int(time.time() // 30) + 1) * 30
        actor, _tokens = auth_service.login_user(
            user.email, _OLD_PW, pyotp.TOTP(secret).at(next_step)
        )
        assert actor.pk == user.pk

    def test_a_passkey_member_gets_the_webauthn_branch(self) -> None:
        from apps.core.services import auth_service
        from common.exceptions import ValidationError

        user, _org, _ = _substrate("login-passkey", ["Owner"], knob=True)
        _deadline(user, None)
        _enroll_passkey(user)
        with pytest.raises(ValidationError) as err:
            auth_service.login_user(user.email, _OLD_PW)
        assert err.value.code == "webauthn_required"

    def test_a_member_of_a_knob_off_org_is_unaffected(self) -> None:
        from apps.core.services import auth_service

        user, _org, _ = _substrate("login-knoboff", ["Owner"], knob=False)
        _deadline(user, None)
        actor, _tokens = auth_service.login_user(user.email, _OLD_PW)
        assert actor.pk == user.pk


# ---------------------------------------------------------------------------
# the refresh gate
# ---------------------------------------------------------------------------


class TestTheRefreshGate:
    def _tokens_for(self, user):
        from apps.core.services import auth_service

        _, tokens = auth_service.login_user(user.email, _OLD_PW)
        return tokens["refresh"]

    def test_refuses_a_past_window_listed_member(self) -> None:
        from datetime import timedelta

        from django.utils import timezone as dj_tz

        from apps.core.services import auth_service
        from common.exceptions import ValidationError

        user, _org, _ = _substrate("refresh-past", ["Owner"], knob=True)
        _deadline(user, dj_tz.now() + timedelta(days=5))
        refresh = self._tokens_for(user)
        _deadline(user, dj_tz.now() - timedelta(days=1))
        with pytest.raises(ValidationError) as err:
            auth_service.refresh_access_token(refresh)
        assert err.value.code == "mfa_enrolment_required"

    def test_passes_within_the_window(self) -> None:
        from datetime import timedelta

        from django.utils import timezone as dj_tz

        from apps.core.services import auth_service

        user, _org, _ = _substrate("refresh-window", ["Owner"], knob=True)
        _deadline(user, dj_tz.now() + timedelta(days=5))
        refresh = self._tokens_for(user)
        tokens = auth_service.refresh_access_token(refresh)
        assert "access" in tokens and "refresh" in tokens

    def test_a_knob_off_member_mints_freely(self) -> None:
        from apps.core.services import auth_service

        user, _org, _ = _substrate("refresh-knoboff", ["Owner"], knob=False)
        _deadline(user, None)
        refresh = self._tokens_for(user)
        tokens = auth_service.refresh_access_token(refresh)
        assert "access" in tokens


# ---------------------------------------------------------------------------
# the seam gate (require_step_up's factor-less branch)
# ---------------------------------------------------------------------------


class TestTheSeamGate:
    def test_refuses_a_past_window_listed_actor_with_the_disclosure(self) -> None:
        from datetime import timedelta

        from django.utils import timezone as dj_tz

        from apps.core.services import mfa_service
        from common.exceptions import MfaEnrolmentRequired

        user, org, _ = _substrate("seam-past", ["Clerk"], knob=True, role_name="Clerk")
        _deadline(user, dj_tz.now() - timedelta(days=1))
        with pytest.raises(MfaEnrolmentRequired) as err:
            mfa_service.require_step_up(user.id, scope="filing")
        assert "filing" in err.value.details.get("scope", "")
        orgs = err.value.details.get("orgs")
        assert orgs == [
            {"name": org.name, "role": "Clerk"}
        ], "the details name every enforcing org + the listed role"
        assert "/api/v1/auth/mfa/" in str(
            err.value.details.get("enrolment", "")
        )

    def test_passes_within_the_window(self) -> None:
        from datetime import timedelta

        from django.utils import timezone as dj_tz

        from apps.core.services import mfa_service

        user, _org, _ = _substrate("seam-window", ["Clerk"], knob=True, role_name="Clerk")
        _deadline(user, dj_tz.now() + timedelta(days=5))
        assert mfa_service.require_step_up(user.id, scope="filing") is None

    def test_the_p150_precedence_pin(self) -> None:
        """A PRIVILEGED + listed actor past-window: the P150 global gate
        fires FIRST — the details carry the P150 shape (the enrolment
        scope + deadline, NO orgs key)."""
        from apps.core.services import mfa_service
        from common.exceptions import MfaEnrolmentRequired

        user, _org, _ = _substrate("seam-p150", ["Owner"], knob=True)
        _deadline(user, None)
        with pytest.raises(MfaEnrolmentRequired) as err:
            mfa_service.require_step_up(user.id, scope="filing")
        assert "orgs" not in err.value.details, (
            "the P150 privileged gate owns the refusal for the privileged "
            "class — the knob gate is never reached"
        )

    def test_the_knob_off_seam_stays_silent(self) -> None:
        from apps.core.services import mfa_service

        user, _org, _ = _substrate("seam-knoboff", ["Clerk"], knob=False, role_name="Clerk")
        _deadline(user, None)
        assert mfa_service.require_step_up(user.id, scope="filing") is None


# ---------------------------------------------------------------------------
# the grant-seam gate (change_member_role)
# ---------------------------------------------------------------------------


class TestTheGrantSeam:
    def _target(self, org, email_domain, role_name="Clerk"):
        target = _user(f"p157-{email_domain}@t.sg")
        _accepted_member(org, target, _role(org, f"seed-{email_domain}"))
        return target

    def test_granting_a_listed_role_to_a_factorless_member_refuses(self) -> None:
        from apps.core.models import Role
        from apps.core.services import membership_service
        from common.exceptions import ValidationError

        user, org, _ = _substrate("grant-refuse", ["Bookkeeper"], knob=True)
        target = self._target(org, "target-refuse")
        role = Role.objects.create(
            org=org,
            name="Bookkeeper",
            description="P157",
            can_create_invoices=True,
        )
        membership = target.organisation_memberships.get(org=org)
        with pytest.raises(ValidationError) as err:
            membership_service.change_member_role(
                org, membership, role.id, actor=None
            )
        assert err.value.code == "mfa_required_for_role"
        assert "Bookkeeper" in err.value.message
        assert "two-factor" in err.value.message, "the remedy rides the message"

    def test_granting_an_unlisted_role_passes(self) -> None:
        from apps.core.services import membership_service

        user, org, _ = _substrate("grant-unlisted", ["Accountant"], knob=True)
        target = self._target(org, "target-unlisted")
        role = _role(org, "Viewer")
        membership = target.organisation_memberships.get(org=org)
        updated = membership_service.change_member_role(
            org, membership, role.id, actor=None
        )
        assert updated.role_id == role.id

    def test_granting_a_listed_role_to_an_enrolled_member_passes(self) -> None:
        from apps.core.models import Role
        from apps.core.services import membership_service

        user, org, _ = _substrate("grant-enrolled", ["Bookkeeper"], knob=True)
        target = self._target(org, "target-enrolled")
        _enroll_totp(target)
        role = Role.objects.create(
            org=org,
            name="Bookkeeper",
            description="P157",
            can_create_invoices=True,
        )
        membership = target.organisation_memberships.get(org=org)
        updated = membership_service.change_member_role(
            org, membership, role.id, actor=None
        )
        assert updated.role_id == role.id

    def test_granting_in_a_knob_off_org_passes(self) -> None:
        from apps.core.models import Role
        from apps.core.services import membership_service

        user, org, _ = _substrate("grant-knoboff", ["Bookkeeper"], knob=False)
        target = self._target(org, "target-knoboff")
        role = Role.objects.create(
            org=org,
            name="Bookkeeper",
            description="P157",
            can_create_invoices=True,
        )
        membership = target.organisation_memberships.get(org=org)
        updated = membership_service.change_member_role(
            org, membership, role.id, actor=None
        )
        assert updated.role_id == role.id


# ---------------------------------------------------------------------------
# the stamping (the save-time grandfather)
# ---------------------------------------------------------------------------


class TestTheStamping:
    def test_the_save_stamps_a_fresh_window_for_covered_factorless_members(self) -> None:
        from datetime import timedelta

        from django.utils import timezone as dj_tz

        from apps.core.services import org_policy_service

        user, org, _ = _substrate("stamp-fresh", ["Owner"], knob=True)
        _deadline(user, None)
        stamped = org_policy_service.stamp_enrolment_windows(org, ["Owner"])
        assert stamped == 1
        user.refresh_from_db()
        remaining = user.mfa_enrolment_deadline - dj_tz.now()
        assert timedelta(days=13) < remaining <= timedelta(days=14)

    def test_an_active_window_is_never_moved(self) -> None:
        from datetime import timedelta

        from django.utils import timezone as dj_tz

        from apps.core.services import org_policy_service

        user, org, _ = _substrate("stamp-active", ["Owner"], knob=True)
        earlier = dj_tz.now() + timedelta(days=5)
        _deadline(user, earlier)
        stamped = org_policy_service.stamp_enrolment_windows(org, ["Owner"])
        assert stamped == 0, "an ACTIVE window keeps its EARLIER date (never weakened)"
        user.refresh_from_db()
        assert abs((user.mfa_enrolment_deadline - earlier).total_seconds()) < 5

    def test_the_past_window_rescue_restamps(self) -> None:
        from datetime import timedelta

        from django.utils import timezone as dj_tz

        from apps.core.services import org_policy_service

        user, org, _ = _substrate("stamp-rescue", ["Owner"], knob=True)
        _deadline(user, dj_tz.now() - timedelta(days=1))
        stamped = org_policy_service.stamp_enrolment_windows(org, ["Owner"])
        assert stamped == 1, "the re-save rescue: a past window is re-stamped"
        user.refresh_from_db()
        assert user.mfa_enrolment_deadline > dj_tz.now()

    def test_the_enrolled_member_is_not_stamped(self) -> None:
        from apps.core.services import org_policy_service

        user, org, _ = _substrate("stamp-enrolled", ["Owner"], knob=True)
        _deadline(user, None)
        _enroll_totp(user)
        stamped = org_policy_service.stamp_enrolment_windows(org, ["Owner"])
        assert stamped == 0, "an enrolled member needs no window"

    def test_the_knob_off_list_stamps_nothing(self) -> None:
        from apps.core.services import org_policy_service

        user, org, _ = _substrate("stamp-empty", ["Owner"], knob=True)
        _deadline(user, None)
        assert org_policy_service.stamp_enrolment_windows(org, []) == 0
        user.refresh_from_db()
        assert user.mfa_enrolment_deadline is None


# ---------------------------------------------------------------------------
# the bindings query (the refusal IS the disclosure)
# ---------------------------------------------------------------------------


class TestTheBindings:
    def test_names_every_enforcing_org_and_the_listed_role(self) -> None:
        from apps.core.services import org_policy_service

        user = _user("p157-bindings@t.sg")
        org_a = _org("P157 Bindings A")
        org_b = _org("P157 Bindings B")
        role_owner = _role(org_a, "Owner", can_manage_org=True)
        role_view = _role(org_b, "Viewer")
        _accepted_member(org_a, user, role_owner)
        _accepted_member(org_b, user, role_view)
        _knob_on(org_a, ["Owner"])
        _knob_on(org_b, ["Accountant"])  # b's knob does not list the user's role

        bindings = org_policy_service.enforced_mfa_bindings(user.pk)
        assert bindings == [{"org_id": org_a.id, "org_name": org_a.name, "role": "Owner"}]

    def test_empty_without_a_knob_row(self) -> None:
        from apps.core.services import org_policy_service

        user = _user("p157-bindings-off@t.sg")
        org = _org("P157 Bindings Off")
        _accepted_member(org, user, _role(org, "Owner", can_manage_org=True))
        assert org_policy_service.enforced_mfa_bindings(user.pk) == []


# ---------------------------------------------------------------------------
# the source pins (the gates live where the plan says)
# ---------------------------------------------------------------------------


class TestTheSourcePins:
    def test_the_service_module_exists_with_the_knob_key(self) -> None:
        source = MFA_POLICY_FILE.read_text()
        assert 'MFA_POLICY_KEY = "require_mfa_for_roles"' in source
        assert "mfa_enrolment_required" in source
        assert "stamp_enrolment_windows" in source

    def test_the_gates_live_in_the_named_seams(self) -> None:
        backend_root = MFA_POLICY_FILE.parents[3]
        login = (backend_root / "apps/core/services/auth_service.py").read_text()
        assert "gate_login_enrolment" in login, "the login + refresh consult"
        seam = (backend_root / "apps/core/services/mfa_service.py").read_text()
        assert "gate_seam_enrolment" in seam, "the require_step_up factor-less branch"
        grant = (
            backend_root / "apps/core/services/membership_service.py"
        ).read_text()
        assert "grant_refusal_if_listed_and_factorless" in grant, (
            "the change_member_role call site (the typed refusal itself "
            "lives in the policy service)"
        )
        service = MFA_POLICY_FILE.read_text()
        assert "mfa_required_for_role" in service, "the grant-seam typed code"
