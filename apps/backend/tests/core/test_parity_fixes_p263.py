"""P263 TDD module (Waves C/D/E) — the MFA step-up replay parity, the
refresh fence's else-branch atomicity, the org list's active filter,
and the dashboard's degraded state (the 2026-12-19 audit cohort's
MFA-01/AUDIT-M02/L03-H02/M06(r12) family).

The validated bugs (this sandbox, source-confirmed):

1. **C — the step-up replay divergence.** Login (mfa_service.py:921)
   delegates to ``_replay_refused`` (the P253 skipped-window
   availability exception); ``step_up`` (:1024) still pre-checks
   ``matched <= device.last_used_counter`` directly — a +1-skew
   login pins above the current window and the SAME legitimate
   current-window code that login would accept is refused at step-up
   for up to ~30 s. And a SECOND consecutive future jump never
   re-stamps (``is_future_jump`` requires ``skipped_window_start is
   None``) — the newly jumped-over window's code loses its one-shot.
2. **D1 — the refresh fence's else-branch.** The non-ATOMIC else arm
   closes its ``transaction.atomic()`` BEFORE the ``SessionRevoke``
   read — outside the middleware's outer ATOMIC the transaction-local
   ``app.current_user_id`` is gone, so FORCE RLS reads 0 rows as
   ``ledgersg_app`` (the fence silently opens outside ATOMIC
   requests).
3. **D2 — the org list.** ``GET /organisations/`` filters membership
   only — deactivated (``is_active=False``) audit/test orgs ride
   every member's list.
4. **E1 — the dashboard fail-open.** The broad except returns the
   EMPTY dashboard with ``gst_threshold_status: "SAFE"`` — a
   computation failure is indistinguishable from a healthy nil
   position (never a SAFE zero over a broken query).

The plan: ``docs/REMEDIATION_PLAN_2026-12-19_P263.md`` §2 Waves C/D/E.
"""

from __future__ import annotations

import ast
import time
import uuid
from pathlib import Path
from typing import Any

import pytest

from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

STEP = 30  # the TOTP step (mfa_service.TOTP_STEP)


def _totp_for(secret: str) -> Any:
    import pyotp

    return pyotp.TOTP(secret)  # noqa: DOC201 — the probe helper


def _code_at_window(secret: str, counter: int) -> str:
    """The code for an absolute timestep counter (pyotp's .at takes
    the unix timestamp — counter * step)."""
    import pyotp

    code: str = str(pyotp.TOTP(secret).at(counter * STEP))
    return code


def _armed_user(email: str) -> tuple[AppUser, str]:
    from apps.core.services import mfa_service

    user = AppUser.objects.create(
        email=email,
        full_name="P263 Mfa Probe",
        is_active=True,
    )
    user.set_password("p263-mfa-probe-pass")
    user.save()
    from django.utils import timezone

    user.email_verified_at = timezone.now()
    user.save(update_fields=["email_verified_at"])
    secret = mfa_service.begin_enrollment(user, "p263-mfa-probe-pass")["secret"]
    code = _totp_for(secret).now()
    mfa_service.confirm_enrollment(user, code, "p263-mfa-probe-pass")
    return user, secret


