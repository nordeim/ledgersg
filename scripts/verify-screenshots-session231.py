"""Pixel-verify the P105 session-231 screenshot block (891-897).

The repo convention (the session-227 verify script's shape): every
capture must be a real non-blank render — the non-white pixel ratio
above a floor + the file sizes sane. 891-892 are the A money shots
(the DPO breach-log card's records + log form; the s26B assess dialog);
893 is the B money shot (the audit-trail card — the FIRST reader of
audit.event_log, filtered to the breach rows); 894 is the C money shot
(the sessions card's current-device marker + the other-device revoke
affordances); 895-897 are the standing set (the dashboard, the banking
accounts, the mobile nav — the FORTY-THIRD consecutive
TailwindCSS-v4 verdict surface).
"""

from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "docs" / "screenshots"

EXPECTED = {
    "891_breach_log_card_session231.png": 0.02,
    "892_breach_assess_dialog_session231.png": 0.02,
    "893_audit_log_card_session231.png": 0.02,
    "894_sessions_card_session231.png": 0.02,
    "895_dashboard_session231.png": 0.02,
    "896_banking_accounts_session231.png": 0.02,
    "897_mobile_nav_open_session231.png": 0.03,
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

print("PIXEL VERIFY OK — 7/7 session-231 captures are real renders")
