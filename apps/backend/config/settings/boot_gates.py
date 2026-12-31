"""The shared boot gates — the Django system checks both serving profiles
register (P336 / remediation-wave item D4).

The audit finding (POSTURE-01 / 12-31_1 DEP-04 / 12-30_4 H-02): the eight
boot checks below lived in config/settings/production.py, so ONLY the
production profile registered them. config/settings/service.py — the
Docker/script API entrypoint profile — ran just its SECRET_KEY gate and
passed ``manage.py check`` with a superuser serving role (E095), the
published placeholder password (E096), a published envelope key (E097 /
E098), the localhost passkey pair (E099) or a missing domain schema (E101)
— every posture production refuses at boot.

The fix is this module: the eight gates moved here VERBATIM (logic,
messages, check ids and tags unchanged — the comments travelled with them
and still read "production", which now means every profile that imports
this module). Each decorator runs on import, so importing the module IS
the registration: production.py and service.py both star-import it, and
production.py re-imports the private helpers by name so the standing gate
tests keep reading them off the production module. The development and
testing profiles never import it (their documented localhost / throwaway
posture is the reason these gates exist).

The check ids, in registration order: ledgersg.E095 (the runtime DB role),
E096 (the known-password refusal), W097 (the breach-corpus knobs — a
WARNING: the availability doctrine, never a boot failure), E097 (the AP
encryption key), E098 (the MFA encryption key), E099 (the WebAuthn RP
pair), E100 (the MFA recovery pepper), E101 (the schema presence). One
profile-scoped lane rides E099: under the service profile's explicit
``WEBAUTHN_CONTAINED_LOOPBACK`` declaration the two dev-default refusals
answer ``ledgersg.W099`` (a WARNING) — see the comment above the check.
"""

import base64
import binascii
from typing import Any

from django.core import checks

# P330/D4 (the 2026-12-29 audit reports' C-01 residue): the two Fernet
# envelope literals development.py PUBLISHES — a production boot must
# never seal or unseal AP credentials or TOTP secrets under a key any
# repository reader knows (the dev profile keeps its documented
# throwaways; the production gates refuse them by name).
# P333/D: the two literals testing.py publishes join the list (the same
# public-repository reasoning), and the gates compare DECODED key bytes
# (_PUBLISHED_DEV_FERNET_KEY_BYTES below) — the exact-string membership
# let a padded literal through (see _fernet_key_bytes).
_PUBLISHED_DEV_FERNET_KEYS = {
    "ZGV2LW9ubHktdGhyb3dhd2F5LWFwLWtleS0wMDAwMDA=",
    "ZGV2LW9ubHktdGhyb3dhd2F5LW1mYS1rZXktMDAwMDA=",
    # config/settings/testing.py:34 + :37 — the testing profile's
    # labelled throwaways (the AP envelope + the MFA envelope)
    "dGVzdC1vbmx5LXRocm93YXdheS1hcC1rZXktMDAwMDA=",
    "dGVzdC1vbmx5LXRocm93YXdheS1tZmEta2V5LTAwMDA=",
}


def _fernet_key_bytes(value: str) -> bytes | None:
    """P333/D: the key bytes ``Fernet(value.encode())`` would derive
    from ``value`` — or None when the text is not decodable base64.

    The exact-string denylist compared the TEXT while Fernet compares
    the BYTES: ``Fernet`` tolerates surrounding whitespace (the base64
    decoder discards non-alphabet characters) and a missing ``=``
    padding, so the published key with a trailing newline — the shape
    a file-sourced or docker-injected environment variable carries —
    passed ``value in _PUBLISHED_DEV_FERNET_KEYS`` and booted. This
    helper mirrors Fernet's own tolerance (strip, pad to the 4-character
    boundary, decode) so every encoding of a denylisted key compares
    equal; a decode error is the caller's to refuse (the standing
    "not a valid Fernet key" arm — never a clean pass, never a crash).
    """
    text = value.strip()
    text += "=" * (-len(text) % 4)
    try:
        return base64.urlsafe_b64decode(text)
    except (binascii.Error, ValueError):
        return None


