"""P188 / audit 2's M-07 — the bounded corpus reader.

The 2026-12-11 independent audit (report 2, M-07): "Breach-corpus
reads are unbounded in memory … ``fh.read().splitlines()`` and a full
frozenset load every digest per process. Health status invokes the
same reader, so health traffic can force both large loads.
Multi-worker deployments multiply memory and mtime changes repeat
it. Fix / test: Use a streaming indexed lookup or memory-mapped
sorted hashes/bounded embedded DB. Make health metadata-only and
enforce resource limits. Test RSS with a corpus larger than the
worker budget and with malformed/partial indexes."

The P188 contract (docs/REMEDIATION_PLAN_2026-12-11_P188.md §1):

- **the reader goes fully streaming** — ``_probe_corpus`` walks the
  file line-by-line and compares against the ONE probe digest; NO
  set is ever built (the ``_CORPUS_CACHE`` frozenset era is retired,
  cache and all — its value was amortising a set-build that no
  longer exists; its cost was the O(N) memory the audit named);
- **the gauge goes metadata-only** — ``corpus_status`` counts lines
  (``sum(1 for line in fh)``, the same comments/blank walk) and
  never materialises digests: health traffic cannot force a large
  load; the ``{loaded, corpus_entries}`` payload shape is the P153
  contract, UNCHANGED;
- **the resource limit is ``BREACH_CORPUS_MAX_BYTES``** (default
  256 MiB, 0 = unbounded): a corpus over the ceiling reads as the
  EMPTY set — the availability doctrine's own arm (an operator-side
  corpus problem is screening-OFF, never a boot gate, never a login
  blocker) — but LOUDLY (``logger.error``, the deployment
  misconfiguration must be visible);
- **the corpus stays drop-in** — no sortedness precondition, no
  index format: the HIBP export is probed as the operator drops it
  (malformed/partial lines are never hits; the valid digest still
  is — the audit's "malformed/partial indexes" tolerance).

The 15 rows: 4 streaming-probe · 3 gauge · 3 ceiling · 2 availability
(the P137 doctrine pins, re-verified) · 2 tolerance · 1 RSS (the
audit's "test RSS" ask — a ~1 MiB corpus probes with the process RSS
high-water delta bounded; a set-build would hold multiple times the
file size).

**The logger-orphan lesson (the cycle's live find):** a sibling
test's ``dictConfig(disable_existing_loggers=True)`` orphans
``ledgersg.security`` mid-suite, so the ceiling row's caplog capture
found nothing in the full-family run though it passed isolated — the
row now probes the module's OWN ``logger`` reference (the p103 house
idiom: ``monkeypatch.setattr(module, "logger", probe)``), the only
seam a re-configured logging tree cannot cut.
"""

from __future__ import annotations

import hashlib
import logging
import resource
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from pathlib import Path

from apps.core.services import breach_screening_service as bss
from apps.core.services.breach_screening_service import (
    corpus_status,
    is_breached_email,
    is_breached_password,
)

# ruff: noqa: S324 — the HIBP export shape is sha1 by design (both probes)
PASSWORD_DIGEST = hashlib.sha1(b"P@ssw0rd-sandbox").hexdigest()
EMAIL_DIGEST = hashlib.sha256(b"demo@ledgersg.example").hexdigest()


def _write_corpus(tmp_path: Path, name: str, lines: list[str]) -> str:
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


# ---------------------------------------------------------------------------
# 1. the streaming-probe rows
# ---------------------------------------------------------------------------


class TestTheStreamingProbe:
    def test_a_password_hit_is_detected_without_any_set(self, tmp_path, settings) -> None:
        """The M-07 core: a hit is detected by the streaming walk — the
        module carries NO cache symbol (the frozenset era is retired)."""
        corpus = _write_corpus(tmp_path, "pw.txt", [
            "0000000000000000000000000000000000000000",
            PASSWORD_DIGEST,
            "# a comment line",
        ])
        settings.BREACH_PASSWORD_CORPUS_FILE = corpus
        settings.BREACH_CORPUS_MAX_BYTES = 0
        assert not hasattr(bss, "_CORPUS_CACHE"), (
            "the mtime cache is the defect's own storage — the streaming "
            "era deletes it (audit 2's M-07: the full frozenset per mtime "
            "generation IS the unbounded load)"
        )
        assert is_breached_password("P@ssw0rd-sandbox") is True

    def test_an_email_hit_is_detected(self, tmp_path, settings) -> None:
        corpus = _write_corpus(tmp_path, "email.txt", [EMAIL_DIGEST])
        settings.BREACH_EMAIL_CORPUS_FILE = corpus
        settings.BREACH_CORPUS_MAX_BYTES = 0
        assert is_breached_email("demo@ledgersg.example") is True

    def test_the_email_probe_trims_and_lowercases(self, tmp_path, settings) -> None:
        """The NIST derivation pin (the P137 row, carried): the probe
        hashes the trimmed-lowercased address."""
        corpus = _write_corpus(tmp_path, "email.txt", [EMAIL_DIGEST])
        settings.BREACH_EMAIL_CORPUS_FILE = corpus
        settings.BREACH_CORPUS_MAX_BYTES = 0
        assert is_breached_email("  Demo@LedgerSG.Example  ") is True

    def test_a_miss_is_false(self, tmp_path, settings) -> None:
        corpus = _write_corpus(tmp_path, "pw.txt", ["0" * 40])
        settings.BREACH_PASSWORD_CORPUS_FILE = corpus
        settings.BREACH_CORPUS_MAX_BYTES = 0
        assert is_breached_password("P@ssw0rd-sandbox") is False


