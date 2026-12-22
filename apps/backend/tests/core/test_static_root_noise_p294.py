"""P294 — the whitenoise noise closure (the warnings ratchet's own subject).

The P266 third-party warnings ratchet (scripts/warnings_ratchet.py, the
tests/core + tests/gst family scope) exists to watch the aware-clock and
third-party deprecation families — the signals that matter. But ~97% of
its pinned count was one dev-environment artifact: WhiteNoiseMiddleware
re-reads STATIC_ROOT on EVERY test-Client middleware load, and a missing
``staticfiles/`` directory answers one ``UserWarning: No directory at:
.../staticfiles/`` per client — 196 copies of pure noise at the P268
pin, 199 at P294's tree (the P274/P275/P282 waves' three new
client-instantiating family tests grew it past the pin; the ratchet is
a manual gate outside CI, so no session between 542 and 594 caught it).

The measured proof this session: the P268 tree in this environment
re-measures exactly 196 (the pin is honest); the +3 is the tree's own
growth, all three new warnings the SAME whitenoise class.

The contract this file pins:
  w1 — a fresh test Client's middleware load answers ZERO
       ``No directory at`` warnings (the session fixture ensures
       STATIC_ROOT exists before the first Client loads — the same
       contract ``collectstatic`` gives production);
  w2 — the conftest session fixture is the mechanism (STATIC_ROOT
       exists by the time any test runs — on a fresh checkout without
       the fixture this is the RED shape: the middleware warns and the
       directory is absent).
"""

from __future__ import annotations

import warnings
from pathlib import Path

from django.conf import settings
from django.test import Client

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_w2_the_session_fixture_ensures_static_root() -> None:
    """The session-scoped autouse fixture (tests/conftest.py) has run
    before this test — STATIC_ROOT exists on disk, whatever the fresh
    checkout's state."""
    static_root = Path(settings.STATIC_ROOT)
    assert static_root.is_dir(), (
        "the P294 session fixture must ensure STATIC_ROOT exists before "
        "the first test Client loads (the whitenoise noise closure)"
    )


def test_w1_the_middleware_loads_without_the_missing_dir_warning() -> None:
    """A Client's first request builds the middleware chain; the
    whitenoise middleware's add_files(STATIC_ROOT) must answer zero
    UserWarnings — the 'No directory at' family stays closed."""
    client = Client()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        # the first request is what loads the middleware chain
        # (ClientHandler.__call__ -> load_middleware); any route answers,
        # and a 404 probe needs no database (the chain loads before
        # URL resolution)
        client.get("/__p294_middleware_probe__")
    noise = [w for w in caught if "No directory at" in str(w.message)]
    assert not noise, (
        "the whitenoise staticfiles noise is back: "
        f"{[str(w.message) for w in noise]}"
    )