_PUBLISHED_DEV_FERNET_KEY_BYTES = frozenset(
    decoded
    for decoded in (_fernet_key_bytes(literal) for literal in _PUBLISHED_DEV_FERNET_KEYS)
    if decoded is not None
)


def _is_published_fernet_key(value: str) -> bool:
    """P333/D: whether ``value`` IS one of the published envelope keys,
    compared as the decoded bytes Fernet uses (any whitespace or
    padding encoding of a denylisted literal answers True)."""
    decoded = _fernet_key_bytes(value)
    return decoded is not None and decoded in _PUBLISHED_DEV_FERNET_KEY_BYTES


# =============================================================================
# SYSTEM CHECKS
# =============================================================================

# P95/A05: the superuser runtime-role boot guard. The 2026-12-05
# independent audit (finding A05, High) verified that no production
# guard rejects a superuser runtime DB role: FORCE ROW LEVEL SECURITY
# is INERT for superusers (and BYPASSRLS roles), so a superuser-serving
# deployment carries every tenant boundary in application code alone —
# the RLS layer the platform's security model is built on does not
# exist. The check connects, reads rolsuper/rolbypassrls for the
# CURRENT role, and reports an error when either is set —
# `manage.py check` (the compose container's own pre-runserver gate,
# and any deployer's boot step) fails the boot. The SECRET_KEY gate
# above is the precedent: fail fast on a deployment shape the
# platform's security model cannot honor.


@checks.register("database")
def check_runtime_db_role(app_configs: Any, **kwargs: Any) -> list[Any]:  # noqa: ARG001 — the checks contract
    """Refuse to boot when the runtime DB role bypasses RLS."""
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute("SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname = current_user")
        row = cursor.fetchone()
    if row and row[0]:
        return [
            checks.Error(
                "The runtime database role must not be a superuser or "
                "carry BYPASSRLS — FORCE ROW LEVEL SECURITY is inert for "
                "it, so every tenant boundary would rest on application "
                "code alone. Serve as the least-privilege application "
                "role (ledgersg_app, schema §15) instead.",
                id="ledgersg.E095",
            )
        ]
    return []


# The known published placeholder (database_schema.sql pre-v1.2.23 /
# the compose default pre-P122) — a deployment that loaded either
# without rotating leaves the serving role reachable by anyone who
# can reach the database port.
_KNOWN_PLACEHOLDER_PASSWORD = "CHANGE_ME_IN_PRODUCTION"  # noqa: S105 — the published placeholder this guard DETECTS, not a credential


@checks.register("database")
def check_runtime_db_known_password(
    app_configs: object, **kwargs: object
) -> list[checks.Error]:  # noqa: ARG001 — the checks contract
    """Refuse to boot when the serving role still authenticates with
    the published placeholder password (audit 1's M-05, P122).

    PostgreSQL cannot verify a SCRAM verifier in SQL (`pg_authid` is
    superuser-only), so ATTEMPTING the known password IS the check: a
    successful login probe as the configured serving role means the
    deployment loaded the schema (or the compose default) without
    rotating. Conservative: only a positive placeholder-auth fails the
    boot — a probe that cannot authenticate (rotated) or cannot reach
    the server (the boot fails elsewhere) returns no finding.
    """
    import psycopg
    from django.conf import settings

    db = settings.DATABASES["default"]
    user = db.get("USER")
    if not user:
        return []
    try:
        conn = psycopg.connect(
            host=db.get("HOST") or "localhost",
            port=db.get("PORT") or 5432,
            user=user,
            password=_KNOWN_PLACEHOLDER_PASSWORD,
            dbname=db.get("NAME"),
            connect_timeout=3,
        )
    except psycopg.OperationalError:
        # the placeholder did NOT authenticate — rotated (or
        # unreachable: the app's own connection fails the boot there)
        return []
    conn.close()
    return [
        checks.Error(
            "The serving database role still authenticates with the "
            "published placeholder password (CHANGE_ME_IN_PRODUCTION) — "
            "anyone who can reach the database port can log in as the "
            "application role. Rotate it (docker-initdb/03-app-role.sh "
            "/ the schema §15 bootstrap seam) before serving.",
            id="ledgersg.E096",
            hint="Set the password from a required env var "
            "(LEDGERSG_DOCKER_APP_PASSWORD in the contained stack; "
            "psql --set=app_password=… for a bare-metal host — "
            "docs/DEPLOYMENT.md §13).",
        )
    ]


