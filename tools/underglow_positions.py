"""Underglow proposal: where SK6812MINI-E LEDs (reversible footprint, one face) fit, and a spread-out pick.

Usage: .venv/bin/python tools/underglow_positions.py build/main/points/points.yaml build/main/pcbs/main.kicad_pcb \
           docs/img/underglow.svg [--count 6]
Needs shapely + pyyaml (.venv). Works in the Ergogen frame (y up, left half, top view). Candidate centres
(0.5 mm grid, 0 and 90 degrees) must keep the LED copper envelope (pads, vias, traces, 3.6 x 3.1 mm cutout: 10.8 x 3.8 mm) clear of every pad and
hole already on the board (both faces, 0.5 mm), the switch labels (silkscreen), the key and part keep-outs of tools/render_placement.py (switch housing,
socket bodies, diode, MX/Choc pads, part bodies) and the board edge (1.0 mm). The LiPo is ignored (wired build only, decision 25).
The pick is greedy farthest-point (maximises the smallest spacing, poses must not overlap), first pose nearest the
controller (`ctrl_mcu`); the daisy chain is nearest-neighbour from there. Prints the Ergogen points for
ergogen/config.yaml (zones ctrl_ug_N) and writes the SVG.
--count N sets the LED count (default 6); --avoid-battery keeps LEDs off the LiPo (wireless build).
"""
import math
import sys

from shapely import affinity
from shapely.geometry import Point, box
from shapely.ops import unary_union

import render_placement as rp
from pcb_clearance_check import find, first, parse, place, read_pads

ENVELOPE = (10.8, 3.8)  # LED copper envelope in the footprint frame: pads +-3.4, vias to +-4.95, traces to y +-1.9
PAD_CLEAR = 0.5
EDGE_CLEAR = 1.0
GRID = 0.5
ANGLES = (0, 90)


def candidates(free, battery):
    minx, miny, maxx, maxy = free.bounds
    found = []
    for i in range(int((maxx - minx) / GRID) + 1):
        for j in range(int((maxy - miny) / GRID) + 1):
            x, y = minx + i * GRID, miny + j * GRID
            for angle in ANGLES:
                env = envelope(x, y, angle)
                if free.contains(env) and not (battery and env.intersects(battery)):
                    found.append((x, y, angle))
    return found


def envelope(x, y, angle):
    return affinity.translate(affinity.rotate(box(-ENVELOPE[0] / 2, -ENVELOPE[1] / 2, ENVELOPE[0] / 2, ENVELOPE[1] / 2),
                                              angle, origin=(0, 0)), x, y)


def main(points_path, pcb_path, svg_path, count, avoid_battery):
    keys, parts, holes = rp.load_points(points_path)
    outline = rp.board_outline(keys, parts)
    obstacles = [rp.key_keepout(k) for k in keys.values()]
    obstacles += [rp.rect(p, *rp.PARTS[n][:2]) for n, p in parts.items() if rp.PARTS[n][2] != "battery"]
    obstacles += [h.buffer(rp.HOLE_KEEPOUT) for h in holes.values()]
    for pad in read_pads(pcb_path):
        if pad["fp"].startswith("UG"):  # earlier LED proposal on the board
            continue
        for geom in list(pad["copper"].values()) + ([pad["hole"]] if pad["hole"] else []):
            obstacles.append(affinity.scale(geom, 1, -1, origin=(0, 0)).buffer(PAD_CLEAR))  # KiCad y down -> Ergogen
    obstacles += label_boxes(pcb_path)
    free = outline.buffer(-EDGE_CLEAR).difference(unary_union(obstacles))
    battery = rp.rect(parts["ctrl_battery"], *rp.PARTS["ctrl_battery"][:2]) if avoid_battery else None
    found = candidates(free, battery)
    print(f"{len(found)} candidate poses")
    picked = pick_spread(found, parts["ctrl_mcu"], count)
    print("Paste into ergogen/config.yaml points.zones (chain order = numbering; the last LED's data out is unused):")
    for n, (x, y, a) in enumerate(picked, 1):
        data_in = "UNDERGLOW" if n == 1 else f"UG_{n - 1}"
        print(f"    ctrl_ug_{n}:\n      anchor: {{shift: [{x:.2f}, {y:.2f}], rotate: {a}}}\n"
              f"      key: {{ug_in: {data_in}, ug_out: UG_{n}}}")
    write_svg(outline, free, battery, parts, keys, picked, svg_path)
    return picked


def label_boxes(pcb_path):
    """Boxes (Ergogen frame, 0.5 mm margin) round the silkscreen texts of the switch footprints (CHOC / MX labels)."""
    boxes = []
    for fp in find(parse(open(pcb_path).read())[0], "footprint"):
        if "switch" not in fp[1]:
            continue
        at = first(fp, "at")
        fx, fy, fa = float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0
        for text in find(fp, "fp_text"):
            if text[1] != "user" or not text[2]:
                continue
            tx, ty = float(first(text, "at")[1]), float(first(text, "at")[2])
            cx, cy = place(Point(tx, ty), fx, fy, fa).coords[0]
            half = 0.45 * len(text[2]) + 0.5
            boxes.append(affinity.rotate(box(cx - half, -cy - 0.9, cx + half, -cy + 0.9), -fa, origin=(cx, -cy)))
    return boxes


