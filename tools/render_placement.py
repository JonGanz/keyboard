"""Phase 3 proposal: board outline, part placement and mounting holes, drawn over the key layout.

Usage: .venv/bin/python tools/render_placement.py build/main/points/points.yaml docs/img/placement.svg
Needs shapely + pyyaml (.venv). Part positions come from the ctrl_* points in ergogen/config.yaml;
part sizes are datasheet body sizes (PARTS). Keep-outs per key come from the universal footprint
(switch housing, socket courtyards and MX/Choc pad copper on both faces) plus a through-hole diode in the gap north of the switch.
Mounting holes: the ctrl_hole_* points if present (checked: each clear of every keep-out by HOLE_KEEPOUT and
HOLE_EDGE from the edge; exit code 1 if not), else a greedy search for HOLE_COUNT spots spread as far apart
as possible. Prints outline size and hole positions.
"""
import math
import sys

import yaml
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

U = 19.05
EDGE = 1.0  # outline beyond key cells: Choc pads reach 0.05 mm past the cell
ROUND = 2.0
SWITCH = 14.0
HOLE_COUNT = 7
HOLE_KEEPOUT = 2.0  # M2 screw head / standoff radius
HOLE_EDGE = 3.0  # hole centre to board edge
HOLE_GRID = 0.5

# Back-face socket courtyards in the footprint frame (KiCad y down), from switch_mx_choc_reversible.js
MX_SOCKET = [(-6, -4.8), (-4, -6.8), (4.8, -6.8), (4.8, -2.8), (-0.3, -2.8), (-2.3, -0.8), (-6, -0.8)]
CHOC_SOCKET_TURNED = [(-x, -y) for x, y in [
    (7.752, -2.402), (7.752, -1.248), (3.55, -1.248), (2.6, -2.1), (1.159, -3.448), (-1.523, -3.448),
    (-2.452, -4.377), (-2.452, -7.523), (-1.523, -8.452), (1.278, -8.452), (2.652, -7.548),
    (3.692, -6.252), (6.492, -6.252), (7.452, -5.292)]]
# Power switch SK12D07VG4 in its footprint frame (Ergogen y up, lever north): pins and frame legs on the y = 0 line,
# 2.2 mm behind the body front face (power_switch_sk12d07.js); body is therefore centred on that line.
# Hotswap pad copper in the footprint frame (KiCad y down) on one face; the other face is the mirror in X.
# Choc pads (turned 180°) reach 9.575 mm from the key centre, past the 19.05 mm cell. Sizes from the footprint.
MX_PADS = [((-7.085, -2.54), (2.55, 2.5)), ((5.842, -5.08), (2.55, 2.5))]
CHOC_PADS_TURNED = [((3.275, 5.95), (2.6, 2.6)), ((-8.275, 3.75), (2.6, 2.6))]
POWER_PINS = [(-2.0, 0.0), (0.0, 0.0), (2.0, 0.0)]
POWER_LEGS = [(-4.15, 0.0), (4.15, 0.0)]
DIODE = (0.0, 8.7, 10.0, 2.4)  # x, y (Ergogen, north of the switch), w, h incl. pads at 7.62 mm pitch

