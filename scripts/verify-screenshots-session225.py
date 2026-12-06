"""Session-225 screenshot pixel verification (the P102 block, 873-880).

Asserts every capture is a real, non-blank image: decodes the PNG via
Pillow, measures the per-pixel variance, and refuses anything below the
threshold 30 (a blank or near-blank page scores ~0) — the repo's
standing convention (P86/F-13 T3, the session223-era verifier form).
"""
import sys
from pathlib import Path

from PIL import Image

OUT = Path("/home/z/my-project/ledgersg/docs/screenshots")
SESSION = "225"
SURFACES = [
    "contacts_data_subject_buttons",
    "data_subject_dialog_consent",
    "erase_confirm_iras_floor",
    "privacy_card_export",
    "viewer_masked_read",
    "dashboard",
    "banking_accounts",
    "mobile_nav_open",
]
FIRST = 873
SHOTS = [f"{FIRST + i}_{name}_session{SESSION}" for i, name in enumerate(SURFACES)]

all_ok = True
for name in SHOTS:
    f = OUT / f"{name}.png"
    if not f.exists():
        print(f"FAIL {name}: missing")
        all_ok = False
        continue
    img = Image.open(f).convert("RGB")
    px = list(img.getdata())
    n = len(px)
    if n == 0:
        print(f"FAIL {name}: empty")
        all_ok = False
        continue
    mean = sum(sum(p) for p in px) / (n * 3)
    sampled = px[::97]
    var = sum(sum((c - mean) ** 2 for c in p) for p in sampled) / (len(sampled) * 3)
    ok = var > 30
    all_ok &= ok
    print(
        f"{'OK  ' if ok else 'FAIL'} {name}: "
        f"{img.width}x{img.height} mean={mean:.1f} variance={var:.1f}"
    )

print("\nALL PIXEL-VERIFIED" if all_ok else "\nPIXEL FAILURES PRESENT")
sys.exit(0 if all_ok else 1)
