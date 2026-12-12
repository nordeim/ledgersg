"""P200 — the CORS knob binds under development settings.

The owner's independent z-sandbox mirror verification
(``docs/z-dev-sandbox_containers_start_log_3.md``) probed the public
tunnel LIVE and recorded the residual: "attacker origin still reflected
with credentials — dev CORS_ALLOW_ALL_ORIGINS overrides the env knob
(the knob only binds under production settings)".

The P200 contract: ``config/settings/development.py`` answers
``CORS_ALLOW_ALL_ORIGINS = not config("CORS_ALLOWED_ORIGINS",
default="")`` — the operator's explicit knob (env var or the ``.env``
line the ``.env.example`` itself documents) turns the allow-all OFF and
the explicit list binds; an unset knob keeps the DX allow-all default.
"""

from __future__ import annotations

import importlib
import os
from unittest import mock

from django.test import TestCase


class TestCorsKnobBindingP200(TestCase):
    """The knob-set row (in-process reload) + the unset row (clean CWD)."""

    def test_explicit_env_knob_disables_allow_all_and_binds(self) -> None:
        """CORS_ALLOWED_ORIGINS in the environment → allow-all OFF, the
        origin binds under the DEVELOPMENT settings (the mirror's
        attacker-origin probe closes)."""
        with mock.patch.dict(
            os.environ,
            {"CORS_ALLOWED_ORIGINS": "https://ledgersg.jesspete.shop"},
        ):
            base = importlib.import_module("config.settings.base")
            importlib.reload(base)
            dev = importlib.import_module("config.settings.development")
            importlib.reload(dev)
            try:
                self.assertFalse(dev.CORS_ALLOW_ALL_ORIGINS)
                self.assertIn(
                    "https://ledgersg.jesspete.shop",
                    dev.CORS_ALLOWED_ORIGINS,
                )
                # credentials ride the standing base contract
                self.assertTrue(dev.CORS_ALLOW_CREDENTIALS)
            finally:
                # restore the module state for the rest of the suite
                importlib.reload(base)
                importlib.reload(dev)

    def test_unset_knob_keeps_the_dx_allow_all_default(self) -> None:
        """The knob UNSET (no env var, no .env line) keeps the allow-all
        DX default. The .env always rides next to the settings module
        (decouple's caller-path search finds it by design — the §6
        convention), so "unset" is simulated at the config boundary: the
        knob read answers its default."""
        with mock.patch(
            "decouple.config",
            side_effect=lambda key, default="", **_kw: default,
        ):
            dev = importlib.reload(
                importlib.import_module("config.settings.development")
            )
            try:
                self.assertTrue(dev.CORS_ALLOW_ALL_ORIGINS)
            finally:
                importlib.reload(dev)