# P132/M-06 (audit 2's M-06): the AP-secret envelope boot gate. The
# envelope itself is fail-closed at use (P97), but a deployment holding
# sealed Access-Point credentials with a missing or wrong key boots
# GREEN today and fails confusingly at the FIRST transmission — the
# audit's "missing-key boot behaviour not evidenced" gap. The check
# fail-closes the three shapes (the E095/E096 convention — the compose
# container's own pre-runserver gate):
#   1. the key set but not a valid Fernet key (every seal would raise
#      at use — a misconfigured envelope);
#   2. sealed rows exist but the key is empty (the deployment holds
#      credentials it cannot unseal);
#   3. a sealed row NEITHER key decrypts (an incomplete rotation — the
#      drift surfaces at boot, not at the first send).
# No sealed rows + no key is CLEAN (Peppol unused — the platform runs;
# ``seal`` still fails closed at use). An unreachable/uninitialized
# database returns no finding (the app's own connection fails the boot
# there — the E096 conservative precedent).
@checks.register("database")  # type: ignore[unused-ignore]
def check_breach_corpus_knobs(app_configs: Any, **kwargs: Any) -> list[Any]:
    """P153/M-06 (audit 2's M-06): the breach-corpus startup check —
    the screening's silent-off state made VISIBLE at boot. The boot
    NEVER fails (the availability doctrine: an empty corpus knob is a
    screening gap, not a serving failure — fail-open at request time
    stays); the WARNING class of the E095/E096 convention is the
    honest severity: the operator sees it at boot and the health
    payload's ``breach_corpus`` block keeps it visible forever.
    """
    from django.conf import settings as dj_settings

    messages = []
    for knob, purpose in (
        ("BREACH_PASSWORD_CORPUS_FILE", "password"),
        ("BREACH_EMAIL_CORPUS_FILE", "email"),
    ):
        value = getattr(dj_settings, knob, "")
        if not value:
            messages.append(
                checks.Warning(
                    f"The {purpose} breach-corpus knob ({knob}) is empty — "
                    "breach screening is OFF for this purpose (fail-open "
                    "at request time by design). Load the corpus export "
                    "and set the knob (docs/DEPLOYMENT.md — the breach "
                    "screening section).",
                    id="ledgersg.W097",
                    hint="The /api/v1/health/ breach_corpus block carries "
                    "the live gauge (loaded + the entry count).",
                )
            )
    return messages


