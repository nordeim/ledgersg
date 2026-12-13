"""P161 / Leg B (audit 2's L-05) — the seal re-seal debug log.

The audit's own text: "`seal()` is idempotent on already-sealed input.
Convenient, but silent double-seal acceptance can mask caller bugs;
consider a debug-level log on re-seal."

THE CONTRACT (the audit's "consider", made honest and pinned):
- seal() on an ALREADY-SEALED value (the ``enc:`` prefix) emits ONE
  DEBUG-level record on the ``common.mfa_crypto`` logger — the
  observable — and STILL returns the input verbatim (the idempotence
  is convenient BY DESIGN; the log is what makes the caller bug
  visible instead of silent);
- seal() on PLAINTEXT emits NO debug record (the log fires ONLY on
  the re-seal class — the normal enrolment/re-save path stays quiet);
- unseal() is untouched (the audit names seal() only).
"""

from __future__ import annotations

import logging

from common.mfa_crypto import seal

ENC_PREFIX = "enc:"


def _sealed_token(value: str = "JBSWY3DPEHPK3PXP") -> str:
    """A syntactically-sealed token (the prefix + base64-ish body) —
    the startswith branch is what fires, the body never decrypts."""
    return f"{ENC_PREFIX}{value}"


class TestSealResealLogP161:
    def test_reseal_emits_one_debug_record(self) -> None:
        """RED at base: the idempotent branch returns silently.

        The order-dependence lesson (twice learned): caplog capture —
        BOTH the at_level context manager AND set_level — can miss a
        DEBUG record when a full-suite neighbour's logging teardown
        has reset the root capture state before this row runs
        (observed: 0 records in the full run, 1 isolated, twice). The
        order-proof idiom: attach a DEDICATED handler to the logger
        for the duration of the call — no reliance on caplog, the
        root handlers, or any global state.
        """
        token = _sealed_token()
        logger = logging.getLogger("common.mfa_crypto")
        # THE FULL-RUN ROOT CAUSE (third reproduction): the TESTING
        # profile's LOGGING dict carries disable_existing_loggers:
        # True — Django's dictConfig (re-run per test-process boot)
        # marks every pre-existing logger .disabled = True, and a
        # disabled logger emits NOTHING regardless of handlers or
        # levels. The isolated run passes because the module was
        # imported after config; the full run imports it earlier.
        # The order-proof row: clear the flag for the duration.
        prior_disabled = logger.disabled
        logger.disabled = False
        captured: list[logging.LogRecord] = []

        class _Capture(logging.Handler):
            def emit(self, record: logging.LogRecord) -> None:
                captured.append(record)

        handler = _Capture(level=logging.DEBUG)
        logger.addHandler(handler)
        # ensure the logger itself is at DEBUG regardless of prior state
        prior_level = logger.level
        logger.setLevel(logging.DEBUG)
        try:
            result = seal(token)
        finally:
            logger.removeHandler(handler)
            logger.setLevel(prior_level)
            logger.disabled = prior_disabled
        assert result == token, "the idempotent return is UNCHANGED"
        assert len(captured) == 1, (
            f"the re-seal branch emits exactly ONE debug record "
            f"(audit 2's L-05: the silent double-seal acceptance must "
            f"become observable) — captured {len(captured)}"
        )
        assert "re-seal" in captured[0].getMessage()

    def test_plaintext_seal_stays_quiet(self, caplog, settings):
        """The normal path: no debug record (no log spam)."""
        settings.MFA_ENCRYPTION_KEY = "0" * 43 + "="
        caplog.set_level(logging.DEBUG, logger="common.mfa_crypto")
        result = seal("JBSWY3DPEHPK3PXP")
        assert result.startswith(ENC_PREFIX), "the plaintext path seals"
        records = [
            r
            for r in caplog.records
            if r.name == "common.mfa_crypto" and r.levelno == logging.DEBUG
        ]
        assert records == [], "the normal seal path emits NO debug record"

    def test_unseal_untouched_by_the_leg(self, caplog, settings):
        """unseal() carries no new logging (the audit names seal())."""
        settings.MFA_ENCRYPTION_KEY = "0" * 43 + "="
        from common.mfa_crypto import unseal

        caplog.set_level(logging.DEBUG, logger="common.mfa_crypto")
        sealed = seal("JBSWY3DPEHPK3PXP")
        caplog.clear()
        assert unseal(sealed) == "JBSWY3DPEHPK3PXP"
        records = [
            r
            for r in caplog.records
            if r.name == "common.mfa_crypto" and r.levelno == logging.DEBUG
        ]
        assert records == [], "unseal() gains no logging in this leg"
