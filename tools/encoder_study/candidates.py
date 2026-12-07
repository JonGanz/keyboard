"""Detail for chosen candidates: clearances, mount holes, outline growth, knob, reach, T5 diode relocation.
Usage: .venv/bin/python candidates.py rot,dx,dy ..."""
import math
import sys

from shapely.geometry import Point, box
from shapely.ops import unary_union

import search as S
from geom import local_to_global
from render import grown_outline

keys, parts, k5 = S.keys, S.parts, S.k5
outline = S.rp.board_outline(keys, parts)
ob = outline.bounds
T5_HOUSING = box(-7, -7, 7, 7)
T5_KO_NO_DIODE = S.to_local(S.rp.key_keepout(k5)).difference(S.DIO.buffer(0.01))  # sockets + housing


def diode_spots(H, C, outline_l):
    """Where else T5's 10 x 2.4 THT diode keep-out fits (T5 frame, 0/90 deg, 0.5 mm grid)."""
    out = []
    for rot in (0, 90):
        w, h = (10, 2.4) if rot == 0 else (2.4, 10)
        for i in range(-60, 61):
            for j in range(-60, 61):
                x, y = i * 0.25, j * 0.25
                d = box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
                if not outline_l.buffer(-0.5).contains(d):
                    continue
                g = min(d.distance(S.OWN_C) - 0.2, d.distance(S.OWN_H) - 0.25, d.distance(T5_KO_NO_DIODE) - 0.2,
                        d.distance(H) - 0.25, d.distance(C) - 0.2, d.distance(S.NB_KO) - 0.2,
                        d.distance(S.PART_BOT) - 0.2, min(d.distance(m) for m in S.MOUNT.values()))
                if g >= 0:
                    out.append((math.hypot(x, y - 8.7), x, y, rot, g))
    return sorted(out)[:3]


for c in sys.argv[1:]:
    rot, dx, dy = (float(v) for v in c.split(","))
    s, mount, knob = S.evaluate(rot, dx, dy)
    H, C, B = (S.pose(g, rot, dx, dy) for g in (S.EH, S.EC, S.EB))
    gx, gy = local_to_global(k5, dx, dy)
    env = S.rp.place(unary_union([H, C, B]), k5)
    grown = grown_outline(outline, keys, parts, env)
    gb = grown.bounds
    print(f"== rot {rot:.0f} off ({dx},{dy}) shaft global ({gx:.2f},{gy:.2f})")
    print("  margins over limit:", {k: round(v, 2) for k, v in s.items()})
    print("  mount gaps (keep-out r2):", {i: round(v, 2) for i, v in mount.items() if v < 6})
    print(f"  knob max choc {knob['choc']:.1f} mx {knob['mx']:.1f}")
    print(f"  outline {ob[2]-ob[0]:.1f}x{ob[3]-ob[1]:.1f} -> {gb[2]-gb[0]:.1f}x{gb[3]-gb[1]:.1f}; "
          f"+{(grown.area-outline.area)/100:.2f} cm2; bounds delta E {gb[2]-ob[2]:+.1f} S {ob[1]-gb[1]:+.1f}")
    # does the grown outline keep mount hole 0 >= 3 mm from edge?
    for i, h in enumerate(S.HOLES):
        de = grown.exterior.distance(Point(h))
        if de < 3 or not grown.contains(Point(h)):
            print(f"  mount {i} {h} edge dist {de:.2f}")
    print(f"  holes under T5 14x14 housing: {H.intersects(T5_HOUSING)}; body overlaps T5 housing area "
          f"{B.intersection(T5_HOUSING).area:.0f} mm2")
    for n in ("thumb_fan_t4_thumb", "thumb_tilt_t3_thumb", "thumb_fan_top_t5_thumb"):
        k = keys[n]
        print(f"  shaft to {n}: {math.hypot(gx-k['x'], gy-k['y']):.1f} mm")
    if s["T5 diode"] < 0:
        print("  T5 diode relocation (dist from current, x, y, rot, margin):",
              [tuple(round(v, 2) for v in d) for d in diode_spots(H, C, S.to_local(grown))])
