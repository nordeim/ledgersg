"""P334 / Wave F9 — an in-process ``django.setup()`` must not orphan the
session's loggers (the fourth reproduction of the class P161 named "the
full-run root cause").

Measured this wave with a per-test trace of the logging state across the
whole suite: the first full run failed ``test_wrap_response_typed_map_p334``
f2b ALONE-AFTER-THE-SUITE (it passed in isolation) — ``caplog`` saw no
record. The trace: at ``tests/peppol/test_transmission_lifecycle_p81.py::
TestBeatTaskSeeding::test_seed_script_is_idempotent`` every PRE-EXISTING
logger — ``common``, ``common.views`` — flipped to ``disabled = True`` and
stayed so for the remaining ~2850 tests. That test loads
``scripts/seed_beat_tasks.py`` in-process; the script's import-time
``django.setup()`` re-runs ``configure_logging`` → ``dictConfig(LOGGING)``
(``django.setup()`` is idempotent for the app registry, NEVER for logging);
the TESTING profile carried ``disable_existing_loggers: True`` and CPython's
``_handle_existing_loggers`` marks every logger created before the call
disabled. A disabled logger emits NOTHING regardless of handlers or levels —
so every later root-handler (``caplog``) assertion on an earlier-created
logger was vacuous for "not logged" rows and a surprise failure for "logged"
rows (P161's third reproduction; its fix was a per-test flag clear).

The fix is the one-line root cause — the testing profile stops orphaning
(``disable_existing_loggers: False``) — not a fourth per-test workaround.
Both rows are order-proof: they build the hazard themselves, so they are RED
on the orphaning profile in isolation AND in the full run.
"""

from __future__ import annotations

import importlib.util
import logging
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Iterator

BACKEND = Path(__file__).resolve().parents[2]
SEED_SCRIPT = BACKEND.parents[1] / "scripts" / "seed_beat_tasks.py"


class _Capture(logging.Handler):
    """A ROOT-level capture handler — ``caplog``'s own mechanism, kept in
    the test's hands so the rows can re-install it AFTER the dictConfig
    run (which replaces the root handlers)."""

    def __init__(self) -> None:
        super().__init__(level=logging.WARNING)
        self.records: list[logging.LogRecord] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(record)

    def install(self) -> None:
        root = logging.getLogger()
        if self not in root.handlers:
            root.addHandler(self)


@contextmanager
def _observed_logging() -> Iterator[_Capture]:
    """Run INSIDE the test body (the call phase): snapshot the root
    handlers exactly as pytest installed them plus every logger's
    ``disabled`` flag, attach the capture, and restore it all after —
    the rows below deliberately re-run the logging configuration."""
    root = logging.getLogger()
    prior_handlers = root.handlers[:]
    prior_level = root.level
    prior_disabled = {
        name: logger.disabled
        for name, logger in root.manager.loggerDict.items()
        if isinstance(logger, logging.Logger)
    }
    capture = _Capture()
    capture.install()
    try:
        yield capture
    finally:
        root.handlers[:] = prior_handlers
        root.setLevel(prior_level)
        for name, disabled in prior_disabled.items():
            logging.getLogger(name).disabled = disabled


class TestAnInProcessSetupMustNotOrphanTheSessionLoggers:
    def test_f9a_django_setup_keeps_a_pre_existing_logger_alive(self) -> None:
        """The mechanism, isolated: ``django.setup()`` re-runs the
        logging configuration. A logger created BEFORE the call must
        still emit afterwards."""
        import django

        with _observed_logging() as capture:
            sentinel = logging.getLogger("p334.f9.pre_existing")
            sentinel.disabled = False
            django.setup()
            assert sentinel.disabled is False, (
                "django.setup() orphaned a pre-existing logger — the "
                "testing profile's disable_existing_loggers must be False "
                "(every later caplog-based 'not logged' row is vacuous)"
            )
            capture.install()
            sentinel.error("p334-f9-still-alive")
        assert [r.getMessage() for r in capture.records] == ["p334-f9-still-alive"]

    def test_f9b_the_seed_script_loaded_the_p81_way_keeps_the_loggers_alive(
        self,
    ) -> None:
        """The measured reproduction: ``scripts/seed_beat_tasks.py``
        imported as a module (the P81 loader) must leave the session's
        loggers as it found them — ``common.views`` is the very logger
        whose record vanished in the first full run."""
        with _observed_logging() as capture:
            victim = logging.getLogger("common.views")
            victim.disabled = False
            spec = importlib.util.spec_from_file_location(
                "seed_beat_tasks_p334_f9", SEED_SCRIPT
            )
            assert spec is not None and spec.loader is not None
            mod: Any = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            assert victim.disabled is False, (
                "the in-process seed-script load orphaned common.views — "
                "the import-time django.setup() re-runs dictConfig"
            )
            capture.install()
            victim.error("p334-f9-after-the-seed-script")
        assert [r.getMessage() for r in capture.records] == [
            "p334-f9-after-the-seed-script"
        ]
