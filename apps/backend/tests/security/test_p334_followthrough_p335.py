"""P335 / Wave A — the P334 follow-through (three fresh-eyes reviews of
the P334 diff, every claim re-verified at source or by execution;
docs/REMEDIATION_PLAN_2026-12-30_P335.md §0).

The rows here close what the reviews found in the previous wave's own
work — each RED was measured on the P334 tree before its fix:

- A4 the re-auth counter's cold-key race: ``cache.add`` answers False
  when a racer already created the key, and the P334 code set ``count
  = 1`` regardless — N concurrent wrong passwords on a cold lane
  under-count to one failure;
- A5 a lock whose embedded expiry has passed but whose key still
  lingers (the TTL lands a few ms later) answered "Try again in 0
  minutes" instead of treating the lock as expired;
- A7 "ONE TYPED ENVELOPE" held for ``wrap_response`` and the DRF
  handler only — 18 hand-rolled two-key arms remained in
  ``apps/core/views/auth.py``, the very views answering ``reauth_locked``
  and ``enrolment_expired``;
- A8 the P159 lint degraded SILENTLY to a vacuous green when its
  ledger was missing, and matched raise NAMES (an aliased typed raise
  was invisible);
- A9 the P334 ``stack_seed`` trap (``EXIT INT TERM`` without an
  exit) swallowed SIGTERM — measured with plain bash: the script ran
  on after its child and exited 0;
- A10/A11 comments that state the opposite of the shipped code, and
  the populated-upgrade drill's docstring naming four of its six
  appliers at a rung three versions old;
- A12 the P334 F3/F5 edits carry no direct pin.
"""

from __future__ import annotations

import ast
import importlib.util
import pathlib
import re
import signal
import subprocess
import time
from datetime import timedelta
from typing import Any

import pytest
from django.core.cache import cache
from django.utils import timezone

from apps.core.models import AppUser

REPO = pathlib.Path(__file__).resolve().parents[4]
BACKEND = REPO / "apps" / "backend"
LINT_SCRIPT = REPO / "scripts" / "atomic_error_lint_p159.py"
DOCKER_SCRIPT = BACKEND / "backend_api_service_docker.sh"
DRILL = REPO / "scripts" / "populated_upgrade_parity.py"
PW = "testpassword123"


def _user(email: str) -> AppUser:
    from uuid import uuid4

    user = AppUser.objects.create(
        id=uuid4(), email=email, full_name=f"P335 {email}", is_active=True
    )
    user.set_password(PW)
    user.save()
    return user


def _clear_lane(user: AppUser) -> None:
    cache.delete_many([f"reauth:failures:{user.pk}", f"reauth:locked:{user.pk}"])


