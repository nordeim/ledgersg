"""P179 / Leg G (audit report 2's H-05 — the breach-alert forced-reset
fails OPEN when email or audit delivery fails):

``_alert_user`` ran email → audit → stamp: any earlier exception
skipped the stamp, and ``screen_login``'s catch-all let the login
proceed — so an SMTP/audit outage left a corpus-hit (presumed
compromised, NIST 800-63B §5.1.1.2) user able to log in WITHOUT the
forced reset, forever (the once-stamp never landed, but neither did
the flag). The P137 suite's calm-failure row pinned only "must NOT
raise" — the availability half — never the persistence half.

The fix: the stamps land FIRST (the security state never depends on
notification delivery); the email + audit ride the calm doctrine
(each failure logs a warning, never propagates).
"""

from __future__ import annotations

import pytest

from apps.core.models import AppUser

pytestmark = pytest.mark.django_db


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        email=email,
        full_name="P179 Breach",
        is_active=True,
    )
    user.set_password("testpassword123")
    user.save()
    return user


def _corpus(tmp_path, email: str) -> str:
    import hashlib

    digest = hashlib.sha256(email.strip().lower().encode("utf-8")).hexdigest()
    path = tmp_path / "email.txt"
    path.write_text(digest + "\n", encoding="utf-8")
    return str(path)


class TestTheBreachAlertOrderingP179:
    def test_an_email_failure_still_stamps_the_forced_reset(
        self, tmp_path, settings
    ):
        """RED at base: SMTP down must NOT skip the forced-reset flag —
        the stamp is the security state, the email is the courtesy."""
        from apps.core.services import breach_screening_service as bss

        user = _user("p179-order-email@t.sg")
        settings.BREACH_EMAIL_CORPUS_FILE = _corpus(tmp_path, user.email)

        import django.core.mail as djmail

        class _BrokenBackend:
            def send_messages(self, messages):
                raise RuntimeError("SMTP is down")

        original = djmail.get_connection
        djmail.get_connection = lambda *a, **k: _BrokenBackend()
        try:
            bss.screen_login(user)  # the calm doctrine: never raises
        finally:
            djmail.get_connection = original
        user.refresh_from_db()
        assert user.password_reset_required_at is not None, (
            "the forced-reset stamp was skipped by the email failure "
            "(H-05: the security state depends on the notification)"
        )
        assert user.breach_alerted_at is not None, "the once-stamp landed"

    def test_an_audit_failure_still_stamps_the_forced_reset(
        self, tmp_path, settings, monkeypatch
    ):
        """The audit-emit leg of the same rule: an emit failure must
        not skip the flag either (the evidence half lands best-effort,
        the state half always lands)."""
        from apps.core.services import breach_screening_service as bss

        user = _user("p179-order-audit@t.sg")
        settings.BREACH_EMAIL_CORPUS_FILE = _corpus(tmp_path, user.email)

        def _broken_emit(*args, **kwargs) -> None:
            raise RuntimeError("audit emit is down")

        monkeypatch.setattr(
            bss, "_emit_breach_alert_audit", _broken_emit, raising=True
        )
        bss.screen_login(user)  # the calm doctrine: never raises
        user.refresh_from_db()
        assert user.password_reset_required_at is not None, (
            "the forced-reset stamp was skipped by the audit failure (H-05)"
        )

    def test_the_stamped_user_is_refused_the_next_password_login(
        self, tmp_path, settings
    ):
        """The end-to-end half: the persisted flag refuses the NEXT
        password login with the typed password_reset_required (the
        P141 register's own semantics — reachable only when the stamp
        survives an infrastructure outage)."""
        from apps.core.services import breach_screening_service as bss

        user = _user("p179-order-login@t.sg")
        settings.BREACH_EMAIL_CORPUS_FILE = _corpus(tmp_path, user.email)

        import django.core.mail as djmail

        class _BrokenBackend:
            def send_messages(self, messages):
                raise RuntimeError("SMTP is down")

        original = djmail.get_connection
        djmail.get_connection = lambda *a, **k: _BrokenBackend()
        try:
            bss.screen_login(user)
        finally:
            djmail.get_connection = original
        user.refresh_from_db()
        assert user.password_reset_required_at is not None

        from apps.core.services import auth_service
        from common.exceptions import ValidationError

        with pytest.raises(ValidationError) as err:
            auth_service.login_user(user.email, "testpassword123")
        assert err.value.code == "password_reset_required", (
            "the persisted flag refuses the next password login (the "
            "P141 register's semantics — reachable under an outage)"
        )

    def test_the_source_pins_the_stamp_first_ordering(self) -> None:
        """The static pin: the stamps' save precedes the email + audit
        calls inside _alert_user (the state-before-notifications rule)."""
        from pathlib import Path

        source = Path(
            "apps/core/services/breach_screening_service.py"
        ).read_text(encoding="utf-8")
        body = source.split("def _alert_user")[1].split("\ndef ")[0]
        save_pos = body.find("user.save(")
        email_pos = body.find("_deliver_breach_alert_email(user)")
        audit_pos = body.find("_emit_breach_alert_audit(user)")
        assert save_pos != -1 and email_pos != -1 and audit_pos != -1
        assert save_pos < email_pos and save_pos < audit_pos, (
            "the forced-reset stamp must be persisted BEFORE the "
            "email/audit notifications (H-05's ordering rule)"
        )
