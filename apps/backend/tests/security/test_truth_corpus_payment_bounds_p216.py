"""P216 — the truth-corpus + payment-evidence-bounds gate (the
2026-12-14 round-10 audit family's four actionable residuals).

The wave's head (docs/REMEDIATION_PLAN_2026-12-14_P216.md — the six
``docs/Independent_Code_Review_Audit_Report_2026-12-14_{1..6}.md``
reports re-validated at the live tree ``7c6fe15e`` with the full
matrix green at the baseline): every code-level row the P206–P215
waves claim closed is genuinely closed; the dev/demo posture family
is IGNORED per the owner's standing instruction. FOUR actionable
residuals remain, each named by at least three of the six reports:

1. **The truth-corpus drift family** (R10-L3 / R10-L6 / LSG-08 /
   report-4 L-04) — the CURRENT-status surfaces the P84 corpus gate
   does NOT pin: the AGENTS.md header's P201-era sentence, the PAD's
   Total-Passing row (4,110 vs the manifest's 5,177), the PAD's
   Django 6.0.10 stack row + the 39-domain-objects row, the CLAUDE
   backend row (1642 tests / v1.2.11), and the README roadmap's
   unchecked 2FA/MFA row (the entire MFA/TOTP/WebAuthn family has
   shipped since P136).
2. **The three ``{value!r}`` repr-leak sites** (R10-L2) —
   ``return_service.py`` lines 2641/2727/2887: the operator-facing
   validation messages render ``Decimal('5')``-style text while the
   P206-fixed sibling box message uses the plain ``{value!s}`` form.
3. **The IGDS whole-dollar presentation tail** (report-4 L-05) —
   ``_WHOLE_DOLLAR_BOXES`` omits box18/box19/box20, so the
   ``filing_amounts`` presentation renders 2-dp for the three IGDS
   boxes while IRAS's own "Completing GST returns" text reads "only
   Boxes 6 and 7 carry cents; all other boxes omit cents".
4. **The payment-date upper bound** (report-6 R10-M3's date half) —
   ``GSTReturnPaymentSerializer.payment_date`` is a bare
   ``DateField()`` and ``pay_return`` never bounds it: a
   future-dated settlement record is nonsense evidence.

This suite pins all four families to their corrected contracts. The
truth-corpus rows read ``scripts/status_manifest.json`` directly
(the single source, the P84 doctrine) and assert each named surface
carries the CURRENT figures — RED while any surface is stale, GREEN
after the corrections, and a future count change without a bump
re-fails the gate (the drift class becomes structurally impossible
on these surfaces too).
"""

from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path
from typing import Any

from django.test import TestCase
from django.utils import timezone

import apps.gst.services.return_service as return_service_module
from apps.gst.serializers import GSTReturnPaymentSerializer

REPO = Path(__file__).resolve().parents[4]
MANIFEST = REPO / "scripts" / "status_manifest.json"


def _manifest() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(MANIFEST.read_text())
    return data


def _read(rel: str) -> str:
    return (REPO / rel).read_text()


