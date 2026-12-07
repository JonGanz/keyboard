"""Pad/hole clearance check on a .kicad_pcb, independent of KiCad.

Usage: .venv/bin/python tools/pcb_clearance_check.py build/test-footprint/pcbs/test.kicad_pcb [--svg out.svg]
Needs shapely (.venv). Checks every pad pair across all footprints:
  hole/hole, hole/copper (any layer), copper/copper (same layer, different net).
A pad's own (clearance X) overrides the limit for pairs it is in. Custom SMD pads include their gr_poly primitives.
Exit code 1 if any pair is below its limit. Optional SVG shows F.Cu, B.Cu and holes.
"""
import math
import re
import sys

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

LIMITS = {"hole/hole": 0.25, "hole/copper": 0.2, "copper/copper": 0.2}
# Reversible MX: each 3 mm pin hole overlaps its mirrored twin by 0.16 mm (figure-8 cut), standard practice.
ACCEPTED_HOLE_OVERLAP = 0.2
CORNERS = {"top_left": (-1, -1), "top_right": (1, -1), "bottom_left": (-1, 1), "bottom_right": (1, 1)}


def chamfered_rect(w, h, ratio, corners):
    c = ratio * min(w, h)
    pts = []
    for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:  # ring order on screen
        x, y = sx * w / 2, sy * h / 2
        if not any(CORNERS[n] == (sx, sy) for n in corners):
            pts.append((x, y))
            continue
        on_vertical_edge, on_horizontal_edge = (x, y - sy * c), (x - sx * c, y)
        # top-left/bottom-right are entered along a vertical edge, the others along a horizontal one
        pts += [on_vertical_edge, on_horizontal_edge] if sx * sy == 1 else [on_horizontal_edge, on_vertical_edge]
    return Polygon(pts)


def check(pads):
    findings, accepted, minimum = [], [], {k: math.inf for k in LIMITS}
    for i, a in enumerate(pads):
        for b in pads[i + 1:]:
            pairs = []
            if a["hole"] is not None and b["hole"] is not None:
                if accepted_overlap(a, b):
                    accepted.append((a, b))
                else:
                    pairs.append(("hole/hole", a["hole"], b["hole"]))
            for x, y in ((a, b), (b, a)):
                if x["hole"] is not None:
                    for layer, geom in y["copper"].items():
                        pairs.append(("hole/copper", x["hole"], geom))
            if a["net"] != b["net"] or a["net"] is None:
                for layer in set(a["copper"]) & set(b["copper"]):
                    pairs.append(("copper/copper", a["copper"][layer], b["copper"][layer]))
            for kind, ga, gb in pairs:
                gap = ga.distance(gb) if not ga.intersects(gb) else -ga.intersection(gb).area
                limit = min([LIMITS[kind]] + [p["clearance"] for p in (a, b) if p["clearance"] is not None])
                minimum[kind] = min(minimum[kind], gap)
                if gap < limit:
                    findings.append((kind, gap, a, b))
    return findings, accepted, minimum


def accepted_overlap(a, b):
    """Two circular NPTH holes in one footprint overlapping by at most ACCEPTED_HOLE_OVERLAP mm."""
    if a["fp"] != b["fp"] or a["radius"] is None or b["radius"] is None:
        return False
    depth = a["radius"] + b["radius"] - math.dist((a["x"], a["y"]), (b["x"], b["y"]))
    return 0 < depth <= ACCEPTED_HOLE_OVERLAP


def describe(p):
    return f'{p["fp"]} pad "{p["num"]}" @({p["x"]:.2f},{p["y"]:.2f}) {p["net"] or ""}'.strip()


def find(node, name):
    return [c for c in node[1:] if isinstance(c, list) and c and c[0] == name]


def first(node, name):
    found = find(node, name)
    return found[0] if found else None


def main(path, svg_path=None):
    pads = read_pads(path)
    findings, accepted, minimum = check(pads)
    print(f"{len(pads)} pads checked, {len(accepted)} accepted figure-8 hole overlaps")
    for kind, value in minimum.items():
        print(f"  min {kind}: {value:.3f} mm (limit {LIMITS[kind]})")
    for kind, gap, a, b in sorted(findings, key=lambda f: f[1]):
        print(f"  FAIL {kind} {gap:+.3f}: {describe(a)} <-> {describe(b)}")
    if svg_path:
        write_svg(pads, findings, svg_path)
    return 1 if findings else 0


def pad_shape(shape, w, h, extra):
    if shape == "circle":
        return Point(0, 0).buffer(w / 2, quad_segs=32)
    if shape == "oval":
        r = min(w, h) / 2
        half = (max(w, h) - min(w, h)) / 2
        line = LineString([(-half, 0), (half, 0)] if w >= h else [(0, -half), (0, half)])
        return line.buffer(r, quad_segs=32) if half > 0 else Point(0, 0).buffer(r, quad_segs=32)
    if shape == "custom":
        return custom_shape(w, h, extra)
    chamfer = first(extra, "chamfer")
    ratio = first(extra, "chamfer_ratio")
    if chamfer and ratio:
        return chamfered_rect(w, h, float(ratio[1]), chamfer[1:])
    return box(-w / 2, -h / 2, w / 2, h / 2)


def custom_shape(w, h, pad):
    """Custom SMD pad: anchor box plus the filled gr_poly primitives (ceoloide jumper chevrons, JST jumpers)."""
    shapes = [box(-w / 2, -h / 2, w / 2, h / 2)]
    primitives = first(pad, "primitives")
    for poly in find(primitives, "gr_poly") if primitives else []:
        pts = [(float(xy[1]), float(xy[2])) for xy in find(first(poly, "pts"), "xy")]
        shapes.append(Polygon(pts).buffer(0))
    return unary_union(shapes)


