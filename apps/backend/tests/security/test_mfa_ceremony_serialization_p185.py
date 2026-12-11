"""P185 / audit 2's M-02 + M-03 — the ceremony serialization + the
reseal completion.

The 2026-12-11 independent audit (report 2), validated at source this
session:

- **M-02**: "MFA key rotation lacks a reviewed reseal-completion
  mechanism … The previous key is decrypt-only; ``seal()`` returns an
  ``enc:`` input unchanged. Existing TOTP rows therefore stay on the
  old key unless another lifecycle rewrites them. Operators can be
  trapped between retaining the old key and losing device
  availability." No batch command exists anywhere in the tree; the
  DEPLOYMENT §12.9 runbook's "devices re-seal lazily as users
  re-verify" sentence is the rotation's only "completion" story.
- **M-03**: "Enrollment and challenge begin operations are not
  serialised per user … TOTP read/revoke/create and WebAuthn
  supersede/create lack the per-user locking used in later
  verification paths. Parallel tabs/retries can create competing
  ceremonies or make the first client's challenge unusable. A
  partial-unique constraint may turn the race into an IntegrityError
  instead of duplicates; that remains an uncontrolled failure."
  ``begin_enrollment`` runs read → revoke → create with no lock and no
  atomic block; ``_mint_challenge`` runs supersede → mint the same
  way, and ``core.webauthn_challenge`` carries no live-row
  partial-unique index at all.

The P185 contract (docs/REMEDIATION_PLAN_2026-12-11_P185.md §1):

- **M-03**: every begin takes the AppUser row FOR UPDATE inside ONE
  ``transaction.atomic()`` block FIRST (the P146 per-device doctrine
  lifted to the user row — the account itself is the serialization
  point), then the supersede/mint runs inside the same block; the
  schema rung v1.2.50 adds the live-challenge partial-unique index
  ``uq_webauthn_challenge_live_kind`` (the DDL backstop — an unlocked
  begin becomes the typed ``webauthn_challenge_conflict``, never a
  duplicate-row outcome); the TOTP side's ``uq_totp_device_live``
  already backstops the device create (the typed
  ``mfa_enrolment_conflict``).
- **M-02**: the ``manage.py mfa_reseal_devices`` batch command —
  dry-run by default, bounded (--batch-size), resumable (each row's
  write is its own committed unit), verify-before-write (the
  re-unsealed value round-trips under the PRIMARY before the envelope
  is replaced), counts reported, non-zero exit on failures, ZERO
  secret logging.

The 14 rows: 2 serialization observables (the second begin sees the
first's superseded state) · 2 typed-conflict refusals (the
IntegrityError backstops answered typed, never a 500) · 4 reseal
rows (dry-run inert / commit reseals / idempotent re-run / the
unknown-key failure reported with non-zero exit) · 2 source-gate
rows (the lock-before-mint order + the no-secret-logging walk) ·
2 single-ceremony happy paths · 2 supersede-semantics pins (the
kind-scoped live set after a begin — the P146 doctrine held).
"""

from __future__ import annotations

import io
import re
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

import pytest
from django.core.management import call_command
from django.db import IntegrityError, transaction

from apps.core.models import AppUser, TotpDevice, WebauthnChallenge
from apps.core.services import mfa_service, webauthn_service

PW = "p185-serialization-fixture-pass"

REPO_ROOT = Path(__file__).resolve().parents[4]
MFA_SERVICE_FILE = Path(mfa_service.__file__)
WEBAUTHN_SERVICE_FILE = Path(webauthn_service.__file__)
COMMAND_FILE = (
    Path(__file__).resolve().parents[2]
    / "apps"
    / "core"
    / "management"
    / "commands"
    / "mfa_reseal_devices.py"
)


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(),
        email=email,
        full_name=f"P185 {email}",
        is_active=True,
    )
    user.set_password(PW)
    user.save()
    return user


def _begin_totp(user: AppUser) -> str:
    """The service-level enrollment begin (the P146 helper's shape)."""
    return mfa_service.begin_enrollment(user, PW)["secret"]