# name: (w, h, face, label); face "top" or "bottom"
PARTS = {
    "ctrl_mcu": (18.0, 33.3, "top", "nice!nano / Pro Micro"),
    "ctrl_trrs": (6.0, 12.1, "top", "TRRS PJ-320A"),
    "ctrl_ptc": (5.7, 3.0, "top", "PTC fuse"),
    "ctrl_res_serial": (2.5, 2.5, "top", "220 Ω"),
    "ctrl_reset": (3.5, 6.0, "top", "Reset"),
    "ctrl_power": (8.7, 4.4, "top", "Power SK12D07VG4"),
    "ctrl_led": (3.2, 3.2, "top", "RGB LED"),
    "ctrl_led_res": (7.6, 3.4, "top", "3 × R"),
    "ctrl_encoder": (13.0, 16.1, "top", "Encoder (opt.)"),
    "ctrl_strip_header": (2.54, 7.62, "top", "UG strip header"),
    "ctrl_jst": (8.0, 6.0, "bottom", "JST-PH"),
    "ctrl_jumper": (3.0, 2.0, "bottom", "BAT jumper"),
    "ctrl_battery": (59.0, 37.0, "battery", "LiPo 303759 (under PCB)"),
}
SIDE_LABELS = {"ctrl_trrs", "ctrl_ptc", "ctrl_res_serial", "ctrl_reset", "ctrl_power"}
ABOVE_LABELS = {"ctrl_led", "ctrl_led_res"}
COLORS = {"top": "#e8590c", "bottom": "#1c7ed6", "battery": "#7048e8"}


def board_outline(keys, parts):
    cells = [rect(k, U, U) for k in keys.values()]
    on_board = [rect(p, *PARTS[n][:2]) for n, p in parts.items() if PARTS[n][2] != "battery"]
    shape = unary_union(cells + on_board).buffer(EDGE, join_style="mitre")
    closed = shape.buffer(4, join_style="mitre").buffer(-4, join_style="mitre")  # fill notches
    return closed.buffer(-ROUND).buffer(ROUND)


def check_holes(outline, keepout, holes):
    """Pinned holes: (name, clearance to keep-outs, distance to edge) per hole, and whether all pass."""
    results = [(name, keepout.distance(h) - HOLE_KEEPOUT, outline.exterior.distance(h)) for name, h in holes.items()]
    ok = all(clear >= 0 and edge >= HOLE_EDGE and outline.contains(holes[name]) for name, clear, edge in results)
    return results, ok


def choose_holes(outline, keepout):
    allowed = outline.buffer(-HOLE_EDGE).difference(keepout.buffer(HOLE_KEEPOUT))
    minx, miny, maxx, maxy = allowed.bounds
    candidates = [Point(minx + i * HOLE_GRID, miny + j * HOLE_GRID)
                  for i in range(int((maxx - minx) / HOLE_GRID) + 1)
                  for j in range(int((maxy - miny) / HOLE_GRID) + 1)]
    candidates = [c for c in candidates if allowed.contains(c)]
    if not candidates:
        return []
    holes = []
    hull = outline.convex_hull.exterior
    first = min(candidates, key=lambda c: hull.distance(c))  # start near the outer edge
    holes.append(first)
    while len(holes) < HOLE_COUNT:
        best = max(candidates, key=lambda c: min(c.distance(h) for h in holes) - 0.3 * hull.distance(c))
        if min(best.distance(h) for h in holes) < 15:
            break
        holes.append(best)
    return holes


def key_keepout(k):
    """Union over both faces: switch housing, MX + Choc socket bodies (and mirror), THT diode."""
    shapes = [box(-SWITCH / 2, -SWITCH / 2, SWITCH / 2, SWITCH / 2)]
    for socket in (MX_SOCKET, CHOC_SOCKET_TURNED):
        ergogen = Polygon([(x, -y) for x, y in socket])  # KiCad y down -> Ergogen y up
        shapes += [ergogen, affinity.scale(ergogen, -1, 1, origin=(0, 0))]
    x, y, w, h = DIODE
    shapes.append(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2))
    shapes += pad_shapes()
    return place(unary_union(shapes), k)


def pad_shapes():
    """MX and Choc hotswap pads of both faces in the key frame (Ergogen y up)."""
    shapes = []
    for (x, y), (w, h) in MX_PADS + CHOC_PADS_TURNED:
        for sx in (1, -1):
            shapes.append(box(sx * x - w / 2, -y - h / 2, sx * x + w / 2, -y + h / 2))
    return shapes