def parse(text):
    tokens = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', text)
    stack, root = [], []
    for t in tokens:
        if t == "(":
            stack.append([])
        elif t == ")":
            node = stack.pop()
            (stack[-1] if stack else root).append(node)
        else:
            stack[-1].append(t.strip('"'))
    return root


def place(geom, ox, oy, angle):
    """KiCad: positive angle is counter-clockwise on screen (y down)."""
    return affinity.translate(affinity.rotate(geom, -angle, origin=(0, 0)), ox, oy)


def read_pads(path):
    tree = parse(open(path).read())[0]
    pads = []
    for fp in find(tree, "footprint"):
        at = first(fp, "at")
        fx, fy = float(at[1]), float(at[2])
        fa = float(at[3]) if len(at) > 3 else 0.0
        ref = next((p[2] for p in find(fp, "property") if p[1] == "Reference"), fp[1])
        for pad in find(fp, "pad"):
            num, kind, shape = pad[1], pad[2], pad[3]
            pat = first(pad, "at")
            px, py = float(pat[1]), float(pat[2])
            pa = float(pat[3]) if len(pat) > 3 else 0.0
            size = first(pad, "size")
            w, h = float(size[1]), float(size[2])
            # pad offset rotates with the footprint; pad angle in file is absolute
            cx, cy = place(Point(px, py), fx, fy, fa).coords[0]
            copper_shape = place(pad_shape(shape, w, h, pad), cx, cy, pa)
            hole, radius = None, None
            drill = first(pad, "drill")
            if drill is not None:
                if drill[1] == "oval":
                    hole = place(pad_shape("oval", float(drill[2]), float(drill[3]), []), cx, cy, pa)
                else:
                    radius = float(drill[1]) / 2
                    hole = place(Point(0, 0).buffer(radius, quad_segs=32), cx, cy, pa)
            layers = first(pad, "layers")[1:]
            copper = {}
            if kind != "np_thru_hole":
                for layer in layers:
                    if layer in ("F.Cu", "B.Cu"):
                        copper[layer] = copper_shape
                    elif layer == "*.Cu":
                        copper = {"F.Cu": copper_shape, "B.Cu": copper_shape}
            net = first(pad, "net")
            override = first(pad, "clearance")  # local pad clearance, e.g. the deliberate 0.15 mm gap of the JST solder jumpers
            pads.append({"clearance": float(override[1]) if override else None, "fp": ref, "num": num, "x": cx, "y": cy, "hole": hole, "radius": radius, "copper": copper,
                         "net": net[2] if net and len(net) > 2 else None})
    return pads


def write_svg(pads, findings, path):
    geoms = [g for p in pads for g in list(p["copper"].values()) + ([p["hole"]] if p["hole"] else [])]
    minx = min(g.bounds[0] for g in geoms) - 2
    miny = min(g.bounds[1] for g in geoms) - 2
    maxx = max(g.bounds[2] for g in geoms) + 2
    maxy = max(g.bounds[3] for g in geoms) + 2

    def poly(g, fill, stroke, opacity):
        d = "M " + " L ".join(f"{x:.3f},{y:.3f}" for x, y in g.exterior.coords) + " Z"
        return f'<path d="{d}" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="0.08"/>'

    parts = []
    for p in pads:
        if "B.Cu" in p["copper"]:
            parts.append(poly(p["copper"]["B.Cu"], "#1c7ed6", "#1c7ed6", 0.45))
        if "F.Cu" in p["copper"]:
            parts.append(poly(p["copper"]["F.Cu"], "#e8590c", "#e8590c", 0.45))
    for p in pads:
        if p["hole"] is not None:
            parts.append(poly(p["hole"], "white", "#212529", 1))
    for _, _, a, b in findings:
        parts.append(f'<circle cx="{(a["x"] + b["x"]) / 2:.2f}" cy="{(a["y"] + b["y"]) / 2:.2f}" r="2" fill="none" stroke="red" stroke-width="0.3"/>')
    maxy += 6
    legend = [("#e8590c", "F.Cu pads (sockets for switches mounted on the back)"),
              ("#1c7ed6", "B.Cu pads (sockets for switches mounted on the front)"),
              ("white", "Non-plated holes (switch pins, posts, centre)")]
    for i, (color, text) in enumerate(legend):
        y = maxy - 5 + i * 1.6
        parts.append(f'<rect x="{minx + 1}" y="{y - 1}" width="1.2" height="1.2" fill="{color}" fill-opacity="0.6" stroke="#212529" stroke-width="0.05"/>')
        parts.append(f'<text x="{minx + 2.8}" y="{y}" font-size="1.1" font-family="Helvetica, Arial, sans-serif">{text}</text>')
    w, h = maxx - minx, maxy - miny
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{minx:.2f} {miny:.2f} {w:.2f} {h:.2f}" '
           f'width="{w * 20:.0f}" height="{h * 20:.0f}"><rect x="{minx}" y="{miny}" width="{w}" height="{h}" fill="white"/>'
           + "".join(parts) + "</svg>")
    with open(path, "w") as f:
        f.write(svg)


if __name__ == "__main__":
    args = sys.argv[1:]
    svg = args[args.index("--svg") + 1] if "--svg" in args else None
    sys.exit(main(args[0], svg))