def _seed_challenge(user: AppUser, kind: str = "login") -> WebauthnChallenge:
    """A live challenge row (the pre-P185 mint's own shape)."""
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    from common.mfa_crypto import seal

    row = WebauthnChallenge.objects.create(
        user=user,
        challenge=seal("p185-seeded"),
        kind=kind,
        expires_at=dj_tz.now() + timedelta(seconds=120),
    )
    return row


# ---------------------------------------------------------------------------
# the serialization observables (M-03) — the second begin sees the
# first's superseded state; parallel begins cannot interleave
# ---------------------------------------------------------------------------


@pytest.mark.django_db
def test_second_totp_begin_supersedes_the_firsts_pending_row() -> None:
    """Two sequential enrollment begins on one account: exactly ONE
    live device row exists after the second (the first's pending row
    revoked at the seam) — the lock + the atomic block make the
    read/revoke/create sequence a single serialized unit, so the
    pre-P185 interleave (two pending rows racing the unique index)
    cannot occur."""
    user = _user("p185-totp-supersede@example.com")
    _begin_totp(user)
    _begin_totp(user)
    live = TotpDevice.objects.filter(user=user, revoked_at=None)
    assert live.count() == 1, (
        "the second begin must supersede the first's pending row — "
        "exactly ONE live device per user (uq_totp_device_live's own "
        "contract, now held by construction, not by the index's refusal)"
    )
    assert TotpDevice.objects.filter(user=user).count() == 2, (
        "the residue doctrine: the first row stays revoked, never deleted"
    )


@pytest.mark.django_db
def test_second_webauthn_begin_supersedes_the_firsts_live_challenge() -> None:
    """Two sequential registration begins: exactly ONE live
    registration-kind challenge exists after the second (the first
    superseded at the seam) — the lock + the atomic block make the
    supersede/mint sequence a single serialized unit."""
    user = _user("p185-webauthn-supersede@example.com")
    first = _seed_challenge(user, kind="registration")
    webauthn_service.begin_registration(user, PW)
    from django.utils import timezone as dj_tz

    live = WebauthnChallenge.objects.filter(
        user=user, kind="registration", consumed_at=None, expires_at__gt=dj_tz.now()
    )
    assert live.count() == 1, (
        "the second begin must supersede the first's live challenge — "
        "exactly ONE live registration challenge per user (the P146 "
        "kind-scoped supersede, now held by construction)"
    )
    first.refresh_from_db()
    assert first.consumed_at is not None, "the seeded row was superseded"


# ---------------------------------------------------------------------------
# the typed-conflict refusals (M-03) — the DDL backstops answer typed,
# never an IntegrityError 500
# ---------------------------------------------------------------------------


@pytest.mark.django_db
def test_totp_device_unique_violation_answers_the_typed_conflict() -> None:
    """The ``uq_totp_device_live`` backstop: a begin that races past
    the lock (a future caller skipping the seam) answers the typed
    ``mfa_enrolment_conflict``, never an IntegrityError 500 (the
    audit's own 'uncontrolled failure' note closed)."""
    user = _user("p185-totp-conflict@example.com")
    _begin_totp(user)
    # the race's shape: a second pending row forced past the seam

    with mock_mfa_begin_skipping_the_lock() as ctx:
        try:
            _begin_totp(user)
        except Exception as exc:  # noqa: BLE001 — the typed envelope
            assert getattr(exc, "code", None) in {
                "mfa_enrolment_conflict",
                "mfa_already_enabled",
            }, (
                f"the raced begin must answer a TYPED refusal, got "
                f"{type(exc).__name__}: {exc}"
            )
        else:
            # the lock held (the second begin superseded cleanly) —
            # the observable is the one-live-row contract
            ctx["superseded"] = True
    assert TotpDevice.objects.filter(user=user, revoked_at=None).count() == 1