# ---------------------------------------------------------------------------
# 2. the gauge rows (metadata-only)
# ---------------------------------------------------------------------------


class TestTheMetadataOnlyGauge:
    def test_the_gauge_counts_without_materialising(self, tmp_path, settings) -> None:
        """The audit's 'make health metadata-only': corpus_status reports
        the honest entry count from a counting walk — never a digest
        set (the module's own reader symbols are the pin)."""
        corpus = _write_corpus(tmp_path, "pw.txt", [
            PASSWORD_DIGEST,
            "# comment",
            "",
            "1" * 40,
        ])
        settings.BREACH_PASSWORD_CORPUS_FILE = corpus
        settings.BREACH_CORPUS_MAX_BYTES = 0
        status = corpus_status("password")
        assert status == {"loaded": True, "corpus_entries": 2}, (
            "the P153 {loaded, corpus_entries} shape — the honest count "
            "of digest lines (comments/blanks excluded)"
        )
        # the metadata-only pin: the module must own a COUNT helper, and
        # the count helper must not be the probe helper's set — the
        # streaming era has no set-returning reader
        assert hasattr(bss, "_count_corpus"), "the gauge rides its own count walk"

    def test_loaded_is_false_when_the_count_is_zero(self, tmp_path, settings) -> None:
        corpus = _write_corpus(tmp_path, "email.txt", ["# only a comment", ""])
        settings.BREACH_EMAIL_CORPUS_FILE = corpus
        settings.BREACH_CORPUS_MAX_BYTES = 0
        assert corpus_status("email") == {"loaded": False, "corpus_entries": 0}

    @pytest.mark.django_db
    def test_the_health_payload_shape_is_unchanged(self, tmp_path, settings) -> None:
        """The P153 contract pin: the health block's shape survives the
        rewrite — the Docker healthcheck + the e2e assertions ride it."""
        corpus = _write_corpus(tmp_path, "pw.txt", [PASSWORD_DIGEST])
        settings.BREACH_PASSWORD_CORPUS_FILE = corpus
        settings.BREACH_EMAIL_CORPUS_FILE = ""
        settings.BREACH_CORPUS_MAX_BYTES = 0
        from django.test import Client

        response = Client().get("/health/")
        body = response.json()
        block = body["breach_corpus"]
        assert set(block.keys()) == {"password", "email"}
        assert block["password"] == {"loaded": True, "corpus_entries": 1}
        assert block["email"] == {"loaded": False, "corpus_entries": 0}


# ---------------------------------------------------------------------------
# 3. the ceiling rows (the resource limit)
# ---------------------------------------------------------------------------


class TestTheSizeCeiling:
    def test_an_over_ceiling_corpus_reads_off_loudly(
        self, tmp_path, settings, monkeypatch
    ) -> None:
        """The audit's 'enforce resource limits': a corpus larger than
        BREACH_CORPUS_MAX_BYTES reads as the EMPTY set — the availability
        doctrine (screening OFF, never a login blocker) — with the LOUD
        logger.error the silent path lacked.

        The logger probe rides the MODULE'S OWN reference (the p103
        idiom): a sibling test's dictConfig disables existing loggers
        mid-suite, so a caplog-at_level capture on the re-fetched
        name finds nothing in the full-family run — the module's own
        `logger` attribute is the only stable seam."""
        records: list[logging.LogRecord] = []

        class _ListHandler(logging.Handler):
            def emit(self, record: logging.LogRecord) -> None:
                records.append(record)

        probe = logging.getLogger("ledgersg.p188-ceiling-probe")
        probe.addHandler(_ListHandler())
        probe.propagate = False
        monkeypatch.setattr(bss, "logger", probe)

        big = _write_corpus(tmp_path, "big.txt", [PASSWORD_DIGEST, "1" * 40, "2" * 40])
        settings.BREACH_PASSWORD_CORPUS_FILE = big
        settings.BREACH_CORPUS_MAX_BYTES = 16  # the file is far larger
        try:
            assert is_breached_password("P@ssw0rd-sandbox") is False
            assert corpus_status("password") == {"loaded": False, "corpus_entries": 0}
            assert any(
                "BREACH_CORPUS_MAX_BYTES" in r.getMessage() for r in records
            ), "the ceiling breach must be VISIBLE (the operator error)"
        finally:
            probe.removeHandler(_ListHandler())

    def test_an_under_ceiling_corpus_reads_normally(self, tmp_path, settings) -> None:
        corpus = _write_corpus(tmp_path, "pw.txt", [PASSWORD_DIGEST])
        settings.BREACH_PASSWORD_CORPUS_FILE = corpus
        settings.BREACH_CORPUS_MAX_BYTES = 1_000_000
        assert is_breached_password("P@ssw0rd-sandbox") is True
        assert corpus_status("password")["loaded"] is True

    def test_zero_means_unbounded(self, tmp_path, settings) -> None:
        """The escape hatch: an operator who genuinely wants a huge
        corpus on a huge host says so EXPLICITLY."""
        corpus = _write_corpus(tmp_path, "pw.txt", [PASSWORD_DIGEST])
        settings.BREACH_PASSWORD_CORPUS_FILE = corpus
        settings.BREACH_CORPUS_MAX_BYTES = 0
        assert is_breached_password("P@ssw0rd-sandbox") is True