@checks.register("database")  # type: ignore[unused-ignore]
def check_ap_encryption_key(
    app_configs: object, **kwargs: object  # noqa: ARG001 — the checks contract
) -> list[checks.Error]:
    """Refuse to boot into a broken AP-secret envelope posture."""
    from django.conf import settings as dj_settings
    from django.db import connection

    _key: object = kwargs.pop("_key", None)
    if _key is None:
        _key = getattr(dj_settings, "AP_ENCRYPTION_KEY", "") or ""
    _previous: object = kwargs.pop("_previous", None)
    if _previous is None:
        _previous = getattr(dj_settings, "AP_ENCRYPTION_KEY_PREVIOUS", "") or ""
    # the kwargs contract (the tests' injection seam)
    assert isinstance(_key, str) and isinstance(_previous, str)

    def _error(msg: str, hint: str = "") -> checks.Error:
        return checks.Error(msg, id="ledgersg.E097", hint=hint or None)

    # (0) P330/D4: a PUBLISHED development literal is refused by name —
    # a valid Fernet key the whole world can read is no custody at all.
    # P333/D: the comparison is on the DECODED key bytes (whitespace- or
    # padding-padded encodings of a published literal are refused too).
    for slot, value in (("AP_ENCRYPTION_KEY", _key), ("AP_ENCRYPTION_KEY_PREVIOUS", _previous)):
        if _is_published_fernet_key(value):
            return [
                _error(
                    f"{slot} is a PUBLISHED development envelope key — the "
                    "repository carries this literal, so every sealed "
                    "credential would be readable by anyone.",
                    "Generate a fresh Fernet key and re-seal the credentials "
                    "(the rotation runbook: DEPLOYMENT §12.6).",
                )
            ]

    # (1) the key must be a valid Fernet key when set
    if _key:
        from cryptography.fernet import Fernet

        try:
            primary = Fernet(_key.encode())
        except (ValueError, TypeError):
            return [
                _error(
                    "AP_ENCRYPTION_KEY is set but is not a valid Fernet "
                    "key — every credential seal/unseal would fail at use "
                    "(generate one with `python -c \"from "
                    "cryptography.fernet import Fernet; "
                    "print(Fernet.generate_key().decode())\"`).",
                    "The rotation runbook is docs/DEPLOYMENT.md §12.6.",
                )
            ]
    else:
        primary = None

    # the census: the sealed credential rows (one per Peppol-configured org)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT access_point_api_key FROM "
                "gst.organisation_peppol_settings "
                "WHERE access_point_api_key LIKE 'enc:%'"
            )
            sealed = [row[0] for row in cursor.fetchall()]
    except Exception:  # noqa: BLE001 — the E096 conservative precedent: an unreachable/uninitialized DB returns no finding (the app's own connection fails the boot there)
        return []

    if not sealed:
        return []

    # (2) sealed rows with no key: the deployment holds credentials it
    # cannot unseal
    if not _key:
        return [
            _error(
                f"The database holds {len(sealed)} sealed Access-Point "
                "credential(s) (gst.organisation_peppol_settings) but "
                "AP_ENCRYPTION_KEY is empty — transmissions would fail "
                "at use with the typed envelope error (a credential "
                "cannot be unsealed without the key).",
                "Set AP_ENCRYPTION_KEY to the envelope key that sealed "
                "the credentials (the rotation runbook: DEPLOYMENT §12.6).",
            )
        ]

    # (3) the rotation-drift probe: every sealed row must decrypt under
    # the primary or the previous key
    from cryptography.fernet import Fernet, InvalidToken

    previous = None
    if _previous:
        try:
            previous = Fernet(_previous.encode())
        except (ValueError, TypeError):
            return [
                _error(
                    "AP_ENCRYPTION_KEY_PREVIOUS is set but is not a valid "
                    "Fernet key — the decrypt-only rotation window is "
                    "misconfigured (unset it if there is no rotation in "
                    "flight)."
                )
            ]
    undecryptable = 0
    for stored in sealed:
        token = stored[len("enc:") :].encode()
        for fernet in (primary, previous):
            if fernet is None:
                continue
            try:
                fernet.decrypt(token)
                break
            except InvalidToken:
                continue
        else:
            undecryptable += 1
    if undecryptable:
        return [
            _error(
                f"{undecryptable} sealed Access-Point credential(s) cannot "
                "be decrypted by AP_ENCRYPTION_KEY (or "
                "AP_ENCRYPTION_KEY_PREVIOUS, if set) — an incomplete "
                "rotation: the drift surfaces here, at boot, instead of "
                "at the first transmission.",
                "Complete the rotation (re-seal the credentials with the "
                "primary key) or restore the key that sealed them — the "
                "runbook is docs/DEPLOYMENT.md §12.6.",
            )
        ]
    return []


