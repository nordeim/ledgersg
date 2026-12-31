"""PR-4/FIX-5 + FIX-6 — the substrate tools' own doctrine (P307/Wave C).

The PR-4 finding pair (V-11/V-12, validated at source this session):
the three self-bootstrapping substrate tools (reset_substrate,
compact_demo_substrate, gc_probe_orgs) each carried a ``DB_*``
setdefault block BEFORE ``django.setup()`` — hardcoding the dev DB
coordinates into the tool instead of letting the development settings
resolve them the way the live app resolves them (decouple: ``.env``
first-class, a genuinely exported OS env var still winning); and the
compactor's Redis sweep read the RAW ``os.environ`` REDIS_URL —
resolving the configured universe through a lane the app itself never
uses (the settings' ``CACHES["default"]["LOCATION"]`` is the app's
own answer), so a spawned tool whose process env carries no REDIS_URL
while the settings point elsewhere swept the WRONG universe.

RED-first at HEAD: the pristine HEAD copies carry the blocks
(``git show HEAD:scripts/reset_substrate.py`` — the value-matched
``("DB_HOST", "127.0.0.1")`` loop answers at HEAD), so t1 answers RED
against HEAD's pristine copies and GREEN after FIX-5 (this session's
live proof); t2/t3 pin FIX-6's resolution order.
"""

from __future__ import annotations

import importlib.util
import logging
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any
from urllib.parse import urlparse

import pytest
import redis
from django.test import override_settings

if TYPE_CHECKING:
    from pytest import MonkeyPatch

REPO_ROOT = Path(__file__).resolve().parents[4]
SCRIPTS_DIR = REPO_ROOT / "scripts"

TOOLS = (
    "reset_substrate.py",
    "compact_demo_substrate.py",
    "gc_probe_orgs.py",
)

COMPACTOR = SCRIPTS_DIR / "compact_demo_substrate.py"

ORG_ID = "11111111-1111-1111-1111-111111111111"


class _RecordingRedis:
    """A redis.Redis stand-in: every construction's kwargs are recorded
    (the sweep's client construction is the unit under test); the
    delete answers 0 and the close is a no-op.

    ``from_url`` (the F5 construction path for the CONFIGURED universe)
    resolves the URL exactly as redis-py does — ``ConnectionPool.from_url``
    plus the pool's own connection class, constructed but never connected
    — so the recorded entry carries the connection's EFFECTIVE kwargs:
    the URL's credentials, db, TLS options and socket path, plus ``url``
    itself. ``ssl`` is projected from the resolved connection class
    (redis-py expresses ``rediss://`` as ``SSLConnection``, never as an
    ``ssl`` kwarg)."""

    constructed: list[dict[str, Any]] = []

    def __init__(self, _record: bool = True, **kwargs: Any) -> None:
        if _record:
            type(self).constructed.append(kwargs)

    @classmethod
    def from_url(cls, url: str, **kwargs: Any) -> _RecordingRedis:
        pool = redis.ConnectionPool.from_url(url, **kwargs)
        conn = pool.connection_class(**pool.connection_kwargs)
        cls.constructed.append(
            {
                "url": url,
                **pool.connection_kwargs,
                # a unix-socket connection carries a path, never host/port
                "host": getattr(conn, "host", None),
                "port": getattr(conn, "port", None),
                "db": conn.db,
                "password": conn.password,
                "username": conn.username,
                "ssl": isinstance(conn, redis.SSLConnection),
            }
        )
        return cls(_record=False, connection_pool=pool)

    def delete(self, *keys: str) -> int:
        return 0

    def close(self) -> None:
        return None


