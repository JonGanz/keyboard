"""Decision image for mounting hole 6: zoom on the C3/C4 neighbourhood with the current and candidate positions.

Usage: .venv/bin/python tools/render_hole_options.py build/main/points/points.yaml docs/img/hole-6-options.svg
Needs shapely + pyyaml (.venv). Uses the keep-outs of render_placement.py (switch body, sockets, MX/Choc pads on
both faces, diodes, parts). For each position it prints the move from the current hole and the distance beyond the
2 mm screw-head keep-out (negative = inside it), and the copper-to-hole gap (KiCad hole clearance: 0.25 mm).
"""
import os
import sys

from shapely import affinity
from shapely.geometry import Point, box
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_placement as rp  # noqa: E402

HOLE = "ctrl_hole_6"
VIEW = (34.0, 24.0, 78.0, 54.0)  # minx, miny, maxx, maxy (Ergogen frame)
SHOW_KEYS = ("matrix_c3_", "matrix_c4_")
HOLE_RADIUS = 1.1
# name, position, colour, note
CANDIDATES = [
    ("current", (48.0, 38.7), "#c92a2a", "approved, fails"),
    ("A", (49.0, 36.2), "#2b8a3e", "full 2 mm head keep-out"),
    ("B", (49.0, 37.2), "#e67700", "needs head radius 1.5 mm max (3 mm head)"),
]


def copper(keys):
    return unary_union([rp.place(unary_union(rp.pad_shapes()), k) for k in keys.values()])


def main(points_path, svg_path):
    keys, parts, _ = rp.load_points(points_path)
    keepout = unary_union([rp.key_keepout(k) for k in keys.values()]
                          + [rp.rect(p, *rp.PARTS[n][:2]) for n, p in parts.items() if rp.PARTS[n][2] != "battery"])
    pads = copper(keys)
    old = Point(CANDIDATES[0][1])
    rows = []
    for name, (x, y), color, note in CANDIDATES:
        p = Point(x, y)
        row = (name, p.distance(old), keepout.distance(p) - rp.HOLE_KEEPOUT, pads.distance(p) - HOLE_RADIUS)
        rows.append(row)
        print(f"{name:8s} ({x:.2f}, {y:.2f}) move {row[1]:.2f} mm, {row[2]:+.2f} mm beyond 2 mm keep-out, "
              f"copper gap {row[3]:+.2f} mm (hole edge to pad)")

    minx, miny, maxx, maxy = VIEW
    sc = 24

    def d(g):
        out = []
        for poly in getattr(g, "geoms", [g]):
            for ring in [poly.exterior, *poly.interiors]:
                out.append("M " + " L ".join(f"{px:.2f},{-py:.2f}" for px, py in ring.coords) + " Z")
        return " ".join(out)

    svg = ['<g clip-path="url(#view)">']
    svg.append(f'<path d="{d(rp.board_outline(keys, parts))}" fill="#f8f9fa" stroke="#212529" stroke-width="0.2"/>')
    for n, k in keys.items():
        if not n.startswith(SHOW_KEYS):
            continue
        cell = rp.place(box(-rp.U / 2, -rp.U / 2, rp.U / 2, rp.U / 2), k)
        svg.append(f'<path d="{d(cell)}" fill="none" stroke="#adb5bd" stroke-width="0.1" stroke-dasharray="1,1"/>')
        sw = rp.place(box(-rp.SWITCH / 2, -rp.SWITCH / 2, rp.SWITCH / 2, rp.SWITCH / 2), k)
        svg.append(f'<path d="{d(sw)}" fill="white" stroke="#2b8a3e" stroke-width="0.2"/>')
        svg.append(f'<path d="{d(rp.place(unary_union(rp.pad_shapes()), k))}" fill="#c92a2a" fill-opacity="0.45" '
                   f'stroke="#c92a2a" stroke-width="0.1"/>')
        x, y, w, h = rp.DIODE
        svg.append(f'<path d="{d(rp.place(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), k))}" fill="#1c7ed6" '
                   f'fill-opacity="0.25" stroke="#1c7ed6" stroke-width="0.1"/>')
        svg.append(f'<text x="{k["x"]:.2f}" y="{-k["y"]:.2f}" font-size="1.6" text-anchor="middle" fill="#868e96">'
                   f'{n.replace("matrix_", "")}</text>')
    for (name, (x, y), color, note), row in zip(CANDIDATES, rows):
        svg.append(f'<circle cx="{x}" cy="{-y}" r="{rp.HOLE_KEEPOUT}" fill="none" stroke="{color}" stroke-width="0.15" '
                   f'stroke-dasharray="0.6,0.4"/>')
        svg.append(f'<circle cx="{x}" cy="{-y}" r="{HOLE_RADIUS}" fill="white" stroke="{color}" stroke-width="0.3"/>')
        svg.append(f'<text x="{x + 2.3}" y="{-y + 0.5}" font-size="1.15" fill="{color}" font-weight="bold">{name}</text>')
    svg.append("</g>")
    legend = [(f"{n} ({x:.1f}, {y:.1f}): move {r[1]:.2f}, keep-out {r[2]:+.2f}, pad gap {r[3]:+.2f} mm", note)
              for (n, (x, y), c, note), r in zip(CANDIDATES, rows)]
    for i, ((text, note), (_, _, color, _)) in enumerate(zip(legend, CANDIDATES)):
        y = -miny + 2.4 + 4.2 * i
        svg.append(f'<text x="{minx + 1}" y="{y:.2f}" font-size="1.3" fill="{color}">{text}</text>')
        svg.append(f'<text x="{minx + 1}" y="{y + 1.8:.2f}" font-size="1.15" fill="{color}">{note}</text>')
    svg.append(f'<text x="{minx + 1}" y="{-maxy + 2.2}" font-size="1.5" font-weight="bold">Hole 6 options (red = pads, '
               f'blue = diode, dashed = head keep-out)</text>')
    w, h = maxx - minx, maxy - miny
    vb = f"{minx} {-maxy} {w} {h + 14}"
    with open(svg_path, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w * sc:.0f}" height="{(h + 14) * sc:.0f}" '
                f'font-family="Helvetica, Arial, sans-serif"><clipPath id="view"><rect x="{minx}" y="{-maxy}" width="{w}" height="{h}"/></clipPath><rect x="{minx}" y="{-maxy}" width="{w}" height="{h + 14}" '
                f'fill="white"/>{"".join(svg)}</svg>')


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