# P136/H-02 — the MFA-secret envelope's boot gate (the E097 mirror):
# ledgersg.E098. The TOTP device rows hold Fernet-sealed secrets; a
# deployment holding sealed rows with a missing/invalid/drifted
# MFA_ENCRYPTION_KEY would pass boot and fail confusingly at the first
# login with a second factor. The three refusal shapes: (1) an invalid
# key when set; (2) sealed rows with no key; (3) rotation drift (rows
# un-sealable under the pair). No sealed rows + no key is CLEAN (MFA
# unused — the platform runs; ``seal`` still fails closed at use). An
# unreachable/uninitialized database returns no finding (the E096
# conservative precedent).
@checks.register("database")  # type: ignore[unused-ignore]
def check_mfa_encryption_key(
    app_configs: object, **kwargs: object  # noqa: ARG001 — the checks contract
) -> list[checks.Error]:
    """Refuse to boot into a broken MFA-secret envelope posture."""
    from django.conf import settings as dj_settings
    from django.db import connection

    _key: object = kwargs.pop("_key", None)
    if _key is None:
        _key = getattr(dj_settings, "MFA_ENCRYPTION_KEY", "") or ""
    _previous: object = kwargs.pop("_previous", None)
    if _previous is None:
        _previous = getattr(dj_settings, "MFA_ENCRYPTION_KEY_PREVIOUS", "") or ""
    # the kwargs contract (the tests' injection seam)
    assert isinstance(_key, str) and isinstance(_previous, str)

    def _error(msg: str, hint: str = "") -> checks.Error:
        return checks.Error(msg, id="ledgersg.E098", hint=hint or None)

    # (0) P330/D4: a PUBLISHED development literal is refused by name
    # (the E097 twin — the TOTP secrets must never be sealed under a
    # key the repository carries). P333/D: compared as decoded key
    # bytes — a padded encoding of a published literal is refused too.
    for slot, value in (("MFA_ENCRYPTION_KEY", _key), ("MFA_ENCRYPTION_KEY_PREVIOUS", _previous)):
        if _is_published_fernet_key(value):
            return [
                _error(
                    f"{slot} is a PUBLISHED development envelope key — the "
                    "repository carries this literal, so every sealed TOTP "
                    "secret would be readable by anyone.",
                    "Generate a fresh Fernet key and re-seal the devices "
                    "(the rotation runbook: DEPLOYMENT §12.6).",
                )
            ]

    # (1) the key must be a valid Fernet key when set
    if _key:
        from cryptography.fernet import Fernet

        try:
            primary = Fernet(_key.encode())
        except (ValueError, TypeError):
            return [
                _error(
                    "MFA_ENCRYPTION_KEY is set but is not a valid Fernet "
                    "key — every TOTP secret seal/unseal would fail at use "
                    "(generate one with `python -c \"from "
                    "cryptography.fernet import Fernet; "
                    "print(Fernet.generate_key().decode())\"`).",
                    "The rotation runbook is docs/DEPLOYMENT.md §12.9.",
                )
            ]
    else:
        primary = None

    # the census: the sealed TOTP device rows
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT secret FROM core.totp_device "
                "WHERE secret LIKE 'enc:%'"
            )
            sealed = [row[0] for row in cursor.fetchall()]
    except Exception:  # noqa: BLE001 — the E096 conservative precedent: an unreachable/uninitialized DB returns no finding (the app's own connection fails the boot there)
        return []

    if not sealed:
        return []

    # (2) sealed rows with no key: the deployment holds MFA devices it
    # cannot unseal
    if not _key:
        return [
            _error(
                f"The database holds {len(sealed)} TOTP device(s) with "
                "sealed secrets (core.totp_device) but MFA_ENCRYPTION_KEY "
                "is empty — every second-factor login would fail with the "
                "typed envelope error (the secret cannot be unsealed "
                "without the key).",
                "Set MFA_ENCRYPTION_KEY to the envelope key that sealed "
                "the devices (the rotation runbook: DEPLOYMENT §12.9).",
            )
        ]

    # (3) the rotation-drift probe: every sealed row must decrypt under
    # the primary or the previous key
    from cryptography.fernet import InvalidToken

    previous = None
    if _previous:
        try:
            from cryptography.fernet import Fernet as _Fernet

            previous = _Fernet(_previous.encode())
        except (ValueError, TypeError):
            return [
                _error(
                    "MFA_ENCRYPTION_KEY_PREVIOUS is set but is not a valid "
                    "Fernet key — the decrypt-only rotation window is "
                    "misconfigured (unset it if there is no rotation in "
                    "flight)."
                )
            ]
    undecryptable = 0
    for stored in sealed:
        token = stored[len("enc:") :].encode()
        for fernet in (primary, previous):
            if fernet is None:
                continue
            try:
                fernet.decrypt(token)
                break
            except InvalidToken:
                continue
        else:
            undecryptable += 1
    if undecryptable:
        return [
            _error(
                f"{undecryptable} sealed TOTP secret(s) cannot be "
                "decrypted by MFA_ENCRYPTION_KEY (or "
                "MFA_ENCRYPTION_KEY_PREVIOUS, if set) — an incomplete "
                "rotation: the drift surfaces here, at boot, instead of "
                "at the first second-factor login.",
                "Complete the rotation (the devices re-seal at "
                "re-enrollment) or restore the key that sealed them — "
                "the runbook is docs/DEPLOYMENT.md §12.9.",
            )
        ]
    return []


