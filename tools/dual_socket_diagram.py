"""Compare MX + Choc v1/v2 hotswap socket placements for one key and draw an SVG.

Usage: python3 tools/dual_socket_diagram.py layout/keys_left.csv docs/img/dual-socket.svg
Geometry from ceoloide/ergogen-footprints switch_mx.js and switch_choc_v1_v2.js
(KiCad front view, mm, y down, switch on front, socket on back).
"""
import csv
import math
import sys

CHOC = {
    "holes": [((0, 0), 5.0), ((5.5, 0), 1.9), ((-5.5, 0), 1.9), ((0, -5.95), 3.0), ((5, -3.75), 3.0)],
    "pads": [((-3.275, -5.95), (2.6, 2.6)), ((8.275, -3.75), (2.6, 2.6))],
}
MX = {
    "holes": [((0, 0), 4.1), ((5.08, 0), 1.9), ((-5.08, 0), 1.9), ((-3.81, -2.54), 3.0), ((2.54, -5.08), 3.0)],
    "pads": [((-7.085, -2.54), (2.55, 2.5)), ((5.842, -5.08), (2.55, 2.5))],
}
CHOC_COLOR = "#1c7ed6"
MX_COLOR = "#2b8a3e"
BAD = "#e03131"
MIN_CLEAR = 0.3

OPTIONS = [
    ("B. Two-sided, MX normal", True, False),
    ("C. Two-sided, MX turned 180°", True, True),
    ("D. Same side, MX turned 180°", False, True),
]


def circle_circle_gap(a, b):
    (p, d1), (q, d2) = a, b
    return math.dist(p, q) - d1 / 2 - d2 / 2


def circle_rect_gap(c, r):
    (cx, cy), d = c
    (rx, ry), (w, h) = r
    dx = max(abs(cx - rx) - w / 2, 0)
    dy = max(abs(cy - ry) - h / 2, 0)
    return math.hypot(dx, dy) - d / 2


def collisions(mx):
    """Return (label, gap, point) for every MX/Choc element pair closer than MIN_CLEAR."""
    out = []
    for i, ch in enumerate(CHOC["holes"]):
        for j, mh in enumerate(mx["holes"]):
            if i < 3 and j < 3:
                continue  # centre hole and side posts are merged on purpose
            gap = circle_circle_gap(ch, mh)
            if gap < MIN_CLEAR:
                out.append(("hole/hole", gap, mid(ch[0], mh[0])))
        for mp in mx["pads"]:
            gap = circle_rect_gap(ch, mp)
            if gap < MIN_CLEAR:
                out.append(("Choc hole/MX pad", gap, mid(ch[0], mp[0])))
    for mh in mx["holes"]:
        for cp in CHOC["pads"]:
            gap = circle_rect_gap(mh, cp)
            if gap < MIN_CLEAR:
                out.append(("MX hole/Choc pad", gap, mid(mh[0], cp[0])))
    if not mx["front"]:
        for mp in mx["pads"]:
            for cp in CHOC["pads"]:
                dx = abs(mp[0][0] - cp[0][0]) - (mp[1][0] + cp[1][0]) / 2
                dy = abs(mp[0][1] - cp[0][1]) - (mp[1][1] + cp[1][1]) / 2
                if max(dx, dy) < MIN_CLEAR:
                    out.append(("pad/pad", max(dx, dy), mid(mp[0], cp[0])))
    return out


def draw_flip_panel(keys, ox, oy):
    s = 0.33
    xs = [k["x"] for k in keys]
    minx, maxx = min(xs), max(xs)
    miny = min(k["y"] for k in keys)
    parts = [f'<text x="{ox}" y="{oy}" font-size="4.2" font-weight="bold">A. Flipping a board mirrors its layout</text>']
    for col, (label, sub, mirror, color) in enumerate([
        ("Board L, face 1 up", "Left layout → Choc switches here", False, CHOC_COLOR),
        ("Same board L, flipped (face 2 up)", "Right layout → MX switches here", True, MX_COLOR),
    ]):
        px, py = ox + col * 72, oy + 8
        parts.append(f'<text x="{px}" y="{py}" font-size="3.2" font-weight="bold">{label}</text>')
        parts.append(f'<text x="{px}" y="{py + 4.5}" font-size="2.8" fill="{color}">{sub}</text>')
        for k in keys:
            x = (maxx - k["x"]) if mirror else (k["x"] - minx)
            rot = k["rot"] if mirror else -k["rot"]
            cx, cy = px + 4 + x * s, py + 10 + (k["y"] - miny) * s
            parts.append(
                f'<rect x="{-2.8}" y="{-2.8}" width="5.6" height="5.6" fill="none" stroke="{color}" stroke-width="0.35" '
                f'transform="translate({cx:.2f},{cy:.2f}) rotate({rot:.1f})"/>'
            )
    parts.append(f'<text x="{ox + 58}" y="{oy + 35}" font-size="7" fill="#868e96">⟲</text>')
    lines = [
        "So one design can't be reversible for both halves. Order 2 designs: L and R.",
        "Choc pair = L face 1 + R face 1.  MX pair = R face 2 (left) + L face 2 (right).",
        "Same 2 boards serve both builds. A normal (non-reversible) split needs L + R anyway.",
    ]
    for i, t in enumerate(lines):
        parts.append(f'<text x="{ox}" y="{oy + 75 + i * 5}" font-size="3">{t}</text>')
    return parts