def _sweep(monkeypatch: MonkeyPatch, location: str) -> list[dict[str, Any]]:
    """Run the compactor's raw sweep against ``location`` (the settings'
    cache universe) with redis.Redis recorded and the account query
    empty; return the client constructions in order."""
    compactor = _load_compactor("p336d3")
    _RecordingRedis.constructed = []
    monkeypatch.setattr(redis, "Redis", _RecordingRedis)
    # the sweep's own key list walks the org's accounts — empty here
    monkeypatch.setattr(
        "apps.core.models.Account",
        SimpleNamespace(
            objects=SimpleNamespace(
                filter=lambda **_f: SimpleNamespace(
                    values_list=lambda *_a, **_kw: []
                )
            )
        ),
    )
    with override_settings(
        CACHES={
            "default": {
                "BACKEND": "django.core.cache.backends.redis.RedisCache",
                "LOCATION": location,
            }
        }
    ):
        compactor.sweep_cache_keys(SimpleNamespace(id=ORG_ID))
    return list(_RecordingRedis.constructed)


def _load_compactor(tag: str) -> Any:
    """The P295 idiom — the script loaded under a unique name (the
    import-time bootstrap re-runs harmlessly under pytest; the
    compactor's ``logging.disable(CRITICAL)`` is undone right after so
    later tests in the session keep their log-based assertions)."""
    name = f"compactor_pr4_{tag}"
    spec = importlib.util.spec_from_file_location(name, str(COMPACTOR))
    assert spec is not None and spec.loader is not None
    mod: Any = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    logging.disable(logging.NOTSET)
    return mod


class TestTheSetdefaultRemovalPr4:
    """FIX-5: the tools resolve the DB_* family through the
    development settings (decouple), never through their own
    hardcoded loop — the source-truth text pins (the p80 precedent)."""

    @pytest.mark.parametrize("tool", TOOLS)
    def test_t1_no_db_setdefault_block_remains(self, tool: str) -> None:
        src = (SCRIPTS_DIR / tool).read_text(encoding="utf-8")
        assert '("DB_HOST", "127.0.0.1")' not in src, (
            f"{tool}: the DB_* setdefault block is gone (PR-4/FIX-5) — "
            "the development settings resolve the DB_* family through "
            "decouple exactly as the live app does"
        )
        assert '("DB_NAME", "ledgersg_dev")' not in src, (
            f"{tool}: the whole DB_* loop is gone with it"
        )

    @pytest.mark.parametrize("tool", TOOLS)
    def test_t1b_the_django_bootstrap_stays(self, tool: str) -> None:
        """The setdefault deletion never touches the bootstrap itself:
        the settings-module setdefault and the django.setup() call
        stay (the tools are still self-bootstrapping)."""
        src = (SCRIPTS_DIR / tool).read_text(encoding="utf-8")
        assert 'os.environ.setdefault("DJANGO_SETTINGS_MODULE", ' in src, (
            f"{tool}: the DJANGO_SETTINGS_MODULE setdefault stays (the "
            "bootstrap's own line)"
        )
        assert "django.setup()" in src, (
            f"{tool}: the django.setup() call stays"
        )


