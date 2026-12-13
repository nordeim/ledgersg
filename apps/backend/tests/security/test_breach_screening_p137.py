"""P137/P138 (audit 2's H-02, the second leg) — the breach-corpus
screening + the security-alert emails.

The independent audit (report 2, finding H-02, High) named the
breach-corpus screening absent from the auth posture; the NIST-800-63B
breached-password rejection closes at BOTH consumption sites (the
register serializer's ``validate_password`` + the change-password
path's) with ONE Django validator, and the login path screens the
user's EMAIL against the corpus (the HIBP-style notification duty) —
delivering the security-alert email ONCE (the once-stamp on
``core.app_user.breach_alerted_at`` is the dedup).

The availability doctrine (pinned by test): a corpus file that is
unset or missing means screening is OFF — never a boot gate, never a
login blocker; the alert email + the audit row are the observability,
the calm doctrine wraps the whole screen (a failure logs, never
breaks the login).

The contract this file pins (RED first, then GREEN):

- **The corpus reader**: sha1-hex-per-line passwords / sha256-hex
  emails; comments (#) + blank lines tolerated; the P188 streaming
  walk (no set, no cache — a rewrite is observed on the next probe by
  file semantics; the P137-era mtime cache is retired with the set it
  held).
- **The validator**: a corpus-hit password refused at registration AND
  at password-change; a non-hit passes with the same corpus; the
  unset/missing corpus skips silently (both consumption sites).
- **The login screen**: a corpus-hit user logging in → the
  security-alert email in the outbox + the ``BREACH_ALERT`` audit row
  (auth-shape) + the once-stamp; the second login → NO second email;
  an email delivery failure → the login still succeeds (the calm pin).
- **The sweep**: the beat task alerts the not-yet-alerted user, nothing
  for the already-alerted one; no corpus → the quiet zero.
"""

from __future__ import annotations

import uuid
from pathlib import Path

import pytest
from django.contrib.auth.password_validation import validate_password
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

REPO_ROOT = Path(__file__).resolve().parents[4]
BACKEND_ROOT = Path(__file__).resolve().parents[2]

_OLD_PW = "testpassword123"


def _user(email: str, password: str = _OLD_PW):
    from apps.core.models import AppUser

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P137B {email}",
        is_active=True,
    )
    user.set_password(password)
    user.save()
    return user


def _write_corpus(tmp_path, name: str, lines: list[str]) -> str:
    f = tmp_path / name
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(f)


def _sha1(s: str) -> str:
    import hashlib

    return hashlib.sha1(s.encode("utf-8")).hexdigest()  # noqa: S324 — the HIBP corpus shape is sha1 by design