def draw_key_panel(title, mx, hits, ox, oy):
    s = 3.2
    cx, cy = ox + 34, oy + 40
    p = [f'<text x="{ox}" y="{oy}" font-size="3.6" font-weight="bold">{title}</text>']
    p.append(f'<rect x="{cx - 9.5 * s}" y="{cy - 9.5 * s}" width="{19 * s}" height="{19 * s}" fill="#f8f9fa" stroke="#ced4da" stroke-width="0.3"/>')

    def pad(c, size, color, dashed):
        (x, y), (w, h) = c, size
        dash = ' stroke-dasharray="1,0.6"' if dashed else ""
        return (f'<rect x="{cx + (x - w / 2) * s:.2f}" y="{cy + (y - h / 2) * s:.2f}" width="{w * s:.2f}" height="{h * s:.2f}" '
                f'fill="{color}" fill-opacity="0.25" stroke="{color}" stroke-width="0.4"{dash}/>')

    def hole(c, color):
        (x, y), d = c
        return f'<circle cx="{cx + x * s:.2f}" cy="{cy + y * s:.2f}" r="{d / 2 * s:.2f}" fill="white" stroke="{color}" stroke-width="0.5"/>'

    for c in CHOC["pads"]:
        p.append(pad(*c, CHOC_COLOR, False))
    for c in mx["pads"]:
        p.append(pad(*c, MX_COLOR, mx["front"]))
    for c in CHOC["holes"]:
        p.append(hole(c, CHOC_COLOR))
    for c in mx["holes"]:
        p.append(hole(c, MX_COLOR))
    for _, _, (x, y) in hits:
        p.append(f'<circle cx="{cx + x * s:.2f}" cy="{cy + y * s:.2f}" r="5" fill="none" stroke="{BAD}" stroke-width="0.8"/>')
    verdict = f"{len(hits)} collisions" if hits else "No collisions"
    worst = min((g for _, g, _ in hits), default=None)
    p.append(f'<text x="{ox}" y="{oy + 78}" font-size="3.4" font-weight="bold" fill="{BAD if hits else MX_COLOR}">{verdict}'
             + (f" (worst overlap {-worst:.2f} mm)" if hits else "") + "</text>")
    side = "MX socket pads on front (dashed)" if mx["front"] else "MX + Choc pads both on back"
    p.append(f'<text x="{ox}" y="{oy + 83}" font-size="2.8" fill="#495057">{side}</text>')
    return p


def legend(ox, oy):
    return [
        f'<rect x="{ox}" y="{oy - 2.5}" width="4" height="3" fill="{CHOC_COLOR}" fill-opacity="0.25" stroke="{CHOC_COLOR}" stroke-width="0.4"/>',
        f'<text x="{ox + 6}" y="{oy}" font-size="3">Choc socket pad / hole</text>',
        f'<rect x="{ox + 45}" y="{oy - 2.5}" width="4" height="3" fill="{MX_COLOR}" fill-opacity="0.25" stroke="{MX_COLOR}" stroke-width="0.4"/>',
        f'<text x="{ox + 51}" y="{oy}" font-size="3">MX socket pad / hole</text>',
        f'<circle cx="{ox + 92}" cy="{oy - 1}" r="2" fill="none" stroke="{BAD}" stroke-width="0.6"/>',
        f'<text x="{ox + 96}" y="{oy}" font-size="3">collision (&lt; {MIN_CLEAR} mm clearance)</text>',
        f'<text x="{ox}" y="{oy + 5}" font-size="2.8" fill="#495057">One key, viewed from the Choc switch side. Holes go through both faces. Grey square = 19 mm key pitch.</text>',
    ]


def load_keys(csv_path):
    with open(csv_path) as f:
        return [{"x": float(r["svg_x_mm"]), "y": float(r["svg_y_mm"]), "rot": float(r["ergogen_rot_deg"])}
                for r in csv.DictReader(f)]


def main(csv_path, out_path):
    parts = draw_flip_panel(load_keys(csv_path), 8, 10)
    parts += legend(8, 108)
    for i, (title, two_sided, rot180) in enumerate(OPTIONS):
        mx = transform_mx(two_sided, rot180)
        hits = collisions(mx)
        print(f"{title}: {len(hits)} collisions", [(h[0], round(h[1], 2)) for h in hits])
        parts += draw_key_panel(title, mx, hits, 8 + i * 72, 122)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 225 212" width="1350" height="1272" '
           'font-family="Helvetica, Arial, sans-serif"><rect width="225" height="212" fill="white"/>'
           + "".join(parts) + "</svg>")
    with open(out_path, "w") as f:
        f.write(svg)


def mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def transform_mx(two_sided, rot180):
    """Two-sided: MX switch sits on the back, so seen from the front its footprint is mirrored in X."""
    def t(pt):
        x, y = pt
        if two_sided:
            x = -x
        if rot180:
            x, y = -x, -y
        return (x, y)
    return {
        "holes": [(t(p), d) for p, d in MX["holes"]],
        "pads": [(t(p), s) for p, s in MX["pads"]],
        "front": two_sided,
    }


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