class TestTheConfiguredRedisUniversePr4:
    """FIX-6: the sweep resolves the configured universe the way the
    app resolves it — settings' CACHES LOCATION first, raw
    os.environ second, the loopback default last."""

    def test_t2_the_sweep_includes_both_universes(self) -> None:
        """The configured universe (the settings-parsed host) AND the
        loopback companion both appear in the sweep targets — the
        P58-H3 belt-and-braces, deduplicated."""
        compactor = _load_compactor("t2")
        sentinel = "redis://10.11.12.13:6399/5"
        with override_settings(
            CACHES={
                "default": {
                    "BACKEND": "django.core.cache.backends.redis.RedisCache",
                    "LOCATION": sentinel,
                }
            }
        ):
            pairs = compactor._redis_sweep_targets()
        assert ("10.11.12.13", 6399) in pairs, (
            "the configured universe (the settings' CACHES LOCATION "
            "host) is swept"
        )
        assert ("127.0.0.1", 6379) in pairs, (
            "the loopback companion stays (the P58-H3 belt-and-braces)"
        )

    def test_t3_settings_first(self, monkeypatch: MonkeyPatch) -> None:
        compactor = _load_compactor("t3a")
        monkeypatch.setenv("REDIS_URL", "redis://10.20.30.40:6380/1")
        with override_settings(
            CACHES={
                "default": {
                    "BACKEND": "django.core.cache.backends.redis.RedisCache",
                    "LOCATION": "redis://10.11.12.13:6399/5",
                }
            }
        ):
            url = compactor._configured_redis_url()
        assert url == "redis://10.11.12.13:6399/5", (
            "the settings' CACHES LOCATION wins over the raw env var "
            "(the app's own resolution order)"
        )

    def test_t3b_raw_env_second(self, monkeypatch: MonkeyPatch) -> None:
        compactor = _load_compactor("t3b")
        monkeypatch.setenv("REDIS_URL", "redis://10.20.30.40:6380/1")
        # the settings lane answers nothing: no LOCATION key at all
        with override_settings(
            CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
        ):
            url = compactor._configured_redis_url()
        assert url == "redis://10.20.30.40:6380/1", (
            "with the settings lane empty, the raw os.environ REDIS_URL "
            "answers (the second lane)"
        )

    def test_t3c_the_loopback_default_last(self, monkeypatch: MonkeyPatch) -> None:
        compactor = _load_compactor("t3c")
        monkeypatch.delenv("REDIS_URL", raising=False)
        with override_settings(
            CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
        ):
            url = compactor._configured_redis_url()
        assert url == "redis://127.0.0.1:6379/0", (
            "with both lanes empty, the loopback default answers (the "
            "historical default, byte-identical)"
        )

    def test_t3d_the_sweep_target_function_rides_the_resolver(self) -> None:
        """The wiring pin: ``_redis_sweep_targets`` calls the resolver
        (the FIX-6 call-site), never the raw ``os.environ.get``
        directly — the source-truth form."""
        src = COMPACTOR.read_text(encoding="utf-8")
        assert "url = _configured_redis_url()" in src, (
            "the sweep reads the configured universe through the "
            "resolver (PR-4/FIX-6's own call-site shape)"
        )
        assert 'url = os.environ.get("REDIS_URL"' not in src, (
            "the raw env read is gone from the sweep (the lane the app "
            "itself never uses)"
        )