def _sha256(s: str) -> str:
    import hashlib

    return hashlib.sha256(s.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# 1. the corpus reader
# ---------------------------------------------------------------------------


class TestCorpusReader:
    def test_a_password_hit_is_detected(self, tmp_path, settings) -> None:
        from apps.core.services import breach_screening_service as bss

        corpus = _write_corpus(
            tmp_path,
            "pw-corpus.txt",
            ["# a comment line", "", _sha1("breachedpassword1")],
        )
        settings.BREACH_PASSWORD_CORPUS_FILE = corpus
        assert bss.is_breached_password("breachedpassword1") is True
        assert bss.is_breached_password("cleanpassword99") is False

    def test_the_email_hit_is_detected(self, tmp_path, settings) -> None:
        from apps.core.services import breach_screening_service as bss

        corpus = _write_corpus(
            tmp_path,
            "email-corpus.txt",
            [_sha256("victim@breached.sg")],
        )
        settings.BREACH_EMAIL_CORPUS_FILE = corpus
        assert bss.is_breached_email("victim@breached.sg") is True
        assert bss.is_breached_email("clean@safe.sg") is False

    def test_the_email_lookup_trims_and_lowercases(self, tmp_path, settings) -> None:
        from apps.core.services import breach_screening_service as bss

        corpus = _write_corpus(
            tmp_path, "email-corpus.txt", [_sha256("mixed@breached.sg")]
        )
        settings.BREACH_EMAIL_CORPUS_FILE = corpus
        assert bss.is_breached_email("  Mixed@Breached.sg ") is True

    def test_unset_corpus_means_screening_off(self, settings) -> None:
        from apps.core.services import breach_screening_service as bss

        settings.BREACH_PASSWORD_CORPUS_FILE = ""
        settings.BREACH_EMAIL_CORPUS_FILE = ""
        assert bss.is_breached_password("anything") is False
        assert bss.is_breached_email("anyone@anywhere.sg") is False

    def test_missing_file_means_screening_off(self, tmp_path, settings) -> None:
        from apps.core.services import breach_screening_service as bss

        settings.BREACH_PASSWORD_CORPUS_FILE = str(tmp_path / "no-such-file.txt")
        settings.BREACH_EMAIL_CORPUS_FILE = str(tmp_path / "nope.txt")
        assert bss.is_breached_password("anything") is False
        assert bss.is_breached_email("anyone@anywhere.sg") is False

    def test_the_mtime_cache_rereads_after_a_rewrite(self, tmp_path, settings) -> None:
        """P188 re-aim: the mtime cache is RETIRED with the set it held —
        the streaming era observes a rewrite by FILE semantics (the next
        probe walks the new bytes), never by cache identity. The row's
        observable (a rewrite between probes is picked up) is the
        availability doctrine's own freshness pin, unchanged."""
        from apps.core.services import breach_screening_service as bss

        corpus = _write_corpus(tmp_path, "pw.txt", [_sha1("firstsecret1")])
        # backdate the first generation deterministically (some tmpfs
        # mtime granularity is coarse — the rewrite must differ)
        import os
        import time as _time

        os.utime(corpus, (_time.time() - 3600, _time.time() - 3600))
        settings.BREACH_PASSWORD_CORPUS_FILE = corpus
        settings.BREACH_CORPUS_MAX_BYTES = 0
        assert bss.is_breached_password("firstsecret1") is True
        assert bss.is_breached_password("secondsecret2") is False
        # rewrite: the next probe walks the new bytes (no cache to
        # invalidate — the P188 streaming walk)
        _write_corpus(
            tmp_path, "pw.txt", [_sha1("firstsecret1"), _sha1("secondsecret2")]
        )
        assert bss.is_breached_password("secondsecret2") is True


# ---------------------------------------------------------------------------
# 2. the password validator (both consumption sites)
# ---------------------------------------------------------------------------


class TestBreachPasswordValidator:
    def _corpus(self, tmp_path):
        return _write_corpus(
            tmp_path, "pw.txt", [_sha1("breachedpassword1")]
        )

    def test_a_corpus_hit_password_is_refused(self, tmp_path, settings) -> None:
        settings.BREACH_PASSWORD_CORPUS_FILE = self._corpus(tmp_path)
        from django.core.exceptions import ValidationError as DjangoVE

        with pytest.raises(DjangoVE):
            validate_password("breachedpassword1")

    def test_a_non_hit_password_passes_with_the_same_corpus(
        self, tmp_path, settings
    ) -> None:
        settings.BREACH_PASSWORD_CORPUS_FILE = self._corpus(tmp_path)
        # passes every OTHER validator too (long, non-common, mixed)
        validate_password("correct-horse-battery-99")

    def test_the_validator_is_wired_into_auth_password_validators(self) -> None:
        from django.conf import settings as django_settings

        names = [v["NAME"] for v in django_settings.AUTH_PASSWORD_VALIDATORS]
        assert any(
            "BreachCorpusPasswordValidator" in n for n in names
        ), "the validator must be wired into AUTH_PASSWORD_VALIDATORS"

    def test_unset_corpus_skips_silently(self, settings) -> None:
        settings.BREACH_PASSWORD_CORPUS_FILE = ""
        validate_password("correct-horse-battery-99")

    def test_the_registration_surface_refuses_a_corpus_hit(
        self, tmp_path, settings
    ) -> None:
        settings.BREACH_PASSWORD_CORPUS_FILE = self._corpus(tmp_path)
        client = APIClient()
        resp = client.post(
            "/api/v1/auth/register/",
            {
                "email": "breach-hit@t.sg",
                "password": "breachedpassword1",
                "full_name": "Breach Hit",
            },
            format="json",
        )
        assert resp.status_code == 400, resp.content

    def test_the_change_password_surface_refuses_a_corpus_hit(
        self, tmp_path, settings
    ) -> None:
        settings.BREACH_PASSWORD_CORPUS_FILE = self._corpus(tmp_path)
        user = _user("breach-change@t.sg")
        client = APIClient()
        resp = client.post(
            "/api/v1/auth/change-password/",
            {
                "current_password": _OLD_PW,
                "new_password": "breachedpassword1",
            },
            format="json",
        )
        # authenticated surface: force_authenticate
        client.force_authenticate(user=user)
        resp = client.post(
            "/api/v1/auth/change-password/",
            {
                "current_password": _OLD_PW,
                "new_password": "breachedpassword1",
            },
            format="json",
        )
        assert resp.status_code == 400, resp.content


# ---------------------------------------------------------------------------
# 3. the login screen + the alert email
# ---------------------------------------------------------------------------


class TestLoginScreen:
    def test_a_corpus_hit_user_gets_the_alert_email_and_the_once_stamp(
        self, tmp_path, settings
    ) -> None:
        from django.core import mail

        from apps.core.models import AuditEventLog
        from apps.core.services import breach_screening_service as bss

        user = _user("alert-once@t.sg")
        settings.BREACH_EMAIL_CORPUS_FILE = _write_corpus(
            tmp_path, "email.txt", [_sha256(user.email)]
        )
        settings.BREACH_PASSWORD_CORPUS_FILE = ""

        bss.screen_login(user)
        assert len(mail.outbox) == 1, "the security-alert email must land"
        assert "password" in mail.outbox[0].body.lower()
        user.refresh_from_db()
        assert user.breach_alerted_at is not None, "the once-stamp must land"
        assert AuditEventLog.objects.filter(
            action="BREACH_ALERT", entity_table="app_user", entity_id=user.id
        ).exists(), "the BREACH_ALERT audit row must land"

    def test_the_second_login_does_not_realert(
        self, tmp_path, settings
    ) -> None:
        from django.core import mail

        from apps.core.services import breach_screening_service as bss

        user = _user("alert-twice@t.sg")
        settings.BREACH_EMAIL_CORPUS_FILE = _write_corpus(
            tmp_path, "email.txt", [_sha256(user.email)]
        )
        bss.screen_login(user)
        mail.outbox.clear()
        bss.screen_login(user)  # the once-stamp dedups
        assert len(mail.outbox) == 0

    def test_a_clean_user_gets_no_email(self, tmp_path, settings) -> None:
        from django.core import mail

        from apps.core.services import breach_screening_service as bss

        user = _user("clean-login@t.sg")
        settings.BREACH_EMAIL_CORPUS_FILE = _write_corpus(
            tmp_path, "email.txt", [_sha256("someone@elsewhere.sg")]
        )
        bss.screen_login(user)
        assert len(mail.outbox) == 0

    def test_a_delivery_failure_never_breaks_the_login(
        self, tmp_path, settings
    ) -> None:
        from apps.core.services import breach_screening_service as bss

        user = _user("alert-calm@t.sg")
        settings.BREACH_EMAIL_CORPUS_FILE = _write_corpus(
            tmp_path, "email.txt", [_sha256(user.email)]
        )

        import django.core.mail as djmail

        original = djmail.get_connection
        djmail.get_connection = lambda *a, **k: _BrokenBackend()
        try:
            bss.screen_login(user)  # must NOT raise
        finally:
            djmail.get_connection = original

    def test_the_login_path_wires_the_screen(
        self, tmp_path, settings
    ) -> None:
        """The auth_service.login_user seam calls screen_login after the
        password verdict (the calm rider — never a login blocker)."""
        text = (
            BACKEND_ROOT / "apps/core/services/auth_service.py"
        ).read_text(encoding="utf-8")
        assert "screen_login" in text, (
            "login_user must wire the breach screen (the calm rider)"
        )


class _BrokenBackend:
    def send_messages(self, messages):
        raise RuntimeError("SMTP is down (the calm pin's failure)")

    def open(self):
        return False

    def close(self) -> None:
        pass


# ---------------------------------------------------------------------------
# 4. the sweep (the beat task)
# ---------------------------------------------------------------------------


class TestTheSweep:
    def test_the_sweep_alerts_the_not_yet_alerted_user(
        self, tmp_path, settings
    ) -> None:
        from django.core import mail

        from apps.core.tasks import sweep_breach_corpus

        hit = _user("sweep-new@t.sg")
        already = _user("sweep-done@t.sg")
        from django.utils import timezone

        already.breach_alerted_at = timezone.now()
        already.save(update_fields=["breach_alerted_at", "updated_at"])

        settings.BREACH_EMAIL_CORPUS_FILE = _write_corpus(
            tmp_path,
            "email.txt",
            [_sha256(hit.email), _sha256(already.email)],
        )
        settings.BREACH_PASSWORD_CORPUS_FILE = ""

        result = sweep_breach_corpus()
        assert result["alerted"] >= 1
        hit.refresh_from_db()
        assert hit.breach_alerted_at is not None
        # the already-alerted user gets nothing new
        bodies = [m.to for m in mail.outbox]
        assert already.email not in [t for sub in bodies for t in sub]

    def test_no_corpus_is_the_quiet_zero(self, settings) -> None:
        from apps.core.tasks import sweep_breach_corpus

        settings.BREACH_EMAIL_CORPUS_FILE = ""
        settings.BREACH_PASSWORD_CORPUS_FILE = ""
        result = sweep_breach_corpus()
        assert result == {"screened": 0, "alerted": 0}

    def test_the_beat_seed_row_lands(self) -> None:
        """The beat task must be schedulable (the sweep_breach_clocks
        precedent — the seeded PeriodicTask row)."""
        text = (
            REPO_ROOT / "scripts/seed_beat_tasks.py"
        ).read_text(encoding="utf-8")
        assert "sweep_breach_corpus" in text, (
            "the sweep must be registered in the beat task seed"
        )


# ---------------------------------------------------------------------------
# 5. the email template + the settings knobs
# ---------------------------------------------------------------------------


class TestTheEmailTemplate:
    def test_the_template_exists_and_carries_the_remedy(self) -> None:
        template = (
            BACKEND_ROOT
            / "apps/core/templates/core/email/breach_alert_email.txt"
        )
        assert template.exists(), "the breach-alert email template must exist"
        body = template.read_text(encoding="utf-8")
        assert "/forgot-password" in body, "the remedy link must be the reset path"

    def test_the_corpus_knobs_exist_in_settings(self) -> None:
        from django.conf import settings as django_settings

        assert hasattr(django_settings, "BREACH_PASSWORD_CORPUS_FILE")
        assert hasattr(django_settings, "BREACH_EMAIL_CORPUS_FILE")

    def test_the_env_example_carries_the_knobs(self) -> None:
        """The env sweep's zero-drift pin: the knobs are templated."""
        template = (BACKEND_ROOT / ".env.example").read_text(encoding="utf-8")
        assert "BREACH_PASSWORD_CORPUS_FILE=" in template
        assert "BREACH_EMAIL_CORPUS_FILE=" in template
