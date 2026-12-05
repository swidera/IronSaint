"""Find the sun (brightest region) in an equirectangular Radiance .hdr. Usage: python -I hdr_sun.py file.hdr
Prints u, v (0..1), azimuth (deg, u*360) and elevation (deg)."""
import sys, math

def read_hdr(path):
    with open(path, "rb") as f:
        data = f.read()
    i = 0
    while True:
        j = data.index(b"\n", i)
        line = data[i:j]
        i = j + 1
        if line.startswith(b"-Y") or line.startswith(b"+Y"):
            parts = line.split()
            h, w = int(parts[1]), int(parts[3])
            break
    rows = []
    for y in range(h):
        if data[i] == 2 and data[i + 1] == 2:
            i += 4
            chans = []
            for c in range(4):
                ch = bytearray()
                while len(ch) < w:
                    n = data[i]; i += 1
                    if n > 128:
                        ch.extend(bytes([data[i]]) * (n - 128)); i += 1
                    else:
                        ch.extend(data[i:i + n]); i += n
                chans.append(ch)
            rows.append(chans)
        else:
            raise SystemExit("flat hdr not supported")
    return w, h, rows

w, h, rows = read_hdr(sys.argv[1])
best = (0, 0, 0)
for y in range(0, h // 2):
    r, g, b, e = rows[y]
    for x in range(0, w, 2):
        if e[x] == 0:
            continue
        lum = (r[x] + g[x] + b[x]) * (2.0 ** (e[x] - 136))
        if lum > best[0]:
            best = (lum, x, y)
_, x, y = best
u, v = x / w, y / h
print(f"u={u:.3f} v={v:.3f} azimuth_deg={u*360:.1f} elevation_deg={90 - v*180:.1f} peak={best[0]:.1f}")
