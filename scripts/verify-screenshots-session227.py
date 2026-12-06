"""Pixel-verify the P103 session-227 screenshot block (881-884).

The repo convention (the session-225 verify script's shape): every
capture must be a real non-blank render — the non-white pixel ratio
above a floor + the file sizes sane. 881 is the M-07b money shot (the
privacy card's NEW integrity digest line); 882-884 are the standing
set (the dashboard, the banking accounts, the mobile nav — the
forty-first consecutive TailwindCSS-v4 verdict surface).
"""

from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "docs" / "screenshots"

EXPECTED = {
    "881_privacy_card_digest_session227.png": 0.02,
    "882_dashboard_session227.png": 0.02,
    "883_banking_accounts_session227.png": 0.02,
    "884_mobile_nav_open_session227.png": 0.03,
}

for name, floor in EXPECTED.items():
    path = OUT / name
    assert path.exists(), f"missing capture: {name}"
    size = path.stat().st_size
    assert size > 5000, f"suspiciously small: {name} ({size}B)"
    with Image.open(path) as img:
        rgb = img.convert("RGB")
        w, h = rgb.size
        pixels = rgb.getdata()
        non_white = sum(1 for p in pixels if p != (255, 255, 255))
        ratio = non_white / (w * h)
    assert ratio >= floor, f"{name}: non-white ratio {ratio:.4f} < floor {floor}"
    print(f"OK {name}: {size//1024}KB, {w}x{h}, non-white {ratio:.3f}")

print("PIXEL VERIFY OK — 4/4 session-227 captures are real renders")
