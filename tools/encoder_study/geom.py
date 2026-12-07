"""Shared geometry: universal switch footprint, stock EC11, placed in the Ergogen frame (y up)."""
import math
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
import render_placement as rp  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

POINTS = str(__import__("pathlib").Path(__file__).resolve().parents[2] / "build/main/points/points.yaml")
T5 = "thumb_fan_top_t5_thumb"
HOLES = [(118.0, -25.3), (-7.0, 47.7), (87.0, 68.2), (40.5, -9.8), (124.5, 39.2), (48.0, 38.7), (-7.0, 9.2)]
LIM = {"hole/hole": 0.25, "hole/copper": 0.2, "copper/copper": 0.2}
CAPS = {"choc": (17.5, 16.5), "mx": (18.0, 18.0)}
EC11_BODY = 12.0


def circ(x, y, d):
    return Point(x, y).buffer(d / 2, 32)


def flip(g):
    """KiCad footprint frame (y down) -> Ergogen key frame (y up)."""
    return affinity.scale(g, 1, -1, origin=(0, 0))


def gap(a, b):
    return a.distance(b) if not a.intersects(b) else -math.sqrt(a.intersection(b).area)


def oval(x, y, w, h):
    r = min(w, h) / 2
    if abs(w - h) < 1e-9:
        return circ(x, y, w)
    return box(x - w / 2 + r, y - h / 2 + r, x + w / 2 - r, y + h / 2 - r).buffer(r, 32)


def rect(x, y, w, h):
    return box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def switch_footprint():
    """Universal reversible footprint (defaults), KiCad frame. Returns (holes, copper both faces)."""
    slot_c, slot_len = (5.08 + 5.5) / 2, 5.5 - 5.08 + 1.9
    holes = [circ(0, 0, 4.1), oval(slot_c, 0, slot_len, 1.9), oval(-slot_c, 0, slot_len, 1.9)]
    for x, y in [(-3.81, -2.54), (2.54, -5.08), (3.81, -2.54), (-2.54, -5.08), (0, 5.95), (-5, 3.75), (5, 3.75)]:
        holes.append(circ(x, y, 3))
    pads = [rect(-7.085, -2.54, 2.55, 2.5), rect(5.842, -5.08, 2.55, 2.5), rect(3.275, 5.95, 2.6, 2.6),
            rect(-8.275, 3.75, 2.6, 2.6)]
    pads += [affinity.scale(p, -1, 1, origin=(0, 0)) for p in pads]  # front face = mirror
    return flip(unary_union(holes)), flip(unary_union(pads))


def ec11():
    """Stock EC11 per ceoloide footprint defaults (pins 7.5 / switch -7, plated tabs at +-5.6), KiCad frame."""
    holes, pads = [], []
    for x in (2.5, 0, -2.5):
        holes.append(oval(x, 7.5, 1.0, 0.5)); pads.append(oval(x, 7.5, 1.6, 1.1))
    for x in (-2.5, 2.5):
        holes.append(oval(x, -7.0, 1.0, 0.5)); pads.append(oval(x, -7.0, 1.6, 1.1))
    for x in (-5.6, 5.6):
        holes.append(oval(x, 0, 1.5, 2.3)); pads.append(rect(x, 0, 1.8, 2.6))
    return flip(unary_union(holes)), flip(unary_union(pads)), rect(0, 0, EC11_BODY, EC11_BODY)


def diode():
    x, y, w, h = rp.DIODE
    return box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def local_to_global(k, dx, dy):
    a = math.radians(k["r"])
    return k["x"] + dx * math.cos(a) - dy * math.sin(a), k["y"] + dx * math.sin(a) + dy * math.cos(a)


def pose(g, rot, dx, dy):
    return affinity.translate(affinity.rotate(g, rot, origin=(0, 0)), dx, dy)
