"""Pixel-verify the P107 session-235 screenshot block (976-982).

The repo convention (the session-231 verify script's shape): every
capture must be a real non-blank render — the non-white pixel ratio
above a floor + the file sizes sane. 976 is the money shot (the
Data-breach log card with the three P107 s26D clock chips — the OVERDUE
alert, the running window, the NOTIFIED green); 977-982 are the
standing set (the trial balance, the GST F5 computed, the invoices, the
dashboard, the banking accounts, the mobile nav — the FORTY-FIFTH
consecutive TailwindCSS-v4 verdict surface).
"""

from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "docs" / "screenshots"

EXPECTED = {
    "976_breach_clock_chips_session235.png": 0.02,
    "977_trial_balance_session235.png": 0.02,
    "978_gst_f5_computed_session235.png": 0.02,
    "979_invoices_session235.png": 0.02,
    "980_dashboard_session235.png": 0.02,
    "981_banking_accounts_session235.png": 0.02,
    "982_mobile_nav_open_session235.png": 0.03,
}

for name, floor in EXPECTED.items():
    path = OUT / name
    assert path.exists(), f"missing capture: {name}"
    size = path.stat().st_size
    assert size > 5000, f"suspiciously small: {name} ({size}B)"
    with Image.open(path) as img:
        rgb = img.convert("RGB")
        small = rgb.resize((160, 100))
        pixels = list(small.getdata())
        total = len(pixels)
        non_white = sum(1 for p in pixels if p != (255, 255, 255))
        ratio = non_white / total
        assert ratio > floor, f"{name}: non-white ratio {ratio:.3f} <= floor {floor}"
    print(f"[verify] {name}: {size / 1024:.1f}KB, non-white {ratio:.1%}")

print(f"[verify] all {len(EXPECTED)} P107 captures pixel-verified")
