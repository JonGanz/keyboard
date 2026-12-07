"""Search EC11 offsets/rotations in T5's key frame (east +x, north +y) that clear T5 + neighbours.
Usage: .venv/bin/python search.py [step]   -> writes results.json"""
import json
import math
import sys

from shapely import affinity
from shapely.geometry import Point
from shapely.ops import unary_union

from geom import (CAPS, HOLES, LIM, POINTS, T5, diode, ec11, gap, pose, rp, switch_footprint)

keys, parts, _ = rp.load_points(POINTS)
parts.pop("ctrl_encoder", None)  # the study places the encoder itself
k5 = keys[T5]


def to_local(g):
    """Global Ergogen -> T5 key frame."""
    return affinity.rotate(affinity.translate(g, -k5["x"], -k5["y"]), -k5["r"], origin=(0, 0))


SWH, SWC = switch_footprint()
DIO = diode()
OWN_H, OWN_C, OWN_D = SWH, SWC, DIO
others = {n: k for n, k in keys.items() if n != T5}
NB_H = to_local(unary_union([rp.place(SWH, k) for k in others.values()]))
NB_C = to_local(unary_union([rp.place(SWC, k) for k in others.values()]))
NB_D = to_local(unary_union([rp.place(DIO, k) for k in others.values()]))
NB_KO = to_local(unary_union([rp.key_keepout(k) for k in others.values()]))
NB_HOUSING = to_local(unary_union([rp.rect(k, rp.SWITCH, rp.SWITCH) for k in others.values()]))
PART_TOP = to_local(unary_union([rp.rect(p, *rp.PARTS[n][:2]) for n, p in parts.items() if rp.PARTS[n][2] == "top"]))
PART_BOT = to_local(unary_union([rp.rect(p, *rp.PARTS[n][:2]) for n, p in parts.items() if rp.PARTS[n][2] == "bottom"]))
MOUNT = {i: to_local(Point(h).buffer(rp.HOLE_KEEPOUT, 32)) for i, h in enumerate(HOLES)}
CAPS_L = {t: to_local(unary_union([rp.rect(k, *wh) for k in others.values()])) for t, wh in CAPS.items()}
EH, EC, EB = ec11()


def evaluate(rot, dx, dy):
    H, C, B = pose(EH, rot, dx, dy), pose(EC, rot, dx, dy), pose(EB, rot, dx, dy)
    HC = H.union(C)
    s = {
        "T5 hole/hole": gap(H, OWN_H) - LIM["hole/hole"],
        "T5 hole/copper": min(gap(H, OWN_C), gap(C, OWN_H)) - LIM["hole/copper"],
        "T5 copper/copper": gap(C, OWN_C) - LIM["copper/copper"],
        "T5 diode": min(gap(H, OWN_D) - LIM["hole/hole"], gap(C, OWN_D) - LIM["copper/copper"]),
        "nb hole/hole": gap(H, NB_H) - LIM["hole/hole"],
        "nb hole/copper": min(gap(H, NB_C), gap(C, NB_H)) - LIM["hole/copper"],
        "nb copper/copper": gap(C, NB_C) - LIM["copper/copper"],
        "nb diode": min(gap(H, NB_D) - LIM["hole/hole"], gap(C, NB_D) - LIM["copper/copper"]),
        "nb socket/housing": gap(HC, NB_KO) - 0.2,
        "body/nb housing": gap(B, NB_HOUSING),
        "parts": min(gap(HC.union(B), PART_TOP) - 0.2, gap(HC, PART_BOT) - 0.2),
    }
    mount = {i: gap(HC.union(B), m) for i, m in MOUNT.items()}
    knob = {t: 2 * Point(dx, dy).distance(c) for t, c in CAPS_L.items()}
    return s, mount, knob


def main(step=0.5):
    res = []
    n = int(16 / step) + 1
    for rot in range(0, 360, 15):
        for i in range(n):
            for j in range(n):
                dx, dy = -4 + i * step, -4 + j * step
                s, mount, knob = evaluate(rot, dx, dy)
                res.append({"rot": rot, "dx": dx, "dy": dy, "m": min(s.values()), "s": s, "mount": mount, "knob": knob})
    with open("results.json", "w") as f:
        json.dump(res, f)
    ok = [r for r in res if r["m"] >= 0]
    print(f"{len(ok)} of {len(res)} pass (holes ignored)")
    by_rot = {}
    for r in ok:
        by_rot.setdefault(r["rot"], []).append(r)
    for rot, rs in sorted(by_rot.items()):
        b = min(rs, key=lambda r: math.hypot(r["dx"], r["dy"]))
        print(f" rot {rot:3d}: {len(rs):4d} pass; nearest off ({b['dx']:.2f},{b['dy']:.2f}) |{math.hypot(b['dx'], b['dy']):.2f}| "
              f"m {b['m']:.2f} knob choc {b['knob']['choc']:.1f} mx {b['knob']['mx']:.1f} min mount gap {min(b['mount'].values()):.2f}")
    near = sorted(res, key=lambda r: -r["m"])[:3]
    for r in near:
        print(" best margin", r["rot"], r["dx"], r["dy"], round(r["m"], 3))


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 0.5)