def load_points(path):
    with open(path) as f:
        raw = yaml.safe_load(f)
    points = {n: {"x": float(p["x"]), "y": float(p["y"]), "r": float(p["r"])} for n, p in raw.items()}
    keys = {n: p for n, p in points.items() if not n.startswith("ctrl_")}
    holes = {n: Point(p["x"], p["y"]) for n, p in points.items() if n.startswith("ctrl_hole_")}
    parts = {n: p for n, p in points.items() if n.startswith("ctrl_") and n not in holes and not n.startswith("ctrl_ug_")}  # underglow LEDs sit on the back, between keys
    unknown = set(parts) - set(PARTS)
    if unknown:
        raise SystemExit(f"no size for parts: {', '.join(sorted(unknown))}")
    return keys, parts, holes


def main(points_path, svg_path):
    keys, parts, pinned = load_points(points_path)
    outline = board_outline(keys, parts)
    keepout = unary_union([key_keepout(k) for k in keys.values()]
                          + [rect(p, *PARTS[n][:2]) for n, p in parts.items() if PARTS[n][2] != "battery"])
    ok = True
    if pinned:
        results, ok = check_holes(outline, keepout, pinned)
        for name, clear, edge in results:
            print(f"  {name}: {clear:+.2f} mm beyond keep-out, {edge:.2f} mm to edge")
        holes = list(pinned.values())
    else:
        holes = choose_holes(outline, keepout)
    minx, miny, maxx, maxy = outline.bounds
    battery = rect(parts["ctrl_battery"], *PARTS["ctrl_battery"][:2])
    print(f"Outline {maxx - minx:.1f} x {maxy - miny:.1f} mm, area {outline.area / 100:.0f} cm2")
    print(f"Battery inside outline: {outline.buffer(-0.5).contains(battery)}")
    print(f"{len(holes)} holes: " + ", ".join(f"({h.x:.1f}, {h.y:.1f})" for h in holes))
    write_svg(keys, parts, outline, holes, svg_path)
    return 0 if ok else 1


def place(geom, p):
    return affinity.translate(affinity.rotate(geom, p["r"], origin=(0, 0)), p["x"], p["y"])


def rect(p, w, h):
    return place(box(-w / 2, -h / 2, w / 2, h / 2), p)


