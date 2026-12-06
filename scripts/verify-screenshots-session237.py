"""Pixel-verify the P108 session-237 screenshot block (983-989).

The repo convention (the session-235 verify script's shape): every
capture must be a real non-blank render — the non-white pixel ratio
above a floor + the file sizes sane. 983 is the money shot (the
reports page's F5 panel with the P108 statutory notes — the
apportionment warning banner + the de-minimis note); 984 is the
deposit-funded invoice's Tax Point line (the earlier-of move's read
surface); 985-989 are the standing set (the trial balance, the GST F5
computed, the invoices, the dashboard, the mobile nav — the
FORTY-SIXTH consecutive TailwindCSS-v4 verdict surface).
"""

from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "docs" / "screenshots"

EXPECTED = {
    "983_f5_statutory_notes_session237.png": 0.02,
    "984_invoice_tax_point_session237.png": 0.02,
    "985_trial_balance_session237.png": 0.02,
    "986_gst_f5_computed_session237.png": 0.02,
    "987_invoices_session237.png": 0.02,
    "988_dashboard_session237.png": 0.02,
    "989_mobile_nav_open_session237.png": 0.03,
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

print(f"[verify] all {len(EXPECTED)} P108 captures pixel-verified")