def pick_spread(found, start, count):
    """Greedy farthest-point pick, first pose nearest `start` (the controller), chain = nearest neighbour from there."""
    def dist(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])

    picked = [min(found, key=lambda c: dist(c, (start["x"], start["y"])))]
    while len(picked) < count:
        taken = unary_union([envelope(*c) for c in picked])
        open_poses = [c for c in found if not envelope(*c).intersects(taken)]
        picked.append(max(open_poses, key=lambda c: min(dist(c, p) for p in picked)))
    chain = [picked.pop(0)]
    while picked:
        nxt = min(picked, key=lambda c: dist(c, chain[-1]))
        picked.remove(nxt)
        chain.append(nxt)
    return chain


def write_svg(outline, free, battery, parts, keys, picked, path):
    minx, miny, maxx, maxy = outline.bounds
    pad = 4

    def d(g):
        out = []
        for poly in getattr(g, "geoms", [g]):
            for ring in [poly.exterior, *poly.interiors]:
                out.append("M " + " L ".join(f"{x:.2f},{-y:.2f}" for x, y in ring.coords) + " Z")
        return " ".join(out)

    body = [f'<path d="{d(outline)}" fill="#f8f9fa" stroke="#212529" stroke-width="0.4"/>']
    if free.area:
        body.append(f'<path d="{d(free)}" fill="#d3f9d8" fill-opacity="0.6" stroke="none"/>')
    for k in keys.values():
        body.append(f'<path d="{d(rp.place(box(-7, -7, 7, 7), k))}" fill="white" stroke="#2b8a3e" stroke-width="0.3"/>')
        x, y, w, h = rp.DIODE
        body.append(f'<path d="{d(rp.place(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2), k))}" fill="#1c7ed6" '
                    f'fill-opacity="0.25" stroke="#1c7ed6" stroke-width="0.15"/>')
    for n, p in parts.items():
        w, h, face, _ = rp.PARTS[n]
        if face == "battery":
            continue
        body.append(f'<path d="{d(rp.rect(p, w, h))}" fill="#e8590c" fill-opacity="0.25" stroke="#e8590c" stroke-width="0.3"/>')
    if battery is not None:
        body.append(f'<path d="{d(battery)}" fill="#7048e8" fill-opacity="0.08" stroke="#7048e8" stroke-width="0.35" '
                    'stroke-dasharray="1.5,1"/>')
        bx, by = battery.centroid.x, battery.centroid.y
        body.append(f'<text x="{bx:.1f}" y="{-by:.1f}" font-size="2.6" text-anchor="middle" fill="#7048e8">'
                    'LiPo (blocks light)</text>')
    for n, (x, y, a) in enumerate(picked, 1):
        body.append(f'<path d="{d(envelope(x, y, a))}" fill="#fcc419" fill-opacity="0.55" stroke="#e67700" stroke-width="0.3"/>')
        body.append(f'<rect x="{x - 1.6:.2f}" y="{-y - 1.4:.2f}" width="3.2" height="2.8" fill="#fff9db" stroke="#e67700" '
                    f'stroke-width="0.25" transform="rotate({-a} {x:.2f} {-y:.2f})"/>')
        body.append(f'<text x="{x:.2f}" y="{-y + 0.9:.2f}" font-size="2.6" font-weight="bold" text-anchor="middle">{n}</text>')
    for (x1, y1, _), (x2, y2, _) in zip(picked, picked[1:]):
        body.append(f'<line x1="{x1:.2f}" y1="{-y1:.2f}" x2="{x2:.2f}" y2="{-y2:.2f}" stroke="#e67700" stroke-width="0.3" '
                    'stroke-dasharray="1,0.8"/>')
    body.append(f'<text x="{minx:.1f}" y="{-(maxy + 1.5):.1f}" font-size="3.4" font-weight="bold">Underglow, wired build only: '
                f'{len(picked)} x SK6812MINI-E, 5 V (left half, top view)</text>')
    legend_y = -(miny - 3)
    for i, (color, text) in enumerate([("#d3f9d8", "Free for an LED envelope (pads, vias, traces 10.8 x 3.8 mm)"),
                                       ("#fcc419", "Proposed LED envelope; inner box = LED body 3.2 x 2.8"),
                                                                              ("#fff", f"Numbers and dashed line: data chain 1 to {len(picked)} (D3); key-side face, lens down, 3.6 x 3.1 cutout")]):
        y = legend_y + i * 4
        body.append(f'<rect x="{minx:.1f}" y="{y - 2.2:.1f}" width="5" height="3" fill="{color}" fill-opacity="0.6" stroke="#495057" stroke-width="0.2"/>')
        body.append(f'<text x="{minx + 7:.1f}" y="{y:.1f}" font-size="2.6">{text}</text>')
    vb = (minx - pad, -(maxy + pad + 3), maxx - minx + 2 * pad, maxy - miny + 2 * pad + 3 + 20)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]:.2f} {vb[1]:.2f} {vb[2]:.2f} {vb[3]:.2f}" '
           f'width="{vb[2] * 10:.0f}" height="{vb[3] * 10:.0f}" font-family="Helvetica, Arial, sans-serif">'
           f'<rect x="{vb[0]:.2f}" y="{vb[1]:.2f}" width="{vb[2]:.2f}" height="{vb[3]:.2f}" fill="white"/>'
           + "".join(body) + "</svg>")
    with open(path, "w") as f:
        f.write(svg)


if __name__ == "__main__":
    args = sys.argv[1:]
    count = int(args[args.index("--count") + 1]) if "--count" in args else 6
    flags = {"--count"}
    positional = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] not in flags)]
    if len(positional) != 3:
        raise SystemExit(__doc__)
    main(*positional, count, "--avoid-battery" in args)
