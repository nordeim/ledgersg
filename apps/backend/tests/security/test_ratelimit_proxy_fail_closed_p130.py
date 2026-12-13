"""P130 / audit-2 M-04: the rate-limit proxy FAIL-CLOSED trust gate (RED-first).

The audit's finding: the IP key derives via ``RATELIMIT_IP_META_KEY``
reading the proxy chain — direct exposure or a misconfigured trusted
list lets clients dictate the key via ``X-Forwarded-For`` (on a
directly-exposed host the client controls the WHOLE XFF chain,
including the trailing entry the resolver trusts).

The contract this file pins (the audit's own remedy — "fail closed
without expected proxy marker; boot check refusing prod start with
empty TRUSTED_PROXIES; spoofed-XFF deploy test"):
- **the per-request trust gate** — the rightmost-XFF resolution fires
  ONLY when the request's REMOTE_ADDR is in ``TRUSTED_PROXIES``; any
  other source keys on REMOTE_ADDR (a spoofed chain is ignored);
- **the empty-list posture** — an empty ``TRUSTED_PROXIES`` never
  trusts the chain (every request keys on REMOTE_ADDR);
- **the production boot check** — ``RATELIMIT_IP_META_KEY`` set with
  empty ``TRUSTED_PROXIES`` refuses to boot (the spoofable shape);
- **the base knob** — ``TRUSTED_PROXIES`` exists, defaults empty, and
  reads from the env template.
"""

from django.core.exceptions import ImproperlyConfigured
from django.test import RequestFactory, override_settings
from rest_framework import status as http_status  # noqa: F401 — the file's own row


def _request(remote: str, forwarded: str | None = None):
    kwargs = {"REMOTE_ADDR": remote}
    if forwarded is not None:
        kwargs["HTTP_X_FORWARDED_FOR"] = forwarded
    return RequestFactory().post("/x", **kwargs)


# ---------------------------------------------------------------------------
# 1. the per-request trust gate — the spoofed-XFF rows
# ---------------------------------------------------------------------------


class TestTheResolverTrustGate:
    @override_settings(TRUSTED_PROXIES=["10.0.0.1"])
    def test_untrusted_remote_addr_ignores_the_spoofed_chain(self) -> None:
        """THE audit row (the spoofed-XFF deploy test): a request from
        an address NOT in TRUSTED_PROXIES carrying a forged XFF chain
        keys on its own REMOTE_ADDR — the chain is ignored (the
        current tree takes the rightmost forged entry)."""
        from common.ratelimit import client_ip_from_trusted_proxy

        spoofed = _request("203.0.113.9", "9.9.9.9, 1.2.3.4")
        assert client_ip_from_trusted_proxy(spoofed) == "203.0.113.9"

    @override_settings(TRUSTED_PROXIES=["10.0.0.1"])
    def test_trusted_remote_addr_takes_the_rightmost_entry(self) -> None:
        """The P101 semantics, now GATED: a request arriving FROM the
        trusted proxy takes the rightmost XFF entry (the proxy's own
        observation — the leading entries are client-controlled)."""
        from common.ratelimit import client_ip_from_trusted_proxy

        via_proxy = _request("10.0.0.1", "9.9.9.9, 1.2.3.4")
        assert client_ip_from_trusted_proxy(via_proxy) == "1.2.3.4"

    @override_settings(TRUSTED_PROXIES=[])
    def test_empty_trusted_proxies_never_trusts_the_chain(self) -> None:
        """The empty-list posture: the knob unset means NO XFF trust at
        all — every request keys on REMOTE_ADDR (the visible degraded
        posture, never a fabricated one)."""
        from common.ratelimit import client_ip_from_trusted_proxy

        spoofed = _request("203.0.113.9", "9.9.9.9, 1.2.3.4")
        assert client_ip_from_trusted_proxy(spoofed) == "203.0.113.9"

    @override_settings(TRUSTED_PROXIES=["10.0.0.1"])
    def test_trusted_proxy_without_forward_header_keys_on_remote(self) -> None:
        """No XFF header from the trusted proxy: REMOTE_ADDR (the
        shared-bucket posture the P101 resolver already documented)."""
        from common.ratelimit import client_ip_from_trusted_proxy

        no_header = _request("10.0.0.1")
        assert client_ip_from_trusted_proxy(no_header) == "10.0.0.1"

    @override_settings(TRUSTED_PROXIES=["10.0.0.1"])
    def test_the_multi_proxy_list_is_honoured(self) -> None:
        """The comma-separated env knob parses to the full list."""
        from common.ratelimit import client_ip_from_trusted_proxy

        via_second = _request("10.0.0.2", "9.9.9.9, 1.2.3.4")
        with override_settings(TRUSTED_PROXIES=["10.0.0.1", "10.0.0.2"]):
            assert client_ip_from_trusted_proxy(via_second) == "1.2.3.4"
        # outside the list: the chain is ignored again
        assert client_ip_from_trusted_proxy(via_second) == "10.0.0.2"