def write_svg(keys, parts, outline, holes, path):
    minx, miny, maxx, maxy = outline.bounds
    pad = 6
    legend_h = 30
    side = 22  # room for side labels
    vb = (minx - pad, -(maxy + pad + 8), maxx - minx + 2 * pad + side, maxy - miny + 2 * pad + 8 + legend_h)

    def d(g):
        out = []
        for poly in getattr(g, "geoms", [g]):
            for ring in [poly.exterior, *poly.interiors]:
                out.append("M " + " L ".join(f"{x:.2f},{-y:.2f}" for x, y in ring.coords) + " Z")
        return " ".join(out)

    parts_svg = [f'<path d="{d(outline)}" fill="#f8f9fa" stroke="#212529" stroke-width="0.4"/>']
    for k in keys.values():
        x, y, w, h = DIODE
        parts_svg.append(f'<path d="{d(place(box(-SWITCH / 2, -SWITCH / 2, SWITCH / 2, SWITCH / 2), k))}" '
                         f'fill="white" stroke="#2b8a3e" stroke-width="0.3"/>')
        parts_svg.append(f'<path d="{d(place(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), k))}" '
                         f'fill="#1c7ed6" fill-opacity="0.25" stroke="#1c7ed6" stroke-width="0.15"/>')
    for name, p in parts.items():
        w, h, face, label = PARTS[name]
        color = COLORS[face]
        dash = ' stroke-dasharray="1.5,1"' if face != "top" else ""
        opacity = 0.08 if face == "battery" else 0.3
        parts_svg.append(f'<path d="{d(rect(p, w, h))}" fill="{color}" fill-opacity="{opacity}" stroke="{color}" '
                         f'stroke-width="0.35"{dash}/>')
        size = 2.4 if face == "battery" else 1.5
        dy = -12 if name == "ctrl_battery" else 0
        if name == "ctrl_mcu":
            dy = 12
        x, anchor = p["x"], "middle"
        if name in SIDE_LABELS:  # small parts: label beside the board edge
            x, anchor = maxx + 1.5, "start"
        elif name in ABOVE_LABELS:
            dy = PARTS[name][1] / 2 + 2.6
        parts_svg.append(f'<text x="{x:.2f}" y="{-(p["y"] + dy) + size / 3:.2f}" font-size="{size}" '
                         f'text-anchor="{anchor}" fill="{color}">{label}</text>')
    for x, y in POWER_PINS + POWER_LEGS:
        c = place(Point(x, y), parts["ctrl_power"])
        r = 0.45 if (x, y) in POWER_PINS else 0.4
        parts_svg.append(f'<circle cx="{c.x:.2f}" cy="{-c.y:.2f}" r="{r}" fill="white" stroke="#e8590c" stroke-width="0.2"/>')
    usb = parts["ctrl_mcu"]
    parts_svg.append(f'<text x="{usb["x"]:.2f}" y="{-(usb["y"] + 18.6):.2f}" font-size="1.6" text-anchor="middle">'
                     'USB ↑</text>')
    trrs = parts["ctrl_trrs"]
    parts_svg.append(f'<text x="{trrs["x"]:.2f}" y="{-(trrs["y"] + 7.2):.2f}" font-size="1.6" text-anchor="middle">'
                     'cable ↑</text>')
    for h in holes:
        parts_svg.append(f'<circle cx="{h.x:.2f}" cy="{-h.y:.2f}" r="1.1" fill="white" stroke="#c92a2a" stroke-width="0.4"/>')
        parts_svg.append(f'<circle cx="{h.x:.2f}" cy="{-h.y:.2f}" r="{HOLE_KEEPOUT}" fill="none" stroke="#c92a2a" '
                         'stroke-width="0.15" stroke-dasharray="0.6,0.4"/>')
    title_y = -(maxy + pad + 2)
    parts_svg.append(f'<text x="{minx:.2f}" y="{title_y:.2f}" font-size="3.4" font-weight="bold">Phase 3 proposal: '
                     f'outline {maxx - minx:.0f} × {maxy - miny:.0f} mm, parts, mounting holes (left half, top view)</text>')
    legend = [("#2b8a3e", "", "Switch 14 × 14"),
              ("#1c7ed6", "", "Through-hole diode (back face), north of each switch"),
              ("#e8590c", "", "Top face part (body size)"),
              ("#1c7ed6", ' stroke-dasharray="1.5,1"', "Back face part"),
              ("#7048e8", ' stroke-dasharray="1.5,1"', "LiPo 303759, 59 × 37 × 3 mm, in the case floor"),
              ("#c92a2a", "", f"M2 mounting hole, {HOLE_KEEPOUT} mm keep-out (dashed)")]
    ly = -(miny - pad) + 4
    for i, (color, dash, text) in enumerate(legend):
        y = ly + i * 4
        parts_svg.append(f'<rect x="{minx:.2f}" y="{y - 2.2:.2f}" width="5" height="3" fill="none" stroke="{color}" '
                         f'stroke-width="0.4"{dash}/>')
        parts_svg.append(f'<text x="{minx + 7:.2f}" y="{y:.2f}" font-size="2.6">{text}</text>')
    scale = 10
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]:.2f} {vb[1]:.2f} {vb[2]:.2f} {vb[3]:.2f}" '
           f'width="{vb[2] * scale:.0f}" height="{vb[3] * scale:.0f}" font-family="Helvetica, Arial, sans-serif">'
           f'<rect x="{vb[0]:.2f}" y="{vb[1]:.2f}" width="{vb[2]:.2f}" height="{vb[3]:.2f}" fill="white"/>'
           + "".join(parts_svg) + "</svg>")
    with open(path, "w") as f:
        f.write(svg)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