# P159 / audit 2's L-04 — the WebAuthn RP pair's production boot gate:
# ledgersg.E099 (the E098-style extension the register names). The passkey
# RP knobs default to localhost in dev/test (config/settings/base.py:413-
# 414, documented in DEPLOYMENT §12.11 — the audit's own "Documented;
# production sets its own knobs" posture); a production deployment that
# forgets the pair silently binds every passkey ceremony to localhost —
# the browser's origin check fails every production ceremony, and a
# misconfigured proxy can bind the RP to the wrong host. The three
# refusal shapes: (1) the localhost/default RP id; (2) the localhost or
# plain-http origin; (3) the split-brain pair — a registrable origin on
# a DIFFERENT host than the RP id. The dev/test settings files never
# register this check (their defaults are the documented posture).
# P336/D4 (the contained-stack lane): the service profile now registers
# this gate too, and the contained Docker stack — loopback-bound, no
# browser caller by design — would otherwise refuse to boot on the dev
# pair it truthfully serves. When that profile carries the EXPLICIT
# declaration ``WEBAUTHN_CONTAINED_LOOPBACK=True`` (config/settings/
# service.py alone binds it from the environment — the variable is inert
# under production, which never defines the setting), the two dev-default
# refusals answer a VISIBLE warning (``ledgersg.W099``) instead of the
# Error: never silence, printed on every ``manage.py check``. The
# declaration covers the loopback posture ONLY — a split pair, or a
# plain-http origin on a real host, stays the Error.
@checks.register("database")  # type: ignore[unused-ignore]
def check_webauthn_rp_pair(
    app_configs: object,
    _rp_id: str | None = None,  # the test seam (the E097/E098 convention)
    _origin: str | None = None,
    **kwargs: object,
) -> list[checks.CheckMessage]:  # noqa: ARG001 — the checks contract
    """Refuse to boot into a localhost-bound passkey posture."""
    from urllib.parse import urlparse

    from django.conf import settings as dj_settings

    rp_id = _rp_id if _rp_id is not None else getattr(dj_settings, "WEBAUTHN_RP_ID", "")
    origin = _origin if _origin is not None else getattr(dj_settings, "WEBAUTHN_ORIGIN", "")

    def _error(msg: str, hint: str = "") -> checks.Error:
        return checks.Error(msg, id="ledgersg.E099", hint=hint or None)

    _hint = (
        "Set both knobs to the production host (the runbook: "
        "docs/DEPLOYMENT.md §12.11 — the WebAuthn/passkey posture): "
        "WEBAUTHN_RP_ID=ledgersg.example.com + "
        "WEBAUTHN_ORIGIN=https://ledgersg.example.com."
    )

    # the P336/D4 contained-stack lane (the module comment above the check)
    _declared_contained = bool(
        getattr(dj_settings, "WEBAUTHN_CONTAINED_LOOPBACK", False)
    )
    _loopback_rp = not rp_id or rp_id == "localhost"
    _parsed_origin = urlparse(origin or "")
    _loopback_origin = not origin or _parsed_origin.hostname in {
        "localhost",
        "127.0.0.1",
    }

    def _dev_default(msg: str) -> list[checks.CheckMessage]:
        """The dev-default refusal: the Error, unless the contained loopback
        posture was explicitly declared and BOTH knobs are loopback-shaped
        (a loopback RP id with a real-host origin is a split pair — the
        Error stands)."""
        if _declared_contained and _loopback_rp and _loopback_origin:
            return [
                checks.Warning(
                    msg
                    + " (the contained loopback posture — declared through "
                    "WEBAUTHN_CONTAINED_LOOPBACK; a deployment that serves a "
                    "browser sets the real pair and clears the flag).",
                    id="ledgersg.W099",
                    hint=_hint,
                )
            ]
        return [_error(msg, _hint)]

    # (1) the RP id must be a registrable host, never the dev default
    if _loopback_rp or "." not in rp_id:
        return _dev_default(
            f"WEBAUTHN_RP_ID is '{rp_id}' — the dev/test default. "
            "Every production passkey ceremony would bind to "
            "localhost and fail the browser's origin check."
        )

    # (2) the origin must be https on a real host, never the dev default
    parsed = urlparse(origin)
    if (
        not origin
        or origin == "http://localhost:3000"
        or parsed.scheme != "https"
        or not parsed.hostname
    ):
        return _dev_default(
            f"WEBAUTHN_ORIGIN is '{origin}' — the production origin "
            "must be the deployment's own https URL (the WebAuthn "
            "ceremony requires a secure context; the localhost / "
            "plain-http defaults are the dev/test posture)."
        )

    # (3) the pair must describe ONE deployment host (the split-brain
    # shape: the credential binds to the RP id while the ceremony is
    # served from another origin — every ceremony fails)
    if not parsed.hostname.endswith("." + rp_id) and parsed.hostname != rp_id:
        return [
            _error(
                f"WEBAUTHN_ORIGIN's host '{parsed.hostname}' does not "
                f"match WEBAUTHN_RP_ID '{rp_id}' — the pair must "
                "describe one deployment host (a split pair binds the "
                "credential to one host while serving the ceremony "
                "from another).",
                _hint,
            )
        ]

    return []