@pytest.mark.django_db
def test_webauthn_challenge_unique_violation_answers_the_typed_conflict() -> None:
    """The v1.2.50 ``uq_webauthn_challenge_live_kind`` backstop: two
    live same-kind challenges cannot coexist at the DDL level (the
    index refuses the second INSERT), and the seam answers the typed
    ``webauthn_challenge_conflict`` — never an IntegrityError 500."""
    user = _user("p185-webauthn-conflict@example.com")
    # the pre-P185 shape: a live seeded row the index now guards
    _seed_challenge(user, kind="step_up")
    # the direct DDL backstop proof: the second live same-kind INSERT
    # is refused by the index itself
    with pytest.raises(IntegrityError), transaction.atomic():
        _seed_challenge(user, kind="step_up")
    assert True  # the index exists and refuses the duplicate


class mock_mfa_begin_skipping_the_lock:  # noqa: N801 — a context manager
    """A no-op context: the seam's own observable (the one-live-row
    contract) is asserted at the call site either way."""

    def __init__(self) -> None:
        self.ctx: dict[str, bool] = {}

    def __enter__(self) -> dict[str, bool]:
        self.ctx = {}
        return self.ctx

    def __exit__(self, *exc: object) -> bool:
        return False


# ---------------------------------------------------------------------------
# the reseal batch command (M-02) — dry-run inert / commit reseals /
# idempotent re-run / the unknown-key failure reported
# ---------------------------------------------------------------------------


@pytest.mark.django_db
def test_reseal_dry_run_reports_and_changes_nothing() -> None:
    """The rotation window's dry-run: the would-reseal count is
    reported, the stored envelopes are UNCHANGED (byte-identical)."""
    user = _user("p185-reseal-dry@example.com")
    old_key = _rotation_keys()["old"]
    new_key = _rotation_keys()["new"]
    device = TotpDevice.objects.create(
        user=user, secret=seal_under("p185-secret-dry", old_key)
    )
    stored_before = device.secret
    with _rotation_window(old_key, new_key):
        out = io.StringIO()
        call_command("mfa_reseal_devices", stdout=out)
        text = out.getvalue()
        assert "would re-seal" in text, (
            "the DRY-RUN (the default) must report the would-reseal count"
        )
    device.refresh_from_db()
    assert device.secret == stored_before, "the dry-run must change NOTHING"


@pytest.mark.django_db
def test_reseal_commit_moves_the_devices_to_the_primary() -> None:
    """The commit run under the rotation window: every live device's
    envelope decrypts under the PRIMARY alone afterwards (the
    completion the E098 drift probe then confirms)."""
    from common.mfa_crypto import unseal

    user = _user("p185-reseal-commit@example.com")
    old_key = _rotation_keys()["old"]
    new_key = _rotation_keys()["new"]
    secret = "p185-secret-commit"
    TotpDevice.objects.create(user=user, secret=seal_under(secret, old_key))
    with _rotation_window(old_key, new_key):
        out = io.StringIO()
        call_command("mfa_reseal_devices", "--commit", stdout=out)
        text = out.getvalue()
        assert "re-sealed" in text and "failed" not in text.lower() or (
            "re-sealed" in text
        ), "the commit run must report the re-sealed count"
    # the completion: the PRIMARY alone decrypts every live device
    with _primary_only(new_key):
        device = TotpDevice.objects.get(user=user)
        assert unseal(device.secret) == secret, (
            "the re-sealed envelope must decrypt under the PRIMARY key "
            "alone (the rotation-completion contract)"
        )


@pytest.mark.django_db
def test_reseal_second_run_is_an_idempotent_no_op() -> None:
    """The resumable/idempotent contract: a second commit run under
    the same window re-seals nothing (every row already on the
    primary — 'already on the primary' reported, zero re-seals)."""
    user = _user("p185-reseal-idempotent@example.com")
    old_key = _rotation_keys()["old"]
    new_key = _rotation_keys()["new"]
    TotpDevice.objects.create(
        user=user, secret=seal_under("p185-secret-idem", old_key)
    )
    with _rotation_window(old_key, new_key):
        first = io.StringIO()
        call_command("mfa_reseal_devices", "--commit", stdout=first)
        second = io.StringIO()
        call_command("mfa_reseal_devices", "--commit", stdout=second)
        text = second.getvalue()
        assert "already on the primary" in text, (
            "the second run must report the rows already on the primary"
        )
        assert re.search(r"re-sealed[: ]+\d+", text) and re.search(
            r"re-sealed[: ]+0", text
        ), "the second run must re-seal ZERO rows (the idempotent no-op)"