class TestTheSweepHonoursTheUrlPasswordP336:
    """P336/D3 (the wave's OPS-01 row — the plan's OPS-02): the raw
    cross-universe sweep opened every client with ``host=, port=, db=``
    ONLY. A REDIS_URL of the ``redis://:secret@host:port/db`` shape (the
    repo's own convention allows it) answered NOAUTH on every delete and
    the sweep logged "unreachable — skipped" — the stale dashboard mirror
    survived the compaction. The client now carries the URL's OWN
    credentials, decoded the way redis-py's ``Redis.from_url`` decodes
    them; the host/port sweep semantics (the configured universe + the
    loopback companion, db 0 and db 1 each) are unchanged."""

    def test_d3a_the_configured_universe_carries_the_password(
        self, monkeypatch: MonkeyPatch
    ) -> None:
        constructed = _sweep(monkeypatch, "redis://:s3cret@10.11.12.13:6399/5")
        configured = [kw for kw in constructed if kw["host"] == "10.11.12.13"]
        assert {kw["db"] for kw in configured} == {0, 1}, constructed
        assert all(kw["password"] == "s3cret" for kw in configured), constructed
        assert all(kw["port"] == 6399 for kw in configured), constructed
        # the loopback companion is the passwordless local-dev default — an
        # AUTH against a passwordless Redis is itself refused
        companion = [kw for kw in constructed if kw["host"] == "127.0.0.1"]
        assert {kw["db"] for kw in companion} == {0, 1}, constructed
        assert all(kw["password"] is None for kw in companion), constructed

    def test_d3b_a_passwordless_url_constructs_passwordless_clients(
        self, monkeypatch: MonkeyPatch
    ) -> None:
        """Nothing breaks when the URL carries no password: every client
        is constructed exactly as before (the historical shape)."""
        constructed = _sweep(monkeypatch, "redis://10.11.12.13:6399/5")
        assert len(constructed) == 4, constructed
        assert all(kw["password"] is None for kw in constructed), constructed
        assert {(kw["host"], kw["db"]) for kw in constructed} == {
            ("10.11.12.13", 0),
            ("10.11.12.13", 1),
            ("127.0.0.1", 0),
            ("127.0.0.1", 1),
        }, constructed

    def test_d3c_a_password_on_the_loopback_universe_applies(
        self, monkeypatch: MonkeyPatch
    ) -> None:
        """The configured universe IS the loopback pair (deduplicated):
        its password rides both db clients — never dropped by the
        companion logic."""
        constructed = _sweep(monkeypatch, "redis://:loopback-pw@127.0.0.1:6379/0")
        assert len(constructed) == 2, constructed
        assert all(kw["password"] == "loopback-pw" for kw in constructed), constructed
        assert {kw["db"] for kw in constructed} == {0, 1}, constructed

    def test_d3d_the_credentials_decode_like_redis_from_url(
        self, monkeypatch: MonkeyPatch
    ) -> None:
        """redis-py's own ``parse_url`` decoding: percent-unquoted, the
        username alongside the password (ACL shape)."""
        constructed = _sweep(monkeypatch, "redis://app:p%40ss@10.11.12.13:6399/5")
        configured = [kw for kw in constructed if kw["host"] == "10.11.12.13"]
        assert all(kw["password"] == "p@ss" for kw in configured), constructed
        assert all(kw["username"] == "app" for kw in configured), constructed

    def test_d3e_the_sweep_targets_api_is_unchanged(self) -> None:
        """The PR-4-pinned ``(host, port)`` pairs stay 2-tuples — the
        credentials ride a separate channel, never a widened tuple."""
        compactor = _load_compactor("d3e")
        with override_settings(
            CACHES={
                "default": {
                    "BACKEND": "django.core.cache.backends.redis.RedisCache",
                    "LOCATION": "redis://:s3cret@10.11.12.13:6399/5",
                }
            }
        ):
            pairs = compactor._redis_sweep_targets()
        assert ("10.11.12.13", 6399) in pairs, pairs
        assert ("127.0.0.1", 6379) in pairs, pairs
        assert all(len(pair) == 2 for pair in pairs), pairs


class TestTheSweepSpeaksTlsP338:
    """P338 (the register's C2): a ``rediss://`` (TLS) REDIS_URL — the
    redis-py convention the repo's settings allow — was swept with a
    PLAINTEXT client: ``_redis_sweep_endpoints`` parsed the URL for
    host/port/credentials but never carried the scheme to the
    construction, so every delete answered a TLS port with a plaintext
    handshake and the sweep logged "unreachable — skipped" (the stale
    mirror survived — the same no-op class P336/D3 closed for
    credentials). The scheme rides the endpoint tuple now; the client
    is constructed with ``ssl=(scheme == "rediss")`` (redis-py 6.x's
    boolean — SSLConnection underneath)."""

    def test_c2a_a_tls_url_constructs_tls_clients(self, monkeypatch: MonkeyPatch) -> None:
        """``rediss://:secret@host:6399`` — the configured universe's
        clients are TLS (``ssl=True``), the credentials still riding
        (the D3 contract holds over TLS too); the loopback companion
        stays plaintext (the local-dev convention)."""
        constructed = _sweep(monkeypatch, "rediss://:s3cret@10.11.12.13:6399/5")
        configured = [kw for kw in constructed if kw["host"] == "10.11.12.13"]
        assert {kw["db"] for kw in configured} == {0, 1}, constructed
        assert all(kw["ssl"] is True for kw in configured), constructed
        assert all(kw["password"] == "s3cret" for kw in configured), constructed
        companion = [kw for kw in constructed if kw["host"] == "127.0.0.1"]
        assert {kw["db"] for kw in companion} == {0, 1}, constructed
        assert all(kw["ssl"] is False for kw in companion), constructed

    def test_c2b_a_plaintext_url_constructs_plaintext_clients(
        self, monkeypatch: MonkeyPatch
    ) -> None:
        """The historical shape stays: a ``redis://`` URL constructs
        every client plaintext (``ssl=False`` — the explicit default,
        never a TLS handshake against a plaintext port)."""
        constructed = _sweep(monkeypatch, "redis://:s3cret@10.11.12.13:6399/5")
        assert len(constructed) == 4, constructed
        assert all(kw["ssl"] is False for kw in constructed), constructed

    def test_c2c_the_endpoint_carries_the_scheme(self) -> None:
        """The wiring pin: the CONFIGURED endpoint carries the URL — its
        scheme rides the URL the client is built from (``from_url``, never
        a re-parse at the call site) — and the loopback companion carries
        no URL (the plaintext construction). Pinned by the named field:
        the pre-F5 row read the private tuple POSITION ``ep[4]`` (the
        auditor's over-pin), which the F5 tuple no longer has."""
        compactor = _load_compactor("c2c")
        with override_settings(
            CACHES={
                "default": {
                    "BACKEND": "django.core.cache.backends.redis.RedisCache",
                    "LOCATION": "rediss://:s3cret@10.11.12.13:6399/5",
                }
            }
        ):
            endpoints = compactor._redis_sweep_endpoints()
        configured = [ep for ep in endpoints if ep.host == "10.11.12.13"]
        assert configured and all(
            urlparse(ep.url).scheme == "rediss" for ep in configured
        ), endpoints
        companion = [ep for ep in endpoints if ep.host == "127.0.0.1"]
        assert companion and all(ep.url == "" for ep in companion), endpoints