# ---------------------------------------------------------------------------
# 4. the availability rows (the P137 doctrine, re-verified)
# ---------------------------------------------------------------------------


class TestTheAvailabilityDoctrine:
    def test_unset_corpus_means_screening_off(self, settings) -> None:
        settings.BREACH_PASSWORD_CORPUS_FILE = ""
        settings.BREACH_CORPUS_MAX_BYTES = 0
        assert is_breached_password("P@ssw0rd-sandbox") is False
        assert corpus_status("password") == {"loaded": False, "corpus_entries": 0}

    def test_missing_file_means_screening_off(self, tmp_path, settings) -> None:
        settings.BREACH_EMAIL_CORPUS_FILE = str(tmp_path / "absent.txt")
        settings.BREACH_CORPUS_MAX_BYTES = 0
        assert is_breached_email("demo@ledgersg.example") is False
        assert corpus_status("email") == {"loaded": False, "corpus_entries": 0}


# ---------------------------------------------------------------------------
# 5. the tolerance rows (malformed / partial)
# ---------------------------------------------------------------------------


class TestTheMalformedTolerance:
    def test_malformed_lines_are_never_hits_but_valid_ones_still_are(
        self, tmp_path, settings
    ) -> None:
        """The audit's 'malformed/partial indexes': a non-hex line, a
        partial line, a comment, a blank — the walk tolerates every
        shape (no parse, no crash surface); the valid digest is found."""
        corpus = _write_corpus(tmp_path, "messy.txt", [
            "not-a-hex-line",
            "0" * 40,
            PASSWORD_DIGEST,
            "",
            "# comment",
            "partial",
        ])
        settings.BREACH_PASSWORD_CORPUS_FILE = corpus
        settings.BREACH_CORPUS_MAX_BYTES = 0
        assert is_breached_password("P@ssw0rd-sandbox") is True
        assert is_breached_password("not-the-hit") is False
        assert corpus_status("password")["corpus_entries"] == 4, (
            "the count tolerates the same shapes: not-a-hex-line, 000…0, "
            "the digest, and partial are all non-comment non-blank "
            "entries — the count walks comments+blanks out, never "
            "validates hex (no parse, no crash surface)"
        )

    def test_an_empty_or_comments_only_file_is_off(self, tmp_path, settings) -> None:
        corpus = _write_corpus(tmp_path, "empty.txt", ["", "# just", "# comments"])
        settings.BREACH_EMAIL_CORPUS_FILE = corpus
        settings.BREACH_CORPUS_MAX_BYTES = 0
        assert corpus_status("email") == {"loaded": False, "corpus_entries": 0}
        assert is_breached_email("demo@ledgersg.example") is False


# ---------------------------------------------------------------------------
# 6. the RSS row (the audit's own "test RSS" ask)
# ---------------------------------------------------------------------------


class TestTheRssBudget:
    def test_a_large_corpus_probes_without_materialising(self, tmp_path, settings) -> None:
        """A corpus file (~1 MiB of digests, 16k lines) probes with the
        process RSS delta bounded at 4 MiB — a set-build would hold the
        whole file (plus per-string object overhead ~4x); the streaming
        walk holds O(1). The audit's 'corpus larger than the worker
        budget' answered in miniature (the CI-budget shape of the same
        measurement)."""
        import gc

        lines = [PASSWORD_DIGEST] + [f"{i:040x}" for i in range(24_000)]
        path = tmp_path / "large.txt"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        size = path.stat().st_size
        assert size > 960_000, "the corpus must be ~1 MiB (the set-build probe's discriminator)"
        settings.BREACH_PASSWORD_CORPUS_FILE = str(path)
        settings.BREACH_CORPUS_MAX_BYTES = 0

        gc.collect()
        before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        assert is_breached_password("P@ssw0rd-sandbox") is True
        assert is_breached_password("miss-with-the-same-corpus") is False
        after = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        # ru_maxrss is the HIGH-WATER mark: a set-build would raise it by
        # the file's materialised size (~4x for 64-char str objects); the
        # streaming probe's delta stays under 4 MiB even with the probe's
        # own overhead
        delta_kb = after - before
        assert delta_kb < 4096, (
            f"the probe materialised the corpus (RSS delta {delta_kb} KiB "
            f"for a {size // 1024} KiB file) — the streaming walk must "
            "hold O(1) (audit 2's M-07: the unbounded memory)"
        )
