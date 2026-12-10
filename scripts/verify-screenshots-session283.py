#!/usr/bin/env python3
"""Session-283 (P136) screenshot pixel verification — the convention
from the prior sessions: each capture must be non-empty AND carry a
non-white/non-blank pixel density (a blank or single-colour capture
fails the byte-size check only at the extreme; the density check
catches the near-blank class)."""

from pathlib import Path

try:
    from PIL import Image
except ImportError:
    raise SystemExit(
        "PIL unavailable — install pillow into the probe env"
    ) from None

OUT = Path("/home/z/my-project/ledgersg/docs/screenshots")
NAMES = [
    "1336_settings_mfa_card_session283.png",
    "1337_mfa_enrollment_step_session283.png",
    "1338_invoices_canonical_set_session283.png",
    "1339_gst_f5_computed_session283.png",
    "1340_trial_balance_session283.png",
    "1341_dashboard_canonical_mirror_session283.png",
    "1342_banking_accounts_canonical_session283.png",
    "1343_mobile_nav_open_session283.png",
]

for name in NAMES:
    p = OUT / name
    assert p.exists(), f"missing capture: {name}"
    img = Image.open(p).convert("L")
    px = list(img.getdata())
    total = len(px)
    # the dark-theme surfaces (the carbon/void palette) render
    # near-fully non-white; the meaningful checks: a blank WHITE
    # capture ~ 0% and a uniform single-colour blank carries almost
    # no distinct gray levels. A rendered UI surface has both.
    nonwhite = sum(1 for v in px if v < 235)
    ratio = nonwhite / total
    levels = len(set(px))
    print(f"{name}: {total}px, non-white {ratio:.2%}, {levels} gray levels")
    assert ratio > 0.30, f"blank/white capture: {name} ({ratio:.2%})"
    assert levels > 20, f"uniform (blank) capture: {name} ({levels} levels)"

print("all 8 captures pixel-verified (non-blank, non-uniform, rendered)")
