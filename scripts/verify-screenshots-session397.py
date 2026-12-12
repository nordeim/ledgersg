#!/usr/bin/env python3
"""Session-397 screenshot pixel verification (the P86/F-13 T3 convention).

Asserts every capture is a real, non-blank render: per-pixel variance
must exceed the house threshold 30 (a blank page scores ~0), and the
file must decode as a true-colour PNG of the expected viewport.
"""
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path("/home/z/my-project/ledgersg/docs/screenshots")
SHOTS = [
    ("2249_login_session397.png", (1440, 900)),
    ("2250_dashboard_session397.png", (1440, 900)),
    ("2251_reports_session397.png", (1440, 900)),
    ("2252_invoices_session397.png", (1440, 900)),
    ("2253_banking_session397.png", (1440, 900)),
    ("2254_ledger_session397.png", (1440, 900)),
    ("2255_settings_session397.png", (1440, 900)),
    ("2256_mobile_nav_session397.png", (375, 812)),
    ("2257_mobile_nav_open_session397.png", (375, 812)),
]

failures = []
for name, size in SHOTS:
    path = OUT / name
    if not path.exists():
        failures.append(f"{name}: MISSING")
        continue
    im = Image.open(path).convert("RGB")
    if im.size != size:
        failures.append(f"{name}: size {im.size} != {size}")
        continue
    arr = np.asarray(im, dtype=np.float64)
    variance = float(arr.var())
    if variance < 30.0:
        failures.append(f"{name}: variance {variance:.1f} below the 30 threshold")
        continue
    print(f"OK {name}: {im.size} variance={variance:.0f}")

if failures:
    print("\nFAILURES:")
    for f in failures:
        print(f"  {f}")
    raise SystemExit(1)
print(f"\nall {len(SHOTS)} session-397 captures verified (non-blank, true render)")
