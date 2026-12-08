"""Board geometry for the case, read from a routed .kicad_pcb (KiCad frame: x east, y SOUTH, mm).

The case model flips y (model y = -kicad y) so that north is +y; this module stays in the KiCad frame.
Part bodies come from tools/render_placement.PARTS (datasheet body sizes) centred on the ctrl_* points of
build/main/points/points.yaml (Ergogen frame, y up, hence y -> -y), the same data that sized the board outline.
"""
import os
import sys

import yaml

from shapely import affinity
from shapely.geometry import LineString, Point, box
from shapely.ops import polygonize, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import pcb_clearance_check as pcc  # noqa: E402
import render_placement as rp  # noqa: E402

DEFAULT_PCB = os.path.join(HERE, "..", "build", "route", "main-routed.kicad_pcb")
DEFAULT_POINTS = os.path.join(HERE, "..", "build", "main", "points", "points.yaml")
KEY_REF_PREFIX = "S"
T5_REF = "S31"  # thumb key shared with the encoder (decision 18)


class Board:
    """outline: polygon; keys: {ref: (x, y, angle)}; holes: {ref: (x, y, diameter)}; footprints: {ref: (x, y, angle)};
    pads: list from pcb_clearance_check.read_pads; parts: {ctrl name: body polygon}; points: {ctrl name: (x, y)}."""

    def __init__(self, outline, keys, holes, footprints, pads, parts, points):
        self.outline, self.keys, self.holes = outline, keys, holes
        self.footprints, self.pads, self.parts, self.points = footprints, pads, parts, points

    def bounds(self):
        return self.outline.bounds


def kicad_xy(ergogen_point):
    """Ergogen point (x, y up) to the KiCad frame (x, y down)."""
    return (float(ergogen_point["x"]), -float(ergogen_point["y"]))


def load(pcb_path=DEFAULT_PCB, points_path=DEFAULT_POINTS):
    for path in (pcb_path, points_path):
        if not os.path.isfile(path):
            raise SystemExit(f"missing input {path}; run the Ergogen / routing pipeline first")
    tree = pcc.parse(open(pcb_path).read())[0]
    footprints, holes, keys = {}, {}, {}
    for fp in pcc.find(tree, "footprint"):
        at = pcc.first(fp, "at")
        ref = next((p[2] for p in pcc.find(fp, "property") if p[1] == "Reference"), None)
        if at is None or ref is None:
            raise SystemExit("footprint without position or reference in the PCB")
        pos = (float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0)
        footprints[ref] = pos
        if ref.startswith("MH"):
            pad = pcc.first(fp, "pad")
            holes[ref] = (pos[0], pos[1], float(pcc.first(pad, "drill")[1]))
        elif ref[:1] == KEY_REF_PREFIX and ref[1:].isdigit():
            keys[ref] = pos
    if len(keys) != 31 or len(holes) != 7:
        raise SystemExit(f"expected 31 keys and 7 holes, found {len(keys)} and {len(holes)}")
    outline = read_outline(tree)
    points = read_points(points_path)
    parts = {}
    for name, (w, h, _face, _label) in rp.PARTS.items():
        if name in points:
            x, y = points[name]
            parts[name] = box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    pads = pcc.read_pads(pcb_path)
    # PARTS has the encoder as 13.0 x 16.1 unrotated; the real pads span 15.8 (x) x 13.5 (y), so use the pad hull
    encoder = [g for pad in pads if pad["fp"] == "RE1" for g in [*pad["copper"].values(), pad["hole"]] if g is not None]
    if encoder:
        parts["ctrl_encoder"] = unary_union(encoder).convex_hull
    return Board(outline, keys, holes, footprints, pads, parts, points)


def read_outline(tree):
    """Chain the top-level Edge.Cuts gr_line segments into one polygon."""
    lines = []
    for node in pcc.find(tree, "gr_line"):
        layer = pcc.first(node, "layer")
        if layer is None or layer[1] != "Edge.Cuts":
            continue
        start, end = pcc.first(node, "start"), pcc.first(node, "end")
        lines.append(LineString([(round(float(start[1]), 3), round(float(start[2]), 3)),
                                 (round(float(end[1]), 3), round(float(end[2]), 3))]))
    polys = list(polygonize(unary_union(lines)))
    if len(polys) != 1:
        raise SystemExit(f"outline is not one closed polygon ({len(polys)} found)")
    return polys[0]


def read_points(points_path):
    with open(points_path) as f:
        raw = yaml.safe_load(f)
    return {n: kicad_xy(p) for n, p in raw.items() if n.startswith("ctrl_")}


def rotate_square(x, y, angle, half):
    """Square of side 2*half at a KiCad footprint position (angle as in the .kicad_pcb)."""
    return affinity.translate(affinity.rotate(box(-half, -half, half, half), -angle, origin=(0, 0)), x, y)
