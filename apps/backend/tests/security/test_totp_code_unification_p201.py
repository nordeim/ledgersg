"""P201 (audit 2026-12-12_7 R5-L5) — the TOTP refusal code UNIFIED:
the same failure (a wrong or spent two-factor code) answered TWO
codes — ``invalid_totp_code`` on the confirm arm (the enrolment's
own confirm, field ``code``) and ``invalid_totp`` on the login and
step-up arms (field ``totp_code``). Any client matching TOTP
refusals had to match both. The unification: ``invalid_totp``
everywhere (the dominant, API-guide-documented code — 4 guide rows to
the confirm arm's 1; the login page and the step-up prompt already
branch on it); the per-endpoint request FIELD names stay their own
contracts (``code`` on confirm, ``totp_code`` on login/step-up).

The rows: the confirm arm's wrong-code and spent-code refusals now
answer ``invalid_totp`` (the p136 module's confirm pins re-aim in
step — the deliberate contract change this wave documents in the API
guide); the login and step-up arms are re-pinned unchanged.
"""

import pytest

from apps.core.models import AppUser
from apps.core.services import mfa_service
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


def _enabled_device(user: AppUser) -> None:
    secret = mfa_service.begin_enrollment(user, "testpassword123")["secret"]
    code = mfa_service._totp(secret).now()
    mfa_service.confirm_enrollment(user, code, "testpassword123")


class TestTotpCodeUnificationP201:
    def test_the_confirm_arm_refuses_a_wrong_code_with_invalid_totp(
        self, test_user: AppUser
    ) -> None:
        """RED for R5-L5: the pre-fix confirm answered
        ``invalid_totp_code`` — the same failure as the login arm's
        ``invalid_totp``, two codes for one truth."""
        mfa_service.begin_enrollment(test_user, "testpassword123")
        with pytest.raises(ValidationError) as err:
            mfa_service.confirm_enrollment(test_user, "000000", "testpassword123")
        assert err.value.code == "invalid_totp", (
            "the confirm arm joins the unified code — the API guide's "
            "dominant TOTP refusal word"
        )

    def test_the_confirm_arms_words_after_a_wrong_code(self, test_user: AppUser) -> None:
        """The replay arm of the same unification: the wrong code's
        refusal (the counter's no-replay check, the arm the confirm
        shares with the login verify) is the same unified word — and
        the confirm of an already-confirmed device answers its own
        honest ``mfa_already_enabled`` (both words pinned: the unified
        TOTP refusal + the confirm's own state word)."""
        mfa_service.begin_enrollment(test_user, "testpassword123")
        with pytest.raises(ValidationError) as err:
            mfa_service.confirm_enrollment(test_user, "000000", "testpassword123")
        assert err.value.code == "invalid_totp"
        # and the already-confirmed shape keeps its own honest word
        secret = mfa_service.begin_enrollment(test_user, "testpassword123")["secret"]
        code = mfa_service._totp(secret).now()
        mfa_service.confirm_enrollment(test_user, code, "testpassword123")
        with pytest.raises(ValidationError) as err2:
            mfa_service.confirm_enrollment(test_user, code, "testpassword123")
        assert err2.value.code == "mfa_already_enabled"

    def test_the_step_up_arm_keeps_invalid_totp(self, test_user: AppUser) -> None:
        """The standing pin: the step-up arm already answers the
        unified word — unchanged by this wave."""
        _enabled_device(test_user)
        with pytest.raises(ValidationError) as err:
            mfa_service.step_up(test_user, "000000", sid="p201-stepup")
        assert err.value.code == "invalid_totp"