class TestTheSetupPgGuardRiderP307:
    """C3 (the P306-registered environment-side row): the P63/M2
    guard's DIRECTORY probe alone cannot see FILE-level loss WITHIN a
    surviving directory — the sixth recycle kept timezonesets/ whole
    but dropped its Default member. The rider adds the Default FILE
    probe to the same guard (the source-truth text pin)."""

    GUARD = (
        REPO_ROOT / "docs" / "setup_pg_z.sh"
    )

    def test_c3_the_guard_probes_the_default_file(self) -> None:
        src = self.GUARD.read_text(encoding="utf-8")
        assert (
            '[ ! -f "${PG_ROOT}/usr/share/postgresql/'
            '${PG_MAJOR}/timezonesets/Default" ]' in src
        ), (
            "the guard probes the Default FILE (the file-level loss "
            "class the directory probe cannot see)"
        )
        assert (
            '[ ! -d "${PG_ROOT}/usr/share/postgresql/'
            '${PG_MAJOR}/timezonesets" ]' in src
        ), (
            "the directory probe stays (the original P63/M2 class)"
        )
        # the probes live in the SAME guard (one re-extraction arm):
        # the file probe is a disjunct of the initdb/directory if
        guard_idx = src.index("if [ ! -x ")
        file_idx = src.index('[ ! -f "${PG_ROOT}/usr/share/postgresql/')
        then_idx = src.index("then", guard_idx)
        assert guard_idx < file_idx < then_idx, (
            "the Default file probe is a member of the guard's if-arm "
            "(the same re-extraction decision), not a stray check"
        )


