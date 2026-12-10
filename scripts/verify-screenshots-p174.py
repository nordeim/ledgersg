"""P174 (session 357) screenshot pixel verification — the 1890-series.

The repo convention (P86/F-13 T3, the P141 decoder fix): every capture
must be a real, non-blank image (per-pixel variance above 30) AND
md5-unique across the set (the P141-era duplicate catch). The 9
surfaces are the P173 set with the invoice-form slot swapped for the
banking page (the P174 seam's own surface).
"""
import hashlib
import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"
SHOTS = [
    "1890_login_session357.png",
    "1891_dashboard_session357.png",
    "1892_reports_session357.png",
    "1893_invoices_session357.png",
    "1894_banking_session357.png",
    "1895_ledger_session357.png",
    "1896_settings_session357.png",
    "1897_mobile_nav_session357.png",
    "1898_mobile_nav_open_session357.png",
]


def decode_png(data: bytes):
    """Minimal PNG decoder for 8-bit RGB/RGBA (color types 2/6)."""
    pos = 8
    width = height = bit_depth = color_type = None
    raw = b""
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR":
            width, height, bit_depth, color_type = struct.unpack(">IIBB", chunk[:10])
        elif ctype == b"IDAT":
            raw += chunk
        pos += 12 + length
    if bit_depth != 8 or color_type not in (2, 6):
        raise ValueError(f"unsupported PNG: depth={bit_depth} color={color_type}")
    # P141: inflate BEFORE the de-filter
    raw = zlib.decompress(raw)
    bpp = 3 if color_type == 2 else 4
    stride = width * bpp
    out = bytearray()
    prev = bytearray(stride)
    p = 0
    while p < len(raw):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out += line
        prev = line
    return width, height, bpp, bytes(out)




def main() -> int:
    ok = True
    digests: dict[str, str] = {}
    for name in SHOTS:
        f = OUT / name
        if not f.exists():
            print(f"FAIL {name}: missing")
            ok = False
            continue
        data = f.read_bytes()
        w, h, bpp, px = decode_png(data)
        n = len(px) // bpp
        total = sum(px)
        mean = total / (n * bpp)
        var = sum((b - mean) ** 2 for b in px[::97]) / max(1, len(px[::97]))
        digests[name] = hashlib.md5(data).hexdigest()
        status = "OK" if var > 30 else "BLANK?"
        print(f"{status} {name}: {w}x{h} variance={var:.1f}")
        if var <= 30:
            ok = False
    if len(set(digests.values())) != len(digests):
        print("FAIL: md5 duplicates in the set")
        ok = False
    else:
        print(f"{len(digests)}/{len(SHOTS)} md5-unique")
    print("PIXEL VERIFICATION PASS" if ok else "PIXEL FAILURES PRESENT")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