class TestStepUpReplayParityP263:
    """C — one clock/replay policy across every TOTP arm (the clocks
    are driven through mfa_service's own ``time`` seam — the codes via
    pyotp's absolute-timestamp ``.at``)."""

    def test_c1_the_skipped_window_code_passes_step_up(self) -> None:
        """The MFA-01 exhibit: a +1-skew login (accepted) pins above
        the current window; the holder's CURRENT-window code must
        then open the step-up window too (login would accept it —
        one policy, both arms)."""
        from unittest.mock import patch

        from apps.core.services import mfa_service

        user, secret = _armed_user("p263-c1@ledgersg.example")
        base = int(time.time())
        with patch("apps.core.services.mfa_service.time.time", return_value=float(base)):
            future_code = _code_at_window(secret, base // STEP + 1)
            mfa_service.verify_login_code(user, future_code)
            device = user.totp_devices.get()
            assert device.skipped_window_start is not None

            # the CURRENT window's own code — refused at step-up
            # pre-P263 (the raw counter pre-check)
            current_code = _code_at_window(secret, base // STEP)
            result = mfa_service.step_up(user, current_code, sid="p263-c1-sid")
            assert "step_up_expires_at" in result, (
                "P263 c1 RED: the skipped-window code that LOGIN "
                "accepts must open the step-up window too (one "
                "policy, both arms)"
            )

    def test_c2_the_replayed_code_still_refused_at_both_arms(self) -> None:
        from unittest.mock import patch

        from apps.core.services import mfa_service
        from common.exceptions import ValidationError

        user, secret = _armed_user("p263-c2@ledgersg.example")
        base = int(time.time())
        # the NEXT window's code (the arming consumed the current one)
        with patch("apps.core.services.mfa_service.time.time", return_value=float(base)):
            code = _code_at_window(secret, base // STEP + 1)
            mfa_service.step_up(user, code, sid="p263-c2-sid")
            # the SAME code replayed — refused (the anti-replay pin)
            with pytest.raises(ValidationError):
                mfa_service.step_up(user, code, sid="p263-c2-sid")

    def test_c3_the_second_jump_restamps(self) -> None:
        """A second consecutive +1 jump (no intervening current-window
        acceptance) must re-stamp the NEWLY skipped window — its code
        keeps the one-shot availability."""
        from unittest.mock import patch

        from apps.core.services import mfa_service

        user, secret = _armed_user("p263-c3@ledgersg.example")
        base = int(time.time())
        w0 = base // STEP
        with patch("apps.core.services.mfa_service.time.time", return_value=float(base)):
            # the first +1 jump (the login arm accepts it)
            mfa_service.verify_login_code(
                user, _code_at_window(secret, w0 + 1)
            )
            device = user.totp_devices.get()
            device.refresh_from_db()
            first_stamp = device.skipped_window_start
            assert first_stamp is not None

        # the clock rolls into the NEXT window; a second +1 jump
        with patch("apps.core.services.mfa_service.time.time", return_value=float(base + STEP)):
            mfa_service.verify_login_code(
                user, _code_at_window(secret, w0 + 2)
            )
            device.refresh_from_db()
            second_stamp = device.skipped_window_start
            assert second_stamp is not None, (
                "P263 c3 RED: the second consecutive future jump must "
                "re-stamp the newly skipped window (the pre-fix shape "
                "required skipped_window_start IS NULL — the second "
                "jump's window lost its one-shot)"
            )
            assert second_stamp > first_stamp, (
                "the re-stamp carries the NEW window (the jumped-over "
                "current window), never the stale first stamp"
            )


class TestRefreshFenceElseBranchP263:
    """D1 — the else-branch's fence read runs INSIDE the atomic block
    (the GUC is transaction-local; outside it FORCE RLS blinds the
    app role — P256 b2's own (b)/(c) contrast)."""

    _AUTH = (
        Path(__file__).resolve().parents[2] / "apps/core/services/auth_service.py"
    )

    def test_d1_the_revoke_read_lives_inside_the_else_atomic(self) -> None:
        source = self._AUTH.read_text(encoding="utf-8")
        tree = ast.parse(source)
        # the else arm's fixed shape: a with-atomic block whose body
        # CALLS the fence read (the _fence_refused helper — the def
        # itself carries the SessionRevoke lookup), i.e. the read
        # runs INSIDE the atomic block. The pre-P263 shape closed the
        # block before the read: no such With exists.
        fence_helper_has_revoke = False
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.FunctionDef)
                and node.name == "_fence_refused"
                and "SessionRevoke" in ast.dump(node)
            ):
                fence_helper_has_revoke = True
        assert fence_helper_has_revoke, (
            "the _fence_refused helper must carry the SessionRevoke lookup"
        )
        found = False
        for node in ast.walk(tree):
            if isinstance(node, ast.With) and _calls_atomic(node):
                dump = ast.dump(node)
                if "_fence_refused" in dump:
                    found = True
                    break
        assert found, (
            "P263 d1 RED: the fence read (_fence_refused) must run "
            "INSIDE a with transaction.atomic() block (the pre-P263 "
            "else arm closed the block before the read — the "
            "transaction-local GUC died with it)"
        )


def _calls_atomic(node: ast.With) -> bool:
    for item in node.items:
        expr = item.context_expr
        if (
            isinstance(expr, ast.Call)
            and isinstance(expr.func, ast.Attribute)
            and expr.func.attr == "atomic"
        ):
            return True
    return False


class TestOrganisationsActiveFilterP263:
    """D2 — the deactivated orgs stay off the member list by
    default."""

    def test_d2_the_inactive_orgs_stay_off(
        self, auth_client: Any, test_organisation: Any, test_user: Any
    ) -> None:
        from apps.core.models import Organisation, UserOrganisation

        org2 = Organisation.objects.create(
            name=f"Inactive Probe {uuid.uuid4().hex[:6]}",
            legal_name="Inactive Probe Pte Ltd",
            base_currency="SGD",
            gst_registered=False,
            is_active=False,
        )
        from apps.core.models import Role

        role = Role.objects.create(
            org=org2,
            name="Owner",
            description="P263 probe role",
            can_view_reports=True,
        )
        UserOrganisation.objects.create(
            user=test_user,
            org=org2,
            role=role,
            is_default=False,
            invited_at=__import__("django.utils.timezone", fromlist=["timezone"]).now(),
            accepted_at=__import__("django.utils.timezone", fromlist=["timezone"]).now(),
        )

        resp = auth_client.get("/api/v1/organisations/", format="json")
        assert resp.status_code == 200
        results = resp.json()["results"]
        ids = {row["id"] for row in results}
        assert str(org2.id) not in ids, (
            "P263 d2 RED: a deactivated org must stay off the member "
            "list by default (the cross-tenant fixture leak the "
            "audits escalated)"
        )
        assert str(test_organisation.id) in ids

    def test_d2b_the_manager_may_include_inactive(
        self, auth_client: Any, test_organisation: Any, test_user: Any
    ) -> None:
        from apps.core.models import Organisation, UserOrganisation

        org2 = Organisation.objects.create(
            name=f"Inactive Probe B {uuid.uuid4().hex[:6]}",
            legal_name="Inactive Probe B Pte Ltd",
            base_currency="SGD",
            gst_registered=False,
            is_active=False,
        )
        from apps.core.models import Role

        role = Role.objects.create(
            org=org2,
            name="Owner",
            description="P263 probe role",
            can_view_reports=True,
        )
        UserOrganisation.objects.create(
            user=test_user,
            org=org2,
            role=role,
            is_default=False,
            invited_at=__import__("django.utils.timezone", fromlist=["timezone"]).now(),
            accepted_at=__import__("django.utils.timezone", fromlist=["timezone"]).now(),
        )
        resp = auth_client.get(
            "/api/v1/organisations/?include_inactive=true", format="json"
        )
        assert resp.status_code == 200
        ids = {row["id"] for row in resp.json()["results"]}
        assert str(org2.id) in ids, (
            "the explicit include_inactive=true contract keeps the "
            "audit trail reachable"
        )


class TestDashboardDegradedStateP263:
    """E1 — a computation failure is never a healthy zero."""

    def test_e1_the_failure_state_is_degraded_never_safe(
        self, test_organisation: Any
    ) -> None:
        from unittest.mock import patch

        from apps.reporting.services.dashboard_service import DashboardService

        with patch.object(
            DashboardService,
            "calculate_gst_liability",
            side_effect=RuntimeError("probe: the query exploded"),
        ):
            payload = DashboardService().get_dashboard_data(
                test_organisation.id
            )
        assert payload.get("dashboard_state") == "degraded", (
            "P263 e1 RED: a computation failure must surface an "
            "explicit degraded state (got "
            f"{payload.get('dashboard_state')!r})"
        )
        assert payload.get("gst_threshold_status") == "UNAVAILABLE", (
            "a failed computation must never read SAFE — the "
            "fail-open shape was indistinguishable from a healthy "
            "nil position"
        )

    def test_e1b_the_healthy_state_is_ok(self, test_organisation: Any) -> None:
        from apps.reporting.services.dashboard_service import DashboardService

        payload = DashboardService().get_dashboard_data(test_organisation.id)
        assert payload.get("dashboard_state") == "ok", (
            "the healthy path must carry the explicit ok state (got "
            f"{payload.get('dashboard_state')!r})"
        )
