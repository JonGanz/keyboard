"""Clearance check: one reversible key footprint with MX + Choc hotswap + SK6812MINI-E LED.

Usage: python3 tools/reversible_socket_check.py
Geometry: ceoloide/ergogen-footprints (front view, mm, y down; pins north = y negative).
Reversible = every part also mirrored in X onto the other face.
"""
import math

MIN_CLEAR = 0.3
LED_Y = 4.7  # Choc v1 LED window centre; MX window is at the same south position

CHOC_PIN_HOLES = [((0, -5.95), 3.0), ((5, -3.75), 3.0)]
CHOC_PADS = [((-3.275, -5.95), (2.6, 2.6)), ((8.275, -3.75), (2.6, 2.6))]
MX_PIN_HOLES = [((-3.81, -2.54), 3.0), ((2.54, -5.08), 3.0)]
MX_PADS = [((-7.085, -2.54), (2.55, 2.5)), ((5.842, -5.08), (2.55, 2.5))]
LED_CUTOUT = ((0, LED_Y), (3.6, 3.1))
LED_PADS = [((sx * 2.705, LED_Y + sy * 0.7), (1.39, 1.0)) for sx in (-1, 1) for sy in (-1, 1)]

CONFIGS = [
    # (name, choc rotation or None for no Choc, include MX, include LED)
    ("MX upright, Choc upright, LED", 0, True, True),
    ("MX upright, Choc turned 180°, LED", 180, True, True),
    ("MX upright, Choc turned 180°, no LED", 180, True, False),
    ("MX upright only, LED", None, True, True),
    ("Choc upright only, LED", 0, False, True),
]


def circle_circle_gap(a, b):
    return math.dist(a[0], b[0]) - a[1] / 2 - b[1] / 2


def circle_rect_gap(c, r):
    (cx, cy), d = c
    (rx, ry), (w, h) = r
    return math.hypot(max(abs(cx - rx) - w / 2, 0), max(abs(cy - ry) - h / 2, 0)) - d / 2


def rect_rect_gap(a, b):
    dx = abs(a[0][0] - b[0][0]) - (a[1][0] + b[1][0]) / 2
    dy = abs(a[0][1] - b[0][1]) - (a[1][1] + b[1][1]) / 2
    return math.hypot(max(dx, 0), max(dy, 0)) if dx > 0 or dy > 0 else max(dx, dy)


def check(choc_rot, mx, led):
    def rot(p):
        return (-p[0], -p[1]) if choc_rot == 180 else p

    def mirror(p):
        return (-p[0], p[1])

    choc_holes = [(rot(p), d) for p, d in CHOC_PIN_HOLES]
    choc_pads = [(rot(p), s) for p, s in CHOC_PADS]
    holes = {
        "Choc": choc_holes + [(mirror(p), d) for p, d in choc_holes],
        "MX": MX_PIN_HOLES + [(mirror(p), d) for p, d in MX_PIN_HOLES],
    }
    mx_pads = MX_PADS
    if choc_rot is None:
        holes["Choc"], choc_pads = [], []
    if not mx:
        holes["MX"], mx_pads = [], []
    faces = {
        "back": {"Choc": choc_pads, "MX": mx_pads, "LED": LED_PADS},
        "front": {"Choc": [(mirror(p), s) for p, s in choc_pads],
                  "MX": [(mirror(p), s) for p, s in mx_pads],
                  "LED": [(mirror(p), s) for p, s in LED_PADS]},
    }
    if not led:
        for face in faces.values():
            face["LED"] = []
    hits = []
    for a in holes["Choc"]:
        for b in holes["MX"]:
            hits.append(("Choc hole / MX hole", circle_circle_gap(a, b)))
    for part, hs in holes.items():
        for h in hs:
            if led:
                hits.append((f"{part} hole / LED cutout", circle_rect_gap(h, LED_CUTOUT)))
            for face, parts in faces.items():
                for other, pads in parts.items():
                    if other == part:
                        continue
                    for pad in pads:
                        hits.append((f"{part} hole / {other} pad ({face})", circle_rect_gap(h, pad)))
    for face, parts in faces.items():
        names = list(parts)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                for pa in parts[a]:
                    for pb in parts[b]:
                        hits.append((f"{a} pad / {b} pad ({face})", rect_rect_gap(pa, pb)))
    return sorted((h for h in hits if h[1] < MIN_CLEAR), key=lambda h: h[1])


def main():
    for name, choc_rot, mx, led in CONFIGS:
        hits = check(choc_rot, mx, led)
        print(f"{name}: {len(hits)} conflicts")
        for label, gap in hits:
            print(f"  {label}: {gap:+.2f} mm")


if __name__ == "__main__":
    main()
