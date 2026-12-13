"""P96 — the settings hygiene trio (audit M-01 + L-02 + L-05).

- **M-01:** ``config/settings/base.py:23`` ships
  ``SECRET_KEY = config("SECRET_KEY", default="django-insecure-change-in-production")``
  — the production/service gates REJECT the known default, but the
  default itself exists; the audit's fix: fail fast without it (the
  dev/testing profiles set their own explicit, clearly-labelled keys).
- **L-02:** ``config/settings/testing.py:138``
  ``CORS_ALLOW_ALL_ORIGINS = True`` (+ credentials upstream) — a
  mis-booted host inherits allow-all; the fix: an explicit localhost
  origin list.
- **L-05:** ``config/settings/development.py:28``
  ``ALLOWED_HOSTS = ["localhost", "127.0.0.1", "*"]`` — the wildcard
  makes the loopback entries decorative; dev binds to loopback.
"""

import sys
from pathlib import Path

STRONG_KEY = "a" * 64
DEV_KEY = "django-insecure-dev-only-key-do-not-use-in-any-other-profile-0001"


def _purge_settings_modules() -> None:
    for mod in list(sys.modules):
        if mod.startswith("config.settings"):
            del sys.modules[mod]


class TestSecretKeyHygiene:
    def test_base_settings_carry_no_insecure_default(self) -> None:
        source = Path("config/settings/base.py").read_text()
        assert "django-insecure-change-in-production" not in source, (
            "M-01: base settings must not carry the insecure SECRET_KEY "
            "default — the value the production gate rejects should not "
            "exist to be rejected"
        )

    def test_base_secret_key_is_required_from_the_environment(self) -> None:
        """The base SECRET_KEY lookup carries NO default kwarg — without
        one, python-decouple raises when neither the environment nor a
        .env file provides the value (fail fast, the M-01 fix). The
        source contract is the precise pin: decouple's own raise is its
        tested behavior, and the behavioural import is untestable here
        (the repo's own .env always supplies the value in this tree)."""
        source = Path("config/settings/base.py").read_text()
        assert 'SECRET_KEY = config("SECRET_KEY")' in source, (
            "the base SECRET_KEY must be required from the environment (no default kwarg)"
        )
        assert 'SECRET_KEY = config("SECRET_KEY", default' not in source, (
            "M-01: the base profile must not carry a SECRET_KEY default"
        )

    def test_development_and_testing_set_explicit_keys(self) -> None:
        dev = Path("config/settings/development.py").read_text()
        testing = Path("config/settings/testing.py").read_text()
        assert "SECRET_KEY" in dev, (
            "the dev profile must set its own explicit throwaway key (base no longer provides one)"
        )
        assert "SECRET_KEY" in testing, (
            "the testing profile must set its own explicit throwaway key"
        )


class TestingCorsHygiene:
    def test_testing_cors_is_an_explicit_localhost_list(self, monkeypatch) -> None:
        _purge_settings_modules()
        monkeypatch.setenv("SECRET_KEY", STRONG_KEY)
        monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")
        import config.settings.testing as testing

        assert testing.CORS_ALLOW_ALL_ORIGINS is False, (
            "L-02: the testing profile must never allow ALL origins"
        )
        origins = list(testing.CORS_ALLOWED_ORIGINS)
        assert origins, "the explicit origin list must not be empty"
        assert all(("localhost" in o) or ("127.0.0.1" in o) for o in origins), (
            f"the testing origins must be loopback-only — got {origins}"
        )


class DevelopmentHostsHygiene:
    def test_development_allowed_hosts_carry_no_wildcard(self, monkeypatch) -> None:
        _purge_settings_modules()
        monkeypatch.setenv("SECRET_KEY", STRONG_KEY)
        monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")
        import config.settings.development as development

        hosts = list(development.ALLOWED_HOSTS)
        assert "*" not in hosts, (
            f"L-05: the dev ALLOWED_HOSTS must not carry the wildcard — got {hosts}"
        )
        assert "127.0.0.1" in hosts and "localhost" in hosts, (
            "the dev profile stays reachable on the loopback pair"
        )