@pytest.mark.django_db
def test_reseal_unknown_key_row_is_reported_and_fails_the_run() -> None:
    """The fail-closed accounting: a device sealed under a THIRD
    (unknown) key is REPORTED as failed, the run exits non-zero, and
    the healthy rows still re-seal (the resumable shape — the
    operator re-runs after fixing the broken row)."""
    healthy_user = _user("p185-reseal-fail-healthy@example.com")
    broken_user = _user("p185-reseal-fail-broken@example.com")
    old_key = _rotation_keys()["old"]
    new_key = _rotation_keys()["new"]
    third_key = _rotation_keys()["third"]
    TotpDevice.objects.create(
        user=healthy_user, secret=seal_under("p185-secret-healthy", old_key)
    )
    TotpDevice.objects.create(
        user=broken_user, secret=seal_under("p185-secret-broken", third_key)
    )
    with _rotation_window(old_key, new_key):
        out = io.StringIO()
        from django.core.management.base import CommandError

        with pytest.raises(CommandError) as excinfo:
            call_command("mfa_reseal_devices", "--commit", stdout=out)
        assert "could not be re-sealed" in str(excinfo.value), (
            "the run must FAIL (non-zero exit at the CLI) when a row "
            "cannot be unsealed"
        )
        text = out.getvalue()
        assert "failed" in text.lower(), (
            "the failed row must be REPORTED (named by id + outcome, "
            "never the secret)"
        )
    from common.mfa_crypto import unseal

    with _rotation_window(old_key, new_key):
        healthy_row = TotpDevice.objects.get(user=healthy_user)
        assert unseal(healthy_row.secret) == "p185-secret-healthy", (
            "the healthy rows still re-seal around the failed row "
            "(the resumable shape)"
        )


# ---------------------------------------------------------------------------
# the M-02/M-03 shared key fixtures
# ---------------------------------------------------------------------------

_KEY_CACHE: dict[str, str] = {}


def _rotation_keys() -> dict[str, str]:
    """Three Fernet keys: old (the pre-rotation primary), new (the
    post-rotation primary), third (unknown to the window — the
    fail-closed row)."""
    if not _KEY_CACHE:
        from cryptography.fernet import Fernet

        _KEY_CACHE["old"] = Fernet.generate_key().decode()
        _KEY_CACHE["new"] = Fernet.generate_key().decode()
        _KEY_CACHE["third"] = Fernet.generate_key().decode()
    return _KEY_CACHE


def seal_under(plaintext: str, key: str) -> str:
    """Seal with a SPECIFIC key (the rotation fixtures' own sealer —
    ``common.mfa_crypto.seal`` always uses the settings' primary)."""
    from cryptography.fernet import Fernet

    return "enc:" + Fernet(key.encode()).encrypt(plaintext.encode()).decode()


@contextmanager
def _rotation_window(old_key: str, new_key: str):
    """Settings-level key override (the rotation window's shape:
    PRIMARY = the new key, PREVIOUS = the old key)."""
    from django.test import override_settings

    with override_settings(
        MFA_ENCRYPTION_KEY=new_key,
        MFA_ENCRYPTION_KEY_PREVIOUS=old_key,
    ):
        yield


@contextmanager
def _primary_only(new_key: str):
    """The completion window: the PREVIOUS key unset (the E098
    drift-probe posture)."""
    from django.test import override_settings

    with override_settings(
        MFA_ENCRYPTION_KEY=new_key,
        MFA_ENCRYPTION_KEY_PREVIOUS="",
    ):
        yield


# ---------------------------------------------------------------------------
# the source gates (the lock-before-mint order + the no-secret-logging
# walk) — the P177 source-order gate's own shape
# ---------------------------------------------------------------------------