# ---------------------------------------------------------------------------
# 2. the production boot check — the spoofable shape refuses to boot
# ---------------------------------------------------------------------------


class TestTheProductionBootCheck:
    def _import_production(self, monkeypatch, **env):
        import copy
        import sys

        strong_key = "a" * 64
        for mod in list(sys.modules):
            if mod.startswith("config.settings"):
                del sys.modules[mod]
        monkeypatch.setenv("SECRET_KEY", strong_key)
        monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")
        for key, value in env.items():
            monkeypatch.setenv(key, value)
        import config.settings.base as base  # noqa: F401 — the snapshot anchor

        snapshot = copy.deepcopy(base.LOGGING)
        import config.settings.production as production  # noqa: F401

        return base, snapshot, production

    def test_meta_key_with_empty_trusted_proxies_refuses_to_boot(self, monkeypatch) -> None:
        """THE boot row: ``RATELIMIT_IP_META_KEY`` active with an empty
        ``TRUSTED_PROXIES`` — production must refuse to start (the
        audit's own ask: an empty trusted list means every client
        could dictate its own throttle key)."""
        import pytest as _pytest

        with _pytest.raises(ImproperlyConfigured):
            self._import_production(
                monkeypatch,
                RATELIMIT_IP_META_KEY="common.ratelimit.client_ip_from_trusted_proxy",
                TRUSTED_PROXIES="",
            )

    def test_meta_key_with_the_trusted_list_boots(self, monkeypatch) -> None:
        """The healthy shape: the knob set AND the proxy list set —
        production imports cleanly (the pair the docs prescribe)."""
        base, snapshot, production = self._import_production(
            monkeypatch,
            RATELIMIT_IP_META_KEY="common.ratelimit.client_ip_from_trusted_proxy",
            TRUSTED_PROXIES="10.0.0.1",
        )
        assert production.TRUSTED_PROXIES == ["10.0.0.1"]
        assert production.RATELIMIT_IP_META_KEY == "common.ratelimit.client_ip_from_trusted_proxy"
        # the copy-on-write doctrine (the P11 precedent): base's shared
        # LOGGING dict untouched by the production import
        assert snapshot == base.LOGGING

    def test_unset_meta_key_boots_regardless_of_the_list(self, monkeypatch) -> None:
        """The default posture (REMOTE_ADDR keying — spoof-resistant):
        no meta key, no constraint on the proxy list."""
        base, snapshot, production = self._import_production(monkeypatch)
        assert not production.RATELIMIT_IP_META_KEY
        assert production.TRUSTED_PROXIES == []
        assert snapshot == base.LOGGING


# ---------------------------------------------------------------------------
# 3. the base knob + the env template
# ---------------------------------------------------------------------------


class TestTheBaseKnob:
    def test_base_carries_the_knob_defaulting_empty(self) -> None:
        """The knob exists in base settings, defaulting to the empty
        list (fail-closed by default)."""
        import importlib
        import sys

        for mod in list(sys.modules):
            if mod.startswith("config.settings"):
                del sys.modules[mod]
        import config.settings.base as base

        assert list(getattr(base, "TRUSTED_PROXIES", None) or []) == []
        # the setting is a list (the override_settings contract the
        # resolver's gate relies on)
        assert isinstance(getattr(base, "TRUSTED_PROXIES", None), list)
        importlib.reload(base)  # restore (the module-level state)

    def test_the_env_template_carries_the_key(self) -> None:
        """The env sweep gate's own contract: the new knob is templated
        in apps/backend/.env.example (a config() read without a template
        key would drift the sweep gate)."""
        from pathlib import Path

        template = (
            Path(__file__).resolve().parents[2] / ".env.example"
        ).read_text(encoding="utf-8")
        assert "TRUSTED_PROXIES" in template, (
            "apps/backend/.env.example must document the TRUSTED_PROXIES knob"
        )