def _from_url_calls(constructed: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The recorded constructions that went through ``Redis.from_url``."""
    return [kw for kw in constructed if "url" in kw]


class TestTheConfiguredUniverseIsBuiltFromTheUrl:
    """F5 (the follow-up audit of the P338/C2 rows): the CONFIGURED
    universe's client was built from ``urlparse`` + kwargs — host, port,
    username, password and an ``ssl`` boolean — so every OTHER option the
    URL carried was dropped: the TLS family (``ssl_ca_certs``,
    ``ssl_cert_reqs``, ``ssl_check_hostname`` — a private-CA ``rediss://``
    URL failed verification against the default trust store) and the
    whole ``unix://`` form (no hostname — the configured universe was not
    swept at all). redis-py's own ``Redis.from_url`` decodes every URL
    option; the configured universe's client is built with it now (the
    loopback companion stays the plaintext, passwordless construction).

    One redis-py fact shapes the call: ``from_url`` lets the URL's OWN db
    (``?db=``, then the path) beat the ``db=`` keyword ("querystring
    arguments always win"), so a URL carrying one would have pinned both
    sweep clients to it — db 0 unswept, the URL's db swept twice. The
    sweep hands ``from_url`` the URL with its db selectors removed and
    selects the db itself, so BOTH dev universes are still swept."""

    def test_f5a_a_tls_url_reaches_from_url_with_its_query_intact(
        self, monkeypatch: MonkeyPatch
    ) -> None:
        constructed = _sweep(monkeypatch, "rediss://host:6379/1?ssl_ca_certs=/x/ca.pem")
        calls = _from_url_calls(constructed)
        assert calls, constructed
        for kw in calls:
            parsed = urlparse(kw["url"])
            assert parsed.scheme == "rediss", kw
            assert parsed.query == "ssl_ca_certs=/x/ca.pem", (
                "the URL's query — the TLS options — must reach from_url intact",
                kw,
            )
            assert kw["db"] in (0, 1), kw
            assert kw["socket_connect_timeout"] == 2 and kw["socket_timeout"] == 2, kw

    def test_f5b_the_url_s_tls_options_ride_the_client(
        self, monkeypatch: MonkeyPatch
    ) -> None:
        """The effective connection carries every TLS option the URL
        named — the pre-F5 client kept ``ssl=True`` and nothing else."""
        constructed = _sweep(
            monkeypatch,
            "rediss://host:6379/1?ssl_ca_certs=/x/ca.pem&ssl_cert_reqs=none"
            "&ssl_check_hostname=false",
        )
        calls = _from_url_calls(constructed)
        assert len(calls) == 2, constructed
        for kw in calls:
            assert kw["ssl"] is True, kw
            assert kw["ssl_ca_certs"] == "/x/ca.pem", kw
            assert kw["ssl_cert_reqs"] == "none", kw
            assert kw["ssl_check_hostname"] is False, kw

    def test_f5c_a_unix_socket_url_reaches_from_url(
        self, monkeypatch: MonkeyPatch
    ) -> None:
        """``unix://`` carries no hostname — the pre-F5 endpoint builder
        dropped the configured universe entirely (``if parsed.hostname``);
        the socket universe is swept now, the loopback companion still
        plaintext TCP."""
        constructed = _sweep(monkeypatch, "unix:///tmp/redis.sock?db=0")
        calls = _from_url_calls(constructed)
        assert len(calls) == 2, constructed
        for kw in calls:
            assert kw["url"].startswith("unix://"), kw
            assert kw["path"] == "/tmp/redis.sock", kw
            assert kw["db"] in (0, 1), kw
        companion = [kw for kw in constructed if "url" not in kw]
        assert {kw["host"] for kw in companion} == {"127.0.0.1"}, constructed
        assert all(kw["ssl"] is False for kw in companion), constructed

    @pytest.mark.parametrize(
        "location",
        [
            "redis://:s3cret@10.11.12.13:6399/5",
            "redis://:s3cret@10.11.12.13:6399?db=7",
        ],
    )
    def test_f5d_a_url_db_never_pins_the_sweep(
        self, monkeypatch: MonkeyPatch, location: str
    ) -> None:
        """The sweep still covers db 0 AND db 1 of the configured universe
        when the URL carries its own db (the path form and the ``?db=``
        form) — the URL's db never reaches ``from_url``."""
        constructed = _sweep(monkeypatch, location)
        calls = _from_url_calls(constructed)
        assert {kw["db"] for kw in calls} == {0, 1}, constructed
        for kw in calls:
            parsed = urlparse(kw["url"])
            assert parsed.path in ("", "/") and "db=" not in parsed.query, kw
            assert kw["password"] == "s3cret", kw
            assert kw["port"] == 6399, kw