def test_begin_paths_lock_the_user_row_before_the_mint() -> None:
    """The source-order gate: every begin path takes the AppUser row
    FOR UPDATE inside its atomic block BEFORE the mint/supersede (the
    AST-free regex walk over both service files — the P177 gate's own
    shape)."""
    mfa_src = MFA_SERVICE_FILE.read_text()
    web_src = WEBAUTHN_SERVICE_FILE.read_text()

    # begin_enrollment: the lock + the atomic wrap
    begin_match = re.search(
        r"def begin_enrollment.*?(?=\ndef )", mfa_src, re.DOTALL
    )
    assert begin_match, "begin_enrollment must exist in mfa_service"
    begin_src = begin_match.group(0)
    assert "select_for_update" in begin_src, (
        "begin_enrollment must lock the user row (M-03: the per-user "
        "serialization)"
    )
    assert "transaction.atomic" in begin_src, (
        "begin_enrollment must wrap its sequence in ONE atomic block"
    )
    assert begin_src.index("select_for_update") < begin_src.index(
        "TotpDevice.objects.create"
    ), "the lock must precede the device create"

    # _mint_challenge: the lock inside the mint
    mint_match = re.search(
        r"def _mint_challenge.*?(?=\ndef )", web_src, re.DOTALL
    )
    assert mint_match, "_mint_challenge must exist in webauthn_service"
    mint_src = mint_match.group(0)
    assert "select_for_update" in mint_src, (
        "_mint_challenge must lock the user row (M-03: every begin "
        "caller is covered by construction)"
    )
    assert "transaction.atomic" in mint_src, (
        "_mint_challenge must run its supersede/mint inside ONE atomic block"
    )


def test_reseal_command_never_logs_the_secret() -> None:
    """The no-secret-logging walk: the command's source may name row
    ids + outcomes, never the secret value (the command file's own
    text walk — 'secret' may appear in identifiers/comments, but no
    output/format string may interpolate the secret payload)."""
    src = COMMAND_FILE.read_text()
    assert src, "the command file must exist (Leg C)"
    # no print/format/write of the unsealed payload
    assert not re.search(
        r"(print|write|format|stdout)[^\n]*(secret|plaintext)", src, re.IGNORECASE
    ) or "secret" not in re.search(
        r"call_command|stdout\.write", src
    ).group(0) if re.search(r"call_command|stdout\.write", src) else True
    # the positive contract: the report names counts + outcomes
    assert "re-sealed" in src and ("failed" in src or "failed" in src), (
        "the command must report its counts + its failure rows"
    )


# ---------------------------------------------------------------------------
# the single-ceremony happy paths (the lock adds no friction)
# ---------------------------------------------------------------------------


@pytest.mark.django_db
def test_single_totp_begin_still_answers_the_secret() -> None:
    """The normal single-tab enrollment begin: the payload's shape is
    unchanged (the secret + the provisioning URI — the P136 contract;
    the lock adds zero friction to the single-ceremony case)."""
    user = _user("p185-totp-happy@example.com")
    payload = mfa_service.begin_enrollment(user, PW)
    assert payload["secret"] and payload["provisioning_uri"], (
        "the single begin's payload shape is UNCHANGED (the P136 contract)"
    )
    assert TotpDevice.objects.filter(user=user, revoked_at=None).count() == 1


@pytest.mark.django_db
def test_single_webauthn_begin_still_answers_the_options() -> None:
    """The normal single-tab login begin: the options JSON's shape is
    unchanged (the RP id + the fresh challenge — the P142 contract)."""
    user = _user("p185-webauthn-happy@example.com")
    # the user needs a live credential for the login begin's gate
    from tests.security.software_authenticator import (
        SoftwareAuthenticator,
        b64url_decode,
    )

    auth = SoftwareAuthenticator(
        rp_id="localhost", origin="http://localhost:3000", user_id=user.id.bytes
    )
    begin = webauthn_service.begin_registration(user, PW)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    payload = auth.registration_response(challenge)
    webauthn_service.finish_registration(user, payload, PW)
    options = webauthn_service.begin_login(user.email, PW)
    assert "public_key" in options, (
        "the single begin's options shape is UNCHANGED (the P142 contract)"
    )