@pytest.mark.django_db
class TestTheReauthLaneEdges:
    def test_a4_the_cold_key_race_counts_the_racer(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The cold-key race, walked deterministically: ``cache.incr``
        raises (the key is cold), and by the time ``cache.add`` runs a
        racer has created the key — ``add`` answers False. The count
        must then be the racer's (+1), never a fresh 1 — the P334 code
        set ``count = 1`` regardless, so N concurrent wrong passwords
        on a cold lane under-counted to one failure."""
        from apps.core.services import auth_service

        class _RacyCache:
            """incr: cold on the first call (ValueError), then the
            racer's tally; add: the racer already won (False)."""

            def __init__(self) -> None:
                self.incr_calls = 0
                self.store: dict[str, object] = {}

            def incr(self, key: str) -> int:
                self.incr_calls += 1
                if self.incr_calls == 1:
                    raise ValueError("key not found")
                return auth_service.LOCKOUT_THRESHOLD

            def add(self, key: str, value: object, timeout: int | None = None) -> bool:
                return False  # the racer created it first

            def get(self, key: str) -> object:
                return self.store.get(key)

            def set(self, key: str, value: object, timeout: int | None = None) -> None:
                self.store[key] = value

            def delete(self, key: str) -> None:
                self.store.pop(key, None)

        stub = _RacyCache()
        monkeypatch.setattr(auth_service, "cache", stub)
        user = _user("p335-a4-cold@t.sg")
        auth_service._count_reauth_failure(user)
        assert stub.incr_calls == 2, (
            "a False from cache.add means the key now exists — the count "
            "must be re-read with cache.incr, not assumed to be 1"
        )
        assert stub.store.get(auth_service._REAUTH_LOCKED.format(pk=user.pk)), (
            "the racer's tally + this failure reached the threshold — the "
            "lane lock must be planted"
        )

    def test_a5_an_expired_lock_whose_key_lingers_is_not_a_lock(self) -> None:
        """The lock's VALUE is its own expiry; the cache TTL lands a
        few ms later. A request in that sliver (or under app-host clock
        skew) must see an EXPIRED lock — never "Try again in 0
        minutes" for a correct password."""
        from apps.core.services import auth_service

        user = _user("p335-a5-sliver@t.sg")
        cache.set(
            auth_service._REAUTH_LOCKED.format(pk=user.pk),
            (timezone.now() - timedelta(seconds=5)).isoformat(),
            timeout=900,
        )
        try:
            # the correct password: the expired lock must not refuse it
            auth_service.verify_password_with_lockout(user, PW, reauth=True)
        finally:
            _clear_lane(user)


def _is_two_key_error_envelope(node: ast.Dict) -> bool:
    """The pin's shape rule, per dict literal (P336/D1): a constant
    ``"error"`` key — sibling keys allowed, the pdpa 409 carries
    ``**payload`` beside it — whose value is a dict over exactly
    ``{code, message}`` with NO ``details``. WHATEVER the value nodes
    are (Name / Constant / Call / Attribute / a mix): the P335 filter
    demanded ``ast.Attribute`` values inside a single-key outer dict,
    so 24 Name/Constant/Call-valued literals slipped past it. An
    unpacked inner dict is flagged unless it carries an explicit
    ``details`` key — only the explicit key proves the contract."""
    for key, value in zip(node.keys, node.values, strict=True):
        if not (isinstance(key, ast.Constant) and key.value == "error"):
            continue
        if not isinstance(value, ast.Dict):
            continue
        inner_keys = [k.value for k in value.keys if isinstance(k, ast.Constant)]
        unpacked = any(k is None for k in value.keys)
        if unpacked:
            return "details" not in inner_keys
        return set(inner_keys) == {"code", "message"}
    return False


class TestTheTypedEnvelopeEverywhere:
    # P336/D1 (PRI-01): the pin's ROOTS — every view module (the P335
    # walk) plus the non-view seams that render the envelope with their
    # own hands (the tenant middleware's 403s under common/middleware,
    # the DRF handler's 500 in common/exceptions.py, the Django-level
    # 500 net in config/urls.py).
    _ENVELOPE_ROOTS = (
        *sorted((BACKEND / "apps").glob("*/views")),
        *sorted((BACKEND / "apps").glob("*/views.py")),
        BACKEND / "common",
        BACKEND / "config",
    )
    # P336/D1: the ONE module outside this wave's reach — another agent
    # holds apps/core/views/auth.py (the authentication wave edits it
    # concurrently). Its remaining hand-rolled literals are REPORTED by
    # the wave, never fixed here; the exemption is self-expiring — the
    # moment the module is clean the pin fails on the stale entry,
    # forcing its removal (a forgotten exemption is itself a defect).
    _PENDING_MODULES: set[str] = set()

    @classmethod
    def _offenders(cls) -> list[str]:
        """Every ``relpath:lineno`` where a dict literal matches the
        two-key envelope rule, across the roots above."""
        found: list[str] = []
        for root in cls._ENVELOPE_ROOTS:
            paths = sorted(root.rglob("*.py")) if root.is_dir() else [root]
            for path in paths:
                tree = ast.parse(path.read_text(encoding="utf-8"))
                for node in ast.walk(tree):
                    if isinstance(node, ast.Dict) and _is_two_key_error_envelope(node):
                        found.append(str(path.relative_to(REPO)) + f":{node.lineno}")
        return found

    @pytest.mark.parametrize(
        ("literal", "omits"),
        [
            # the one shape the P335 filter saw
            ('{"error": {"code": e.code, "message": e.message}}', True),
            # the shapes it let through (the P336 RED list, by value kind)
            ('{"error": {"code": "not_found", "message": "x"}}', True),
            ('{"error": {"code": CROSS_SITE, "message": _MSG}}', True),
            ('{"error": {"code": exc.code, "message": str(exc)}}', True),
            ('{"error": {"code": "x", "message": "y"}, **payload}', True),
            ('{"error": {"code": "x", "message": "y", **rest}}', True),
            # the contract's shapes — never findings
            ('{"error": {"code": "x", "message": "y", "details": {}}}', False),
            ('{"error": {"code": "x", "message": "y", "details": d, **rest}}', False),
            ('{"error": "a plain string"}', False),
            ('{"detail": "x", "code": "y"}', False),
        ],
    )
    def test_a7d_the_pin_sees_every_value_kind(self, literal: str, omits: bool) -> None:
        """The matcher's own mutation check: each value kind the P335
        filter was blind to is a finding, and every shape that carries
        ``details`` is not."""
        assignment = ast.parse(f"x = {literal}").body[0]
        assert isinstance(assignment, ast.Assign)
        assert isinstance(assignment.value, ast.Dict)
        assert _is_two_key_error_envelope(assignment.value) is omits, literal

    def test_a7a_no_two_key_envelope_literal_remains_in_the_views(self) -> None:
        """An AST pin over every view module (and the middleware/handler
        seams): the hand-rolled ``{"error": {"code": ..., "message": ...}}``
        literal (no ``details``) must be gone — every typed refusal routes
        through ``_typed_envelope`` or carries ``"details": {}``. The
        P335 filter matched ``ast.Attribute``-valued dicts only; the
        Name/Constant/Call-valued literals (members ×8, fiscal ×3,
        organisations ×2, peppol ×6, pdpa, _same_site, the middleware
        ×2, the 500 handler) were invisible to it."""
        pending = {f"{module}:" for module in self._PENDING_MODULES}
        offenders = [
            site
            for site in self._offenders()
            if not any(site.startswith(prefix) for prefix in pending)
        ]
        assert offenders == [], (
            "a hand-rolled two-key envelope omits `details` — the API "
            "guide's ONE typed envelope: " + ", ".join(offenders)
        )

    def test_a7c_a_pending_module_exemption_is_never_stale(self) -> None:
        """The ratchet on the exemption above: a pending module must
        STILL carry an offender, or the entry is a stale allowance that
        would silently hide the next hand-rolled literal in that module.
        The moment auth.py is clean, this row turns RED and the entry
        must be deleted from ``_PENDING_MODULES``."""
        offenders = self._offenders()
        stale = [
            module
            for module in sorted(self._PENDING_MODULES)
            if not any(site.startswith(f"{module}:") for site in offenders)
        ]
        assert stale == [], (
            "stale pending-module exemption — the module is clean, remove "
            "it from _PENDING_MODULES: " + ", ".join(stale)
        )
        # and the report the wave owes: the exempted sites, by name
        exempted = [
            site
            for site in offenders
            if any(site.startswith(f"{module}:") for module in self._PENDING_MODULES)
        ]
        # P336 continuation: apps/core/views/auth.py is clean (its seven
        # hand-rolled literals carry `details`), so the exemption set is
        # EMPTY and must stay empty — a new two-key literal anywhere fails
        # the row above. While an exemption exists it must name its sites.
        assert exempted or not self._PENDING_MODULES, (
            "each pending module must name its remaining sites"
        )

    @pytest.mark.django_db
    def test_a7b_the_auth_mfa_refusal_carries_details(
        self, auth_client: Any
    ) -> None:
        """Through the HTTP seam: the enrolment begin's wrong-password
        refusal carries ``details: {}`` like every other typed
        refusal."""
        response = auth_client.post(
            "/api/v1/auth/mfa/", {"password": "definitely-wrong-password"}, format="json"
        )
        assert response.status_code == 400, getattr(response, "data", None)
        body = response.json()
        assert body["error"]["code"] == "invalid_credentials"
        assert body["error"]["details"] == {}


def _load_lint() -> Any:
    spec = importlib.util.spec_from_file_location("atomic_lint_p335", LINT_SCRIPT)
    assert spec is not None and spec.loader is not None
    mod: Any = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestTheLintFailsLoudly:
    def test_a8a_a_missing_ledger_is_fatal(self) -> None:
        """With no ledger on disk the P334 lint answered
        ``{"LedgerSGException"}`` and printed OK — a vacuous green over
        every raise in the tree. It must refuse to run."""
        lint = _load_lint()
        lint._TYPED_NAMES = None
        lint._EXCEPTION_LEDGERS = (pathlib.Path("/nonexistent/exceptions.py"),)
        with pytest.raises(SystemExit, match="ledger"):
            lint.typed_raise_names()

    def test_a8b_an_aliased_typed_raise_is_seen(
        self, tmp_path: pathlib.Path
    ) -> None:
        """``from common.exceptions import ValidationError as _Ve`` then
        ``raise _Ve(...)`` after a write: the P334 matcher read raise
        NAMES, so the alias slipped past the gate."""
        lint = _load_lint()
        module = tmp_path / "svc.py"
        module.write_text(
            "from common.exceptions import ValidationError as _Ve\n"
            "from apps.core.models import AppUser\n"
            "\n"
            "def f() -> None:\n"
            "    AppUser.objects.create(email='x@t.sg')\n"
            "    raise _Ve('no')\n",
            encoding="utf-8",
        )
        findings = lint.check_file(module)
        assert findings and "typed raise" in findings[0], (
            "an aliased typed raise after a write must be a finding"
        )


def _stack_seed_trap_line() -> str:
    text = DOCKER_SCRIPT.read_text(encoding="utf-8")
    start = text.index("stack_seed() {")
    body = text[start : start + 6000]
    match = re.search(r"^\s*(trap '.*api_log.*' [A-Z ]+)$", body, re.M)
    assert match, "stack_seed must carry its temp-log trap"
    return match.group(1).strip()


class TestTheStackSeedTrap:
    def test_a9_sigterm_stops_the_seed(self, tmp_path: pathlib.Path) -> None:
        """The script's OWN trap line, embedded verbatim in a 3-line
        harness: SIGTERM addressed to the script must stop it. The
        P334 shape (``EXIT INT TERM`` with no exit) replaced the default
        terminate action — the harness ran on after its child and
        exited 0 (a CI timeout or ``kill`` could not stop the seeding)."""
        harness = tmp_path / "harness.sh"
        harness.write_text(
            "#!/usr/bin/env bash\n"
            "api_log=$(mktemp)\n"
            f"{_stack_seed_trap_line()}\n"
            "sleep 2\n"
            'echo "AFTER-CHILD: seeding continued"\n',
            encoding="utf-8",
        )
        proc = subprocess.Popen(
            ["bash", str(harness)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        time.sleep(0.5)
        proc.send_signal(signal.SIGTERM)
        out, _err = proc.communicate(timeout=30)
        assert proc.returncode != 0, "SIGTERM must terminate the seed script"
        assert "AFTER-CHILD" not in out, "the script ran on past SIGTERM"


class TestTheCommentsTellTheTruth:
    @pytest.mark.parametrize(
        ("relpath", "stale", "fresh"),
        [
            (
                "apps/backend/apps/core/services/mfa_service.py",
                "a wrong password here increments the\n    P101 counter",
                "re-auth lane",
            ),
            (
                "apps/backend/apps/core/services/webauthn_service.py",
                "a wrong password trips the P101 lockout",
                "re-auth lane",
            ),
            (
                "apps/backend/common/views.py",
                "``details`` ONLY when the exception carries",
                "``details`` is ALWAYS present",
            ),
            (
                "apps/backend/tests/security/test_wrap_response_typed_map_p334.py",
                "The TESTING profile's LOGGING carries ``disable_existing_loggers:\n    True``",
                "False",
            ),
        ],
    )
    def test_a10_the_wave_stale_comments_are_corrected(
        self, relpath: str, stale: str, fresh: str
    ) -> None:
        flat = " ".join((REPO / relpath).read_text(encoding="utf-8").split())
        assert " ".join(stale.split()) not in flat, (
            f"{relpath}: a comment states the pre-P334 behaviour"
        )
        assert " ".join(fresh.split()) in flat, (
            f"{relpath}: the corrected wording must be present"
        )

    def test_a11a_the_drill_comment_names_every_chain_member(self) -> None:
        text = DRILL.read_text(encoding="utf-8")
        match = re.search(r"^THE_CHAIN = \[(.*?)^\]", text, re.M | re.S)
        assert match, "the drill must carry THE_CHAIN"
        members = re.findall(r'"([^"]+\.py)"', match.group(1))
        comment = text[: text.index("THE_CHAIN = [")]
        missing = [m for m in members if m not in comment]
        assert missing == [], (
            "the chain comment must name every applier (it lagged at four "
            f"of six): {missing}"
        )

    def test_a11b_the_drill_docstring_names_the_header_rung(self) -> None:
        schema = (BACKEND / "database_schema.sql").read_text(encoding="utf-8")[:2000]
        header = re.search(r"Version:\s+(v?\d+\.\d+\.\d+)", schema)
        assert header, "the schema header must carry its version"
        rung = header.group(1).lstrip("v")
        text = DRILL.read_text(encoding="utf-8")
        assert f"v{rung}" in text[:4000], (
            f"the drill's docstring must name the current header rung v{rung} "
            "(it said v1.2.106)"
        )

    def test_a12_the_p334_ops_edits_carry_their_pins(self) -> None:
        text = DOCKER_SCRIPT.read_text(encoding="utf-8")
        start = text.index("stack_test() {")
        body = text[start : start + 8000]
        assert "stack_test: apt-get could not install" in body, (
            "the contained pytest lane's apt-get failure must abort (P334/F3)"
        )
        applier = (REPO / "scripts" / "apply_p331_rung.py").read_text(encoding="utf-8")
        assert "except ValueError" in applier and "SystemExit" in applier, (
            "the rung applier's marker lookups must refuse with a typed "
            "exit, never a raw ValueError (P334/F5)"
        )
