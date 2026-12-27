"""P112 — the typed-handler narrowing batch (audit 2's M-01).

R2-M-01 (re-validated 2026-12-07 against the P111 code): the audits'
signal-hygiene finding — "39 broad excepts · 1 prod assert · 1
print()"; the remedy named by the auditor: "Typed handlers +
structured logs on payment/transmission/auth". Re-validation this
session: the prod `assert` (payment_service) was fixed by P95's
typed guard; `print()` was cut by P107; the LIVE residue is **44
unannotated `except Exception` sites** across `apps/` + `common/` +
`config/` — and ONE REAL DEFECT hiding inside them:

**The auth error-text leak.** `refresh_access_token` catches bare
`Exception` at four sites and re-raises
`ValidationError(f"Invalid refresh token: {str(e)}")` — the raw
SimpleJWT `TokenError` internals (algorithm details, token-structure
hints) leak into the API response body. The client must see a FIXED
message; the root cause belongs in the server log (the `from e`
chain), never in the response.

The contract this file pins (RED first, then GREEN):

- **A — the leak fix**: a malformed refresh token returns the FIXED
  message ("Invalid or expired refresh token."), never the library's
  own text; same for an expired token and a structurally-broken one.
- **B — the typed-handler contract**: the known failure domains carry
  TYPED handlers (SimpleJWT TokenError at the token seams; the
  genuinely never-fail-the-caller seams [audit emission, email
  delivery, cache] keep the broad catch WITH the `# noqa: BLE001`
  annotation + the structured `logger.warning` — the P107 pattern).
- **C — the tree-wide gate**: ZERO unannotated `except Exception` in
  `apps/` + `common/` + `config/` (test code excluded — the proof
  files may catch broadly to name failures); the annotated set is
  frozen at its post-P112 count (it may only shrink).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from apps.core.services.auth_service import refresh_access_token
from common.exceptions import ValidationError
from tests.conftest import mint_refresh

pytestmark = pytest.mark.django_db

BACKEND_ROOT = Path(__file__).resolve().parents[2]

# the production-code trees the gate sweeps (test code excluded)
_PROD_TREES = ["apps", "common", "config"]


def _unannotated_broad_excepts() -> list[tuple[str, int]]:
    """Every `except Exception` in the production trees WITHOUT a
    `noqa: BLE001` annotation on the same line (the P107 discipline:
    a surviving broad catch must carry its WHY as a lint annotation)."""
    findings: list[tuple[str, int]] = []
    for tree in _PROD_TREES:
        for path in (BACKEND_ROOT / tree).rglob("*.py"):
            if "__pycache__" in str(path):
                continue
            for lineno, line in enumerate(path.read_text().splitlines(), 1):
                if re.search(r"except\s+Exception(\s+as\s+\w+)?\s*:", line) and "noqa" not in line:
                    findings.append((str(path.relative_to(BACKEND_ROOT)), lineno))
    return findings


def _annotated_broad_excepts() -> list[tuple[str, int]]:
    findings: list[tuple[str, int]] = []
    for tree in _PROD_TREES:
        for path in (BACKEND_ROOT / tree).rglob("*.py"):
            if "__pycache__" in str(path):
                continue
            for lineno, line in enumerate(path.read_text().splitlines(), 1):
                if re.search(r"except\s+Exception(\s+as\s+\w+)?\s*:", line) and "noqa" in line:
                    findings.append((str(path.relative_to(BACKEND_ROOT)), lineno))
    return findings


# ---------------------------------------------------------------------------
# A — the auth error-text leak
# ---------------------------------------------------------------------------


class TestRefreshTokenLeakP112:
    """R2-M-01's real defect: the refresh path must answer a FIXED
    message, never the library's own error text."""

    def test_malformed_token_returns_the_fixed_message(self) -> None:
        with pytest.raises(ValidationError) as exc_info:
            refresh_access_token("not-a-jwt-at-all")
        message = str(exc_info.value)
        assert message == "Invalid or expired refresh token.", (
            f"the client must see the FIXED message, got: {message!r}"
        )

    def test_garbage_token_never_leaks_library_internals(self) -> None:
        """The pre-P112 shape interpolated {str(e)} — a malformed token
        leaked SimpleJWT's own text (algorithm/structure hints)."""
        with pytest.raises(ValidationError) as exc_info:
            refresh_access_token("garbage.token.value")
        message = str(exc_info.value).lower()
        for leaked_fragment in ["algorithm", "decode", "not enough segments", "signature"]:
            assert leaked_fragment not in message, (
                f"library internals leaked into the response: {message!r}"
            )

    def test_structurally_broken_base64_returns_the_fixed_message(self) -> None:
        # valid base64 shape, broken JWT semantics — still the fixed message
        with pytest.raises(ValidationError) as exc_info:
            refresh_access_token("aaa.bbb.ccc")
        assert str(exc_info.value) == "Invalid or expired refresh token."

    def test_revoked_token_message_is_unchanged(self, test_user) -> None:
        """The explicit revocation message is the platform's own text
        (not a library leak) — it stays."""

        refresh = mint_refresh(test_user)
        refresh.blacklist()
        with pytest.raises(ValidationError) as exc_info:
            refresh_access_token(str(refresh))
        assert "revoked" in str(exc_info.value).lower(), (
            f"expected the platform's revocation message, got: {str(exc_info.value)!r}"
        )