# P254 (report _4's LSG18-L06b hardening half) — the recovery-digest
# pepper's boot gate (the E098 mirror, the seventh registered check):
# ledgersg.E100. The recovery-code rows hold digest-only secrets;
# without a server pepper an unsalted digest leaks to offline brute
# force with the database alone (the audit's own reasoning for the
# low-entropy legacy shapes). The refusal shapes: (1) a pepper set
# but too weak (< 32 chars — the gate's entropy floor); (2) recovery
# rows present with NO pepper (the posture refusal — the operator
# sets MFA_RECOVERY_PEPPER before production serves MFA). No rows +
# no pepper is CLEAN (MFA unused — the platform runs; the dev and
# testing profiles keep their documented throwaway defaults). An
# unreachable/uninitialized database returns no finding (the E096
# conservative precedent).
@checks.register("database")  # type: ignore[unused-ignore]
def check_mfa_recovery_pepper(
    app_configs: object, **kwargs: object  # noqa: ARG001 — the checks contract
) -> list[checks.Error]:
    """Refuse to boot into an un-peppered recovery-digest posture."""
    from django.conf import settings as dj_settings
    from django.db import connection

    _pepper: object = kwargs.pop("_pepper", None)
    if _pepper is None:
        _pepper = getattr(dj_settings, "MFA_RECOVERY_PEPPER", "") or ""
    _rows: object = kwargs.pop("_rows", None)
    assert isinstance(_pepper, str)
    # the kwargs contract (the tests' injection seam — the E098
    # _key/_previous precedent)

    def _error(msg: str, hint: str = "") -> checks.Error:
        return checks.Error(msg, id="ledgersg.E100", hint=hint or None)

    # (1) the entropy floor — a pepper below 32 chars adds no work
    # factor worth the name. P333/D: the floor measures the STRIPPED
    # value — surrounding whitespace is no entropy (a 31-char pepper
    # plus a space passed the raw-length floor pre-P333); the raw
    # truthiness stays the gate, so a whitespace-ONLY pepper is still
    # refused here (0 chars), never read as "a pepper is set".
    _pepper_text = _pepper.strip()
    if _pepper and len(_pepper_text) < 32:
        return [
            _error(
                f"MFA_RECOVERY_PEPPER is too weak ({len(_pepper_text)} chars "
                "— the floor is 32): the recovery digests' offline "
                "brute-force resistance rides the pepper's entropy.",
                "Generate a 32+ char random secret (e.g. openssl rand "
                "-base64 32) and set MFA_RECOVERY_PEPPER.",
            )
        ]

    if _rows is None:
        try:
            with connection.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM core.totp_recovery_code "
                    "WHERE used_at IS NULL AND revoked_at IS NULL"
                )
                row = cur.fetchone()
            outstanding = int(row[0]) if row else 0
        except Exception:  # noqa: BLE001 — the E096 conservative precedent
            # an uninitialized/unreachable DB returns no finding (the
            # boot must not fail on a DB that is not there yet)
            return []
    else:
        assert isinstance(_rows, list)
        outstanding = len(_rows)

    # (2) the posture refusal — recovery rows with no pepper
    if outstanding and not _pepper:
        return [
            _error(
                f"{outstanding} outstanding recovery-code row(s) with no "
                "MFA_RECOVERY_PEPPER — the digests are unsalted at rest; "
                "a database leak alone suffices for offline brute force "
                "(audit report _4 LSG18-L06b).",
                "Set MFA_RECOVERY_PEPPER (32+ chars) — the dual-read "
                "window keeps the pre-pepper rows consuming; the runbook "
                "is docs/DEPLOYMENT.md §12.9c.",
            )
        ]
    return []


