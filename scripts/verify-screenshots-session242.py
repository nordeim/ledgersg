"""Pixel-verify the P109 session-242 screenshot block (1040-1045).

The repo convention (the session-237 verify script's shape): every
capture must be a real non-blank render — the non-white pixel ratio
above a floor + the file sizes sane. 1040 is the money shot (the
reports page's F5 panel with the P109 apportionment card — the
residual pool, the 61% recovery rate, the 5.49 apportioned claim);
1041-1045 are the standing set (the trial balance, the GST F5
computed, the invoices, the dashboard, the mobile nav — the
FORTY-NINTH consecutive TailwindCSS-v4 verdict surface).
"""

from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "docs" / "screenshots"

EXPECTED = {
    "1040_f5_apportionment_card_session242.png": 0.02,
    "1041_trial_balance_session242.png": 0.02,
    "1042_gst_f5_computed_session242.png": 0.02,
    "1043_invoices_session242.png": 0.02,
    "1044_dashboard_session242.png": 0.02,
    "1045_mobile_nav_open_session242.png": 0.03,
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

print(f"[verify] all {len(EXPECTED)} P109 captures pixel-verified")