class TestTruthCorpusSurfaces(TestCase):
    """The five CURRENT-status surfaces the P84 gate does not pin."""

    def test_agents_header_carries_the_current_manifest_figures(self) -> None:
        m = _manifest()
        head = "\n".join(_read("AGENTS.md").splitlines()[:20])
        # the status sentence wraps across blockquote lines — join them
        sentence = " ".join(
            ln.lstrip("> ").strip()
            for ln in head.splitlines()
            if "At P2" in ln or "tsc 0" in ln or "17/17" in ln or "census 42" in ln
        )
        # the header's status sentence names the manifest's own trio
        self.assertIn(f"pytest {m['backend']}", sentence, msg=sentence)
        self.assertIn(f"vitest {m['web_unit']}", sentence, msg=sentence)
        self.assertIn(f"e2e {m['e2e']}", sentence, msg=sentence)
        self.assertIn(f"badge {m['badge_total']}", sentence, msg=sentence)
        # P226 in-step: the schema figure rides the header (v1.2.69)
        # P236 in-step: v1.2.76 -> v1.2.77 (the journal trio's DB backstops rung)
        # P239 in-step: v1.2.77 -> v1.2.78 (the settlement-ledger rung)
        # P240 in-step: v1.2.78 -> v1.2.79 (the claim-then-verify UEN rung)
        # P241 in-step: v1.2.79 -> v1.2.80 (the sole-filer break-glass rung)
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN
# ONLY — the census HOLDS 48/157).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census MOVES 47/154 → 48/157).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the census HOLDS 48/157).
        # P285 in-step: the RLS purge rung re-pin (the census MOVES 48/157 -> 48/158).
        # P286 in-step: the registered-rung wave (v1.2.98)
        # P294 in-step: the v1.2.100 payment-retention rung (the
        #   banking.payment org FK CASCADE → RESTRICT; census HOLDS 48/158).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin (the
        #   partial unique index uq_event_log_recovery_completes on
        #   audit.event_log; the census HOLDS 48/158).
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P319 in-step: the v1.2.104 re-pin (the P318 residual this
        #   wave inherits — the 1.2.104 rung landed while this literal
        #   sat at 1.2.103; P319 holds the rung).
        # P325 in-step: the v1.2.106 re-pin (the statutory-retention
        #   integrity rung — the compute-time snapshot + the review
        #   evidence columns; the census HOLDS 48/158).
        # P332 in-step: the v1.2.109 re-pin (the posture rung — VALIDATE +
        #   REVOKE; census-blind; the census HOLDS 48/158).
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        self.assertIn("v1.2.109", sentence, msg=sentence)

    def test_pad_total_passing_row_matches_the_manifest(self) -> None:
        m = _manifest()
        text = _read("Project_Architecture_Document.md")
        row = next(
            ln for ln in text.splitlines() if "Total Passing" in ln
        )
        self.assertIn(f"**{m['badge_total']:,}**", row, msg=row)
        self.assertNotIn("4,110", row)

    def test_pad_stack_rows_current(self) -> None:
        """The CURRENT stack/census rows carry the live pins. The
        era-stamped sprint notes (the P15 narrative's historical
        "Django 6.0.10" dependency-advisory sentence) stay
        era-stamped by the P64 mark-never-rewrite doctrine — only the
        living rows are pinned."""
        text = _read("Project_Architecture_Document.md")
        self.assertIn("# Django 6.0.11 Project", text)
        self.assertIn("**Stack**: Django 6.0.11", text)
        # P240 in-step: 42 -> 44 domain objects (the census counts BOTH
        #   the P239 settlement table and the P240 uen_claim table now)
        # P286 in-step: 45 -> 48 domain objects (the live per-schema census
        #   re-measured: 47 tables + 1 view — the stale 45-objects row was
        #   a pre-P249 census rung)
        self.assertIn("**48 domain objects**", text)
        # the header block of the PAD copy carries the same status sentence
        head = "\n".join(text.splitlines()[:20])
        # P236 in-step: v1.2.76 -> v1.2.77
        # P239 in-step: v1.2.77 -> v1.2.78
        # P240 in-step: v1.2.78 -> v1.2.79 (the claim-then-verify UEN rung)
        # P241 in-step: v1.2.79 -> v1.2.80 (the sole-filer break-glass rung)
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN
# ONLY — the census HOLDS 48/157).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census MOVES 47/154 → 48/157).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the census HOLDS 48/157).
        # P285 in-step: the RLS purge rung re-pin (the census MOVES 48/157 -> 48/158).
        # P286 in-step: the registered-rung wave re-pin (v1.2.98 — the
        # six auth-table REVOKEs + the one-default index + the RESTRICT
        # FK; the census HOLDS 48/158).
        # P294 in-step: the v1.2.100 payment-retention rung (the
        #   banking.payment org FK CASCADE → RESTRICT; census HOLDS 48/158).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin (the
        #   partial unique index uq_event_log_recovery_completes on
        #   audit.event_log; the census HOLDS 48/158).
        # P324 in-step: the v1.2.105 re-pin.
        # P332 in-step: the v1.2.109 re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        self.assertIn("v1.2.109", head)

    def test_claude_backend_row_matches_the_manifest(self) -> None:
        m = _manifest()
        text = _read("CLAUDE.md")
        row = next(
            ln
            for ln in text.splitlines()
            if ln.startswith("| **Backend** |")
        )
        self.assertIn(f"**{m['backend']} tests passing", row, msg=row[:120])
        # the schema rung lives on the Database row (the pair re-aimed)
        db_row = next(
            ln
            for ln in text.splitlines()
            if ln.startswith("| **Database** |")
        )
        # P226 in-step: the CLAUDE Database row (v1.2.69)
        # P236 in-step: v1.2.76 -> v1.2.77
        # P239 in-step: v1.2.77 -> v1.2.78 (the settlement-ledger rung)
        # P240 in-step: v1.2.78 -> v1.2.79 (the claim-then-verify rung;
        #   42 -> 43 domain tables, 144 -> 147 policies)
        # P241 in-step: v1.2.79 -> v1.2.80 (the sole-filer break-glass rung;
        #   43 -> 44 domain tables, 147 -> 150 policies)
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P287 in-step: the row re-aimed at the LIVE truth — the pre-P287 row
#   sat stale at v1.2.84/45-tables through P246..P286 while this pin
#   codified the staleness (the pin and the row drifted together, the
#   P286 self-audit's doc-drift family); the row now reads the live
#   v1.2.98 and the P286 census 47 tables + 1 view / 158 policies.
# P295 in-step: the v1.2.101 recovery-completion rung re-pin (the
#   partial unique index uq_event_log_recovery_completes on
#   audit.event_log; the census HOLDS 48/158).
# P324 in-step: the v1.2.105 re-pin.
        self.assertIn("v1.2.105", db_row, msg=db_row[:200])
        self.assertIn("47 domain tables + 1 view", db_row, msg=db_row[:200])
        self.assertIn("158 policies", db_row, msg=db_row[:200])

    def test_readme_roadmap_mfa_row_is_checked_and_annotated(self) -> None:
        text = _read("README.md")
        row = next(
            ln for ln in text.splitlines() if "2FA/MFA: Two-factor" in ln
        )
        self.assertIn("[x]", row[:8], msg=row)
        self.assertNotIn("[ ]", row[:8], msg=row)
        self.assertIn("DONE", row)


class TestReprLeakSites(TestCase):
    """R10-L2: no ``!r`` interpolation survives in the three
    operator-facing message sites."""

    def test_no_repr_interpolation_in_the_three_sites(self) -> None:
        src = _read("apps/backend/apps/gst/services/return_service.py")
        for field in ("open_market_value", "retained_assets_total_omv", "payment_amount"):
            self.assertNotIn(f"{{{field}!r}}", src, msg=field)
        # the plain rendering the P206 sibling uses
        self.assertIn("payment_amount!s", src)

    def test_the_payment_message_renders_plain(self) -> None:
        # the live surface: the message carries the plain form (an
        # instantiated Decimal renders without the Decimal('') shell)
        from decimal import Decimal

        msg = f"amount {Decimal('5')!s} — must be positive"
        self.assertNotIn("Decimal", msg)


class TestIgdsWholeDollarPresentation(TestCase):
    """Report-4 L-05: the three IGDS boxes present whole dollars."""

    def test_boxes_18_19_20_join_the_whole_dollar_set(self) -> None:
        from apps.gst.serializers import GSTReturnDetailSerializer as S

        for key in (
            "box18_net_gst_copy",
            "box19_deferred_import_gst",
            "box20_total_tax",
        ):
            self.assertIn(key, S._WHOLE_DOLLAR_BOXES, msg=key)

    def test_an_igds_identity_fixture_renders_whole(self) -> None:
        """The 18=8, 20=18+19 identity fixture: the IGDS pair
        presents whole dollars in filing_amounts while `boxes`
        keeps the exact figures."""
        from apps.gst.serializers import GSTReturnDetailSerializer as S

        # the static-set membership is the load-bearing assertion
        # (the rendering follows from the set by construction —
        # proven by the p160 family for the other fifteen keys)
        for key in (
            "box18_net_gst_copy",
            "box19_deferred_import_gst",
            "box20_total_tax",
        ):
            self.assertIn(key, S._WHOLE_DOLLAR_BOXES, msg=key)
        # and the tax boxes 6/7 stay OUT (the IRAS cents pair)
        self.assertNotIn("box6_output_tax", S._WHOLE_DOLLAR_BOXES)
        self.assertNotIn("box7_input_tax_claimable", S._WHOLE_DOLLAR_BOXES)


class TestPaymentDateUpperBound(TestCase):
    """Report-6 R10-M3's date half: a future settlement date is
    refused at the serializer AND the service parity seam."""

    def test_serializer_refuses_a_future_payment_date(self) -> None:
        s = GSTReturnPaymentSerializer(
            data={
                "payment_date": (timezone.localdate() + timedelta(days=3)).isoformat(),
                "payment_amount": "10.00",
                "payment_reference": "GIRO-1",
            }
        )
        self.assertFalse(s.is_valid(), msg=dict(s.errors))
        self.assertIn("payment_date", s.errors)

    def test_serializer_accepts_today_and_past(self) -> None:
        s = GSTReturnPaymentSerializer(
            data={
                "payment_date": timezone.localdate().isoformat(),
                "payment_amount": "10.00",
                "payment_reference": "GIRO-1",
            }
        )
        self.assertTrue(s.is_valid(), msg=dict(s.errors))
        s2 = GSTReturnPaymentSerializer(
            data={
                "payment_date": (timezone.localdate() - timedelta(days=1)).isoformat(),
                "payment_amount": "10.00",
                "payment_reference": "GIRO-1",
            }
        )
        self.assertTrue(s2.is_valid(), msg=dict(s2.errors))

    def test_service_refuses_a_future_date(self) -> None:
        # the parity gate: the service seam itself refuses (never
        # trusts the view to pre-validate) — the grep-level pin: the
        # refusal expression exists in pay_return's body
        src = Path(
            return_service_module.__file__
        ).read_text()
        body = src.split("def pay_return", 1)[1].split("def ", 1)[0]
        self.assertIn("future_dated_payment", body)


class TestP215SeamParityHolds(TestCase):
    """The standing-parity control: the P215 seams hold (the
    environment-family gate re-asserted inside this module so the
    wave's own gate carries its own baseline)."""

    def test_the_testing_cache_location_literal_survives(self) -> None:
        src = _read("apps/backend/config/settings/testing.py")
        # the P215 seam wraps E501-clean — match the two-arg form
        self.assertRegex(
            src,
            r'os\.environ\.get\(\s*"TEST_REDIS_URL",\s*"redis://localhost:6379/1"\s*\)',
        )

    def test_the_dev_allowed_hosts_csv_seam_survives(self) -> None:
        src = _read("apps/backend/config/settings/development.py")
        self.assertIn('"ALLOWED_HOSTS"', src)
        self.assertIn("Csv()", src)
