"""P237 / Leg E (M07's audit-recommended minimum — the
``REQUIRE_FILING_MFA`` production default; the plan:
``docs/REMEDIATION_PLAN_2026-12-17_P237.md``).

The pre-fix posture (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09):

- a PRIVILEGED factor-less actor files during the 14-day enrolment
  grace (the P150 doctrine — the e2e-pinned grandfathered-owner
  filing journey rides it by design); the four-eyes count-based gate
  (reviewer≠filer at ≥2 filing-capable members) already holds; the
  sole-filer break-glass record does not exist. The reports' framing:
  "explicit design choices... not a secure default for public
  statutory filing."

The fix this wave (the honest seam the owner's standing instruction
allows): the deployment-profile flag ``REQUIRE_FILING_MFA`` —
production defaults TRUE (a factor-less privileged filer is refused
with the typed ``filing_mfa_required``, grace notwithstanding), the
dev/testing profiles keep the base default FALSE (the P150
grandfather doctrine the e2e bootstrap journey rides — the z_sandbox
dev/demo mirror is INTENTIONAL and untouched). The four-eyes
default-on-at-two-filers: VERIFIED-HELD (the P154 count-based gate —
no change needed). The sole-filer break-glass record stays
REGISTERED (its own schema-rung wave).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from django.test import override_settings
from django.utils import timezone as dj_timezone

from apps.core.models import AppUser, GSTReturn, Organisation, TotpDevice
from apps.gst.services import GSTReturnService
from common.exceptions import MfaStepUpRequired, ValidationError

pytestmark = pytest.mark.django_db

_FILED_BOXES = {
    "box1_std_rated_supplies": Decimal("10000.0000"),
    "box4_total_supplies": Decimal("10000.0000"),
    "box6_output_tax": Decimal("900.0000"),
    "box8_net_gst": Decimal("900.0000"),
    "box18_net_gst_copy": Decimal("900.0000"),
    "box20_total_tax": Decimal("900.0000"),
}

_BACKEND = Path(__file__).resolve().parents[2]


def _computed_f5(test_organisation: Organisation) -> GSTReturn:
    """A COMPUTED F5 for Jan 2026 (the fileable substrate)."""
    return GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="COMPUTED",
        computed_at=dj_timezone.now(),
        **_FILED_BOXES,
    )


def _file(row: GSTReturn, actor: AppUser, sid: str | None = None) -> GSTReturn:
    return GSTReturnService.file_return(
        org_id=row.org_id,
        return_id=row.id,
        filed_by_id=actor.id,
        filing_reference="IRAS-P237-E",
        actor_sid=sid,
    )


class TestTheFilingMfaRequiredP237:
    def test_e1_the_strict_flag_refuses_a_factorless_privileged_filer(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """THE RED row: under ``REQUIRE_FILING_MFA`` the privileged
        factor-less Owner (inside the enrolment grace — the P150
        posture) is refused with the TYPED ``filing_mfa_required``
        pointing at the enrolment route. The grace does not carry
        statutory filing on the strict profile."""
        row = _computed_f5(test_organisation)
        with (
            override_settings(REQUIRE_FILING_MFA=True),
            pytest.raises(ValidationError) as raised,
        ):
            _file(row, test_user)
        assert raised.value.code == "filing_mfa_required"
        assert "/api/v1/auth/mfa/" in str(raised.value)
        row.refresh_from_db()
        assert row.status == "COMPUTED", "the FILED mutation never lands"

    def test_e2_the_factor_holding_filer_with_a_fresh_window_files(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The strict profile's remedy path: a TOTP-holding filer
        with a fresh filing-scoped, sid-bound step-up window files —
        the flag refuses FACTOR-LESS privileged actors, never the
        factor-holding ones."""
        row = _computed_f5(test_organisation)
        TotpDevice.objects.create(
            user=test_user, secret="seed-e2", confirmed_at=dj_timezone.now()
        )
        AppUser.objects.filter(pk=test_user.pk).update(
            mfa_step_up_at=dj_timezone.now(),
            mfa_step_up_sid="sid-p237-e",
            mfa_step_up_scope="filing",
        )
        with override_settings(REQUIRE_FILING_MFA=True):
            filed = _file(row, test_user, sid="sid-p237-e")
        assert filed.status == "FILED"

    def test_e3_the_factor_holder_without_a_window_keeps_the_stepup_demand(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The standing doctrine is not weakened by the flag: a
        TOTP-holding filer WITHOUT a fresh window still answers the
        MfaStepUpRequired refusal (the 403 the client renders the
        totp prompt on) — under the strict profile too."""
        row = _computed_f5(test_organisation)
        TotpDevice.objects.create(
            user=test_user, secret="seed-e3", confirmed_at=dj_timezone.now()
        )
        with (
            override_settings(REQUIRE_FILING_MFA=True),
            pytest.raises(MfaStepUpRequired),
        ):
            _file(row, test_user)
        row.refresh_from_db()
        assert row.status == "COMPUTED"

    def test_e4_the_dev_default_keeps_the_grandfathered_filing(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The dev/testing default (the flag OFF — the base profile's
        own value, not an override): the privileged factor-less Owner
        inside the grace still files — the P150 grandfather doctrine
        the e2e-pinned bootstrap journey rides, byte-identical."""
        from django.conf import settings as dj_settings

        assert dj_settings.REQUIRE_FILING_MFA is False, (
            "the testing profile inherits the base default (False)"
        )
        row = _computed_f5(test_organisation)
        filed = _file(row, test_user)
        assert filed.status == "FILED"


class TestTheSettingsTruthP237:
    def test_e5_base_defaults_false_and_production_overrides_true(self) -> None:
        """The settings-truth file pins (the P236 b*f convention):
        base.py defines the flag with the dev/testing default False;
        production.py overrides its own default to True — the secure
        public-filing posture.

        P334/B re-aim: the flag now rides the blank-tolerant
        ``_config_bool`` reader (a PRESENT-BUT-BLANK value is the
        profile's default — the documented ``.env.example → .env`` deploy
        shape no longer silently disables filing MFA; an explicit
        ``false``/``0`` stays the documented opt-out). The two defaults
        this row pins are UNCHANGED; the behaviour is
        tests/security/test_require_filing_mfa_blank_p334.py."""
        base_src = (_BACKEND / "config" / "settings" / "base.py").read_text(
            encoding="utf-8"
        )
        prod_src = (_BACKEND / "config" / "settings" / "production.py").read_text(
            encoding="utf-8"
        )
        assert (
            'REQUIRE_FILING_MFA = _config_bool("REQUIRE_FILING_MFA", default=False)'
            in base_src
        ), "base.py carries the False default (the P150 grandfather doctrine)"
        assert (
            'REQUIRE_FILING_MFA = _config_bool("REQUIRE_FILING_MFA", default=True)'
            in prod_src
        ), "production.py overrides the default to True (the secure posture)"

    def test_e6_the_env_template_carries_the_key(self) -> None:
        """The .env.example zero-drift contract: the backend template
        carries the REQUIRE_FILING_MFA row (the standing sweep's own
        gate)."""
        tpl = (_BACKEND / ".env.example").read_text(encoding="utf-8")
        assert "\nREQUIRE_FILING_MFA=\n" in tpl, (
            "the template carries the key (the sweep's zero-drift pair)"
        )
