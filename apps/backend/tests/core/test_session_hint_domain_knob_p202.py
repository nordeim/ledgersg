"""P202 / Leg C — the hint-cookie ``Domain`` knob (the split-host
reload-bounce's registered fix — ``docker/README.md`` row 20: "an
env-driven cookie Domain (code change in ``_refresh_cookie.py``)").

The finding (measured at this tree): the JS-readable ``session_hint``
marker cookie is written HOST-ONLY — ``set_session_hint`` passes no
``domain`` — so on the split-host topology (the web app on
``ledgersg.example``, the API on ``api.ledgersg.example``) the hint
lives on the API hostname and is INVISIBLE to the web host's JS; the
pre-flight refresh never fires after a reload drops the in-memory
access token, and the operator bounces to /login. The refresh cookie
itself would be sent (same registrable domain ⇒ same-site) — the
client just never attempts it without the hint.

The fix (the registered closure option 2): the
``SESSION_HINT_COOKIE_DOMAIN`` settings knob — empty/unset = HOST-ONLY
(the localhost DX posture and the z_sandbox mirror UNTOUCHED); set =
the hint cookie (and ONLY the hint — the HttpOnly refresh token stays
host-only on the API host, where it is both sent and needed) carries
the ``Domain`` attribute so the web hostname can read the evidence
marker. ``delete_session_hint`` clears under the SAME domain — a
mismatched delete would strand the cookie on the scoped path.

The contract this file pins (RED first, then GREEN):

- **The default is byte-identical**: unset/empty knob → host-only,
  exactly today's cookie (no DX/mirror regression).
- **The knob binds**: set → the hint morsel carries the Domain.
- **The refresh cookie stays host-only**: the knob moves ONLY the
  hint (the token's own cookie is untouched).
- **The delete matches**: the hint dies under the same domain.
"""

from __future__ import annotations

from django.http import HttpResponse
from django.test import override_settings

from apps.core.views._refresh_cookie import (
    REFRESH_COOKIE_NAME,
    SESSION_HINT_COOKIE_NAME,
    delete_session_cookies,
    delete_session_hint,
    set_session_cookies,
    set_session_hint,
)


def _hint_morsel(response: HttpResponse) -> dict[str, str]:
    morsel = response.cookies[SESSION_HINT_COOKIE_NAME]
    return dict(morsel.items())


class TestTheDefaultIsHostOnlyP202:
    def test_unset_knob_writes_the_host_only_hint(self) -> None:
        """The DX/mirror posture: no knob → no Domain attribute —
        byte-identical to the pre-P202 cookie."""
        response = HttpResponse()
        with override_settings(SESSION_HINT_COOKIE_DOMAIN=""):
            set_session_hint(response)
        assert _hint_morsel(response).get("domain", "") == ""

    def test_the_knob_is_a_settings_key(self) -> None:
        from django.conf import settings

        assert hasattr(settings, "SESSION_HINT_COOKIE_DOMAIN"), (
            "the knob must live in the settings (base.py) — never a "
            "module constant the operator cannot turn"
        )


class TestTheKnobBindsP202:
    def test_set_knob_carries_the_domain(self) -> None:
        response = HttpResponse()
        with override_settings(SESSION_HINT_COOKIE_DOMAIN="ledgersg.example"):
            set_session_hint(response)
        assert _hint_morsel(response).get("domain", "") == "ledgersg.example"

    def test_the_refresh_cookie_stays_host_only(self) -> None:
        """The knob moves ONLY the evidence marker — the HttpOnly
        refresh token stays host-only on the API host (where it is
        sent and needed; widening its domain would only loosen it)."""
        response = HttpResponse()
        with override_settings(SESSION_HINT_COOKIE_DOMAIN="ledgersg.example"):
            set_session_cookies(response, "refresh-token-value")
        refresh = response.cookies[REFRESH_COOKIE_NAME]
        assert not refresh.get("domain"), (
            "the refresh cookie NEVER carries the knob's Domain"
        )
        assert refresh.get("httponly")
        assert _hint_morsel(response).get("domain", "") == "ledgersg.example"


class TestTheDeleteMatchesP202:
    def test_the_hint_dies_under_the_same_domain(self) -> None:
        response = HttpResponse()
        with override_settings(SESSION_HINT_COOKIE_DOMAIN="ledgersg.example"):
            delete_session_hint(response)
        morsel = response.cookies[SESSION_HINT_COOKIE_NAME]
        # a delete on a domain-scoped cookie must carry the SAME
        # domain, or the browser keeps the live cookie and only drops
        # the host-only ghost
        assert morsel.get("domain", "") == "ledgersg.example"
        assert str(morsel.get("max-age", "")) == "0"

    def test_the_full_session_delete_mirrors(self) -> None:
        response = HttpResponse()
        with override_settings(SESSION_HINT_COOKIE_DOMAIN="ledgersg.example"):
            delete_session_cookies(response, )
        assert response.cookies[SESSION_HINT_COOKIE_NAME].get("domain", "") == (
            "ledgersg.example"
        )