# P264/F-2 — the schema-presence boot gate: ledgersg.E101. The
# pre-P264 runtime fallback in common/db/backend/base.py met a
# missing domain schema by CREATING it (plus GRANT USAGE ... TO
# PUBLIC) at request time — a silent empty-state failure: the app
# served against a database whose domain tables never loaded. The
# fallback is deleted (a search_path naming absent schemas is
# silently ignored at connect — the premise was never a real
# PostgreSQL failure mode); THIS check is its fail-closed
# replacement: a deployment whose database is missing a domain
# schema answers a boot ERROR naming it, before the first request.
# An unreachable/uninitialized database returns no finding (the
# E096 conservative precedent — the app's own connection fails the
# boot there).
REQUIRED_SCHEMAS = (
    "core",
    "coa",
    "gst",
    "journal",
    "invoicing",
    "banking",
    "audit",
)


@checks.register("database")  # type: ignore[unused-ignore]
def check_schema_presence(
    app_configs: object, **kwargs: object  # noqa: ARG001 — the checks contract
) -> list[checks.Error]:
    """Refuse to boot against a database missing a domain schema."""
    from django.db import connections

    try:
        with connections["default"].cursor() as cursor:
            cursor.execute(
                "SELECT nspname FROM pg_catalog.pg_namespace "
                "WHERE nspname = ANY(%s)",
                [list(REQUIRED_SCHEMAS)],
            )
            present = {str(row[0]) for row in cursor.fetchall()}
    except Exception:  # noqa: BLE001 — the E096 conservative precedent
        # an uninitialized/unreachable DB returns no finding (the boot
        # fails at the app's own connection there)
        return []

    missing = sorted(set(REQUIRED_SCHEMAS) - present)
    if missing:
        return [
            checks.Error(
                "Database is missing required schemas: "
                + ", ".join(missing)
                + ". Apply apps/backend/database_schema.sql before "
                "starting the app (schema creation is deploy-time "
                "only — the SQL-First doctrine).",
                id="ledgersg.E101",
                hint="The pre-P264 runtime fallback silently recreated "
                "empty schemas at request time; the boot now fails "
                "closed instead.",
            )
        ]
    return []