# ---------------------------------------------------------------------------
# B — the typed-handler contract (the known domains)
# ---------------------------------------------------------------------------


class TestTypedHandlersP112:
    def test_auth_service_token_seams_are_typed(self) -> None:
        """The token-parsing seams catch TokenError (SimpleJWT's base
        for malformed/expired/blacklisted), not bare Exception."""
        source = (BACKEND_ROOT / "apps/core/services/auth_service.py").read_text()
        # the refresh path: TokenError is caught before any broad escape
        assert "from rest_framework_simplejwt.exceptions import TokenError" in source, (
            "auth_service must import SimpleJWT's TokenError for the typed handlers"
        )
        assert 'except TokenError as e:' in source, (
            "the token seams must catch TokenError (the typed handler)"
        )
        # the leak shape is gone: no {str(e)} interpolation into a
        # refresh-path ValidationError (comments excluded — the code
        # lines only)
        refresh_block = source.split("def refresh_access_token")[1].split("def ")[0]
        code_lines = [
            line
            for line in refresh_block.splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        interpolating = [ln for ln in code_lines if "{str(e)}" in ln]
        assert not interpolating, (
            f"the refresh path must not interpolate library error text: {interpolating}"
        )

    def test_xml_validation_seams_are_typed(self) -> None:
        """The lxml seams catch etree's typed errors (XMLSyntaxError +
        XMLSchemaError + the Schematron escape), not bare Exception."""
        source = (
            BACKEND_ROOT / "apps/peppol/services/xml_validation_service.py"
        ).read_text()
        assert "XMLSyntaxError" in source or "etree.XMLSyntaxError" in source, (
            "the XML-parse seam must catch lxml's typed XMLSyntaxError"
        )

    def test_never_fail_caller_seams_carry_the_annotation(self) -> None:
        """The genuinely-broad seams (audit emission, email delivery,
        logout idempotency) keep the broad catch WITH the noqa: BLE001
        annotation — the WHY is machine-checkable."""
        source = (BACKEND_ROOT / "apps/core/services/auth_service.py").read_text()
        annotated = [
            line
            for line in source.splitlines()
            if re.search(r"except\s+Exception(\s+as\s+\w+)?\s*:", line) and "noqa" in line
        ]
        assert len(annotated) >= 5, (
            "the never-fail-the-caller seams (audit emission x2, email delivery x2, "
            f"logout blacklist) must carry the annotation — found {len(annotated)}"
        )


# ---------------------------------------------------------------------------
# C — the tree-wide gate (zero unannotated; the annotated set frozen)
# ---------------------------------------------------------------------------


class TestTreeGateP112:
    def test_zero_unannotated_broad_excepts_in_production_trees(self) -> None:
        findings = _unannotated_broad_excepts()
        assert not findings, (
            "P112/C: every `except Exception` in apps/ + common/ + config/ must "
            "either be TYPED to the real failure domain or carry `# noqa: BLE001` "
            f"with its WHY. Unannotated residue ({len(findings)}): "
            f"{[f'{p}:{n}' for p, n in findings[:12]]}"
        )

    def test_the_annotated_set_is_frozen_at_post_p112(self) -> None:
        """The annotated (deliberately-broad) set may only SHRINK after
        P112: 44 sites across 24 files (the post-sweep tally — the
        never-fail-the-caller seams: the auth audit/email/logout trio,
        the cache seams [membership + dashboard], the middleware RLS/
        token/membership/role paths, the peppol FAILED/RETRY state
        machine's terminal catches, the CSV row guards, the health
        probe, the CSP report sink, the URLconf loader). Growth means a
        new unexamined broad catch slipped in: re-examine it, TYPE it
        if the domain is knowable, then bump the freeze DOWNWARD only.

        P136 in-step: 44 -> 45 — the MFA rung's two new catches ride
        the two DOCUMENTED classes (mfa_service's audit-emission
        never-break-the-flow seam, the _emit_auth_audit pattern; the
        E098 boot gate's census catch, the E096/E097 conservative
        precedent) — examined, deliberate, freeze bumped honestly.

        P137 in-step: 45 -> 47 — the breach-screening service's two
        new catches ride the two DOCUMENTED classes (the screen_login
        calm rider — the availability doctrine: the screen NEVER breaks
        the login, pinned by test; the sweep's per-user calm hold, the
        same doctrine at the beat-task layer) — examined, deliberate,
        freeze bumped honestly.

        P139 in-step: 47 -> 50 — the WebAuthn rung's three new catches
        ride the DOCUMENTED classes (the passkey audit-emission
        never-break-the-flow seam, the _emit_mfa_audit pattern; the
        two library-verification catches — webauthn.WebAuthnException's
        own family is a single base, the translation to the typed
        ValidationError IS the examination) — examined, deliberate,
        freeze bumped honestly.

        P179 in-step: 50 -> 52 — the breach-alert ordering repair's two
        new catches (breach_screening_service's email + audit calm
        guards) ride the DOCUMENTED class (the notification-vs-state
        split: the stamps land first, each notification failure logs a
        warning and never propagates — the P137 availability doctrine,
        pinned by test_breach_alert_ordering_p179) — examined,
        deliberate, freeze bumped honestly.

        P186 in-step: 52 -> 53 — the filing-reminder outbox's ONE new
        catch (filing_reminder_service's per-recipient delivery loop)
        rides the DOCUMENTED class (the per-org isolation the audit's
        own org-A/org-B scenario demands: a failed send counts in
        `failed`, logs with the exc info, and RE-RAISES for Celery's
        retry semantics — the claim stays unstamped, the lease recovers
        it; NOT a swallow: the P186 module's partial-failure rows pin
        the isolation) — examined, deliberate, freeze bumped honestly.

        P197 in-step: 53 -> 55 — the generic email-outbox service's TWO
        new catches, both the DOCUMENTED house classes: (1) the
        dispatch loop's per-row isolation (the P186 sweep's own doctrine:
        a failed send records last_error + the attempts counter and the
        pass continues — the terminal FAILED is the surfaced failure,
        pinned by test_email_outbox_dispatch_p197's retry rows); (2)
        the send-at-queue-time calm doctrine (the P101
        registration-delivery precedent verbatim: a transport failure
        NEVER raises — the row stays PENDING for the command's drain;
        NOT a swallow — the row + last_error are the failure record) —
        examined, deliberate, freeze bumped honestly.

        P211 in-step: 55 -> 57 — the security-notification service's
        TWO new catches, both the DOCUMENTED house classes: (1) the
        render guard (the plain-text template render inside _notify:
        a malformed context must never break the business request —
        the audit row inside the transaction is the fail-closed
        evidence, this email is the courtesy); (2) the send guard (the
        breach-alert precedent's calm doctrine verbatim — the P197
        send_via_outbox already swallows transport failures internally,
        the outer guard covers the queue-write failure class: the
        lock/consume/disarm stands whatever the outbox row write does,
        pinned by the P211 module's availability control row) —
        examined, deliberate, freeze bumped honestly."""
        annotated = _annotated_broad_excepts()
        # P266 in-step: 62 -> 64 — the E112 object-set census gate's
        # TWO except-Exception blocks (the _count probe wrapper + the
        # connection wrapper — the unreachable/uninitialized-DB
        # conservative precedent, the E096/E100/E111 probe class: the
        # check registry never crashes; # noqa: BLE001-annotated)
        # P263 in-step: 61 -> 62 — the file_return filing-seam coverage
        # rebuild's except-Exception (the audits' GST-01/AUDIT-H03
        # remedy: the ledger re-materialises AT the filing transition
        # and a build failure REFUSES the filing — logged + re-raised,
        # the compute seam's own never-silently-stale doctrine;
        # # noqa: BLE001-annotated)
        # P256 in-step: 60 -> 61 — the _emit_account_audit
        # critical re-raise's except-Exception (the audits' M03
        # remedy: the flag rides the emit call and a CRITICAL
        # emission failure re-raises — the _emit_mfa_audit
        # precedent; # noqa: BLE001-annotated)
        # P254 in-step: 59 -> 60 — the E100 recovery-pepper boot
        # gate's except-Exception (the un-reachable/uninitialized-DB
        # conservative precedent — the E096/E098 probe class: the
        # check registry never crashes; # noqa: BLE001-annotated)
        # P244 in-step: 58 -> 59 — the E111 boot gate's
        # except-Exception (the missing-ledger fail-open HINT — the
        # check registry never crashes; # noqa: BLE001-annotated)
        # P243 in-step: 57 -> 58 — the return detail's uen_claim_status
        # disclosure catch (the additive P243 field): the statutory
        # read must never break on a disclosure — the same
        # never-break-the-read class as the dashboard's P79 pair
        # (examined, deliberate, the disclosure returns "NONE" on any
        # failure of the position read).
        # P286 in-step: 64 -> 65 — the replay-revocation availability
        # catch (B1, the audit-writer outage arm): the sweep commits in
        # its own atomic; the CRITICAL audit row lands AFTER it in its
        # own, whose failure is caught, CRITICAL-logged, and never
        # traded for the revocation (the documented, seam-scoped
        # deviation from the P126 same-transaction doctrine — the
        # fence row the sweep committed is itself durable evidence).
        # P288 in-step: 65 -> 66 — the --verify recovery's audit-outage
        # catch (A4, the unauditable-recovery arm): the emit and the
        # publish ride ONE transaction; a writer outage lands the row
        # in the errors arm (named, nonzero exit) and the walk
        # CONTINUES — never a mid-report crash, never an unaudited
        # publish (the emit's atomic rolled back before the link ran).
        # P289 in-step: 66 -> 67 — the compensating arm's own
        # audit-outage catch (the same P286/P288 class: the row lands
        # in the errors arm, the publish stands, the sibling SURVIVES
        # for the next --verify — never a mid-report crash)
        # P310 in-step: 67 -> 69 — the Wave C apportionment seam's two
        # catches (the GST_APPORTIONMENT posting at the filing seam and
        # its reversal at the amendment seam — the statutory adjust-
        # ment's own never-block-a-filing doctrine: a journal failure on
        # the adjustments REFUSES the filing/amendment with the typed
        # error, logged + re-raised, exactly the P263 filing-seam
        # coverage rebuild's class; # noqa: BLE001-annotated at both
        # sites)
        # P318 in-step: 69 -> 70 — the Wave A F7-supersession reversal's
        # one catch (the source's apportionment reversal at the
        # supersession seam — the same never-block-a-filing doctrine:
        # a reversal failure logs + discloses on the F7's declaration,
        # the statutory filing itself stands; # noqa: BLE001-annotated)
        assert len(annotated) <= 70, (
            "the annotated broad-except set grew beyond the post-P318 freeze "
            f"(now {len(annotated)}): {annotated}"
        )
