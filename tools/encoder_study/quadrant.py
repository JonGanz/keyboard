"""East/north quadrant (dx, dy >= 0, T5 frame): per rotation, nearest offset clearing (a) T5 switch footprint
only, (b) T5 switch + diode, (c) everything (T5, neighbours, parts). Step 0.25 mm, rotation 15 deg."""
import math

import search as S

OWN_SW = ["T5 hole/hole", "T5 hole/copper", "T5 copper/copper"]
GRID = sorted(((i * 0.25, j * 0.25) for i in range(65) for j in range(65)), key=lambda p: math.hypot(*p))


def nearest(rot, keys_):
    for dx, dy in GRID:
        H, C = S.pose(S.EH, rot, dx, dy), S.pose(S.EC, rot, dx, dy)
        if (S.gap(H, S.OWN_H) < 0.25 or S.gap(H, S.OWN_C) < 0.2 or S.gap(C, S.OWN_H) < 0.2
                or S.gap(C, S.OWN_C) < 0.2):
            continue
        s, mount, knob = S.evaluate(rot, dx, dy)
        if all(s[k] >= 0 for k in keys_):
            return dx, dy, s, mount, knob
    return None


for label, ks in (("a switch only", OWN_SW), ("b +T5 diode", OWN_SW + ["T5 diode"]), ("c all", None)):
    print(label)
    rows = []
    for rot in range(0, 180, 15):  # EC11 footprint is near-symmetric under 180; checked both below
        for r in (rot, rot + 180):
            res = nearest(r, ks or list(S.evaluate(0, 0, 0)[0]))
            if res:
                dx, dy, s, mount, knob = res
                rows.append((math.hypot(dx, dy), r, dx, dy, min(s.items(), key=lambda kv: kv[1]),
                             {k: round(v, 2) for k, v in s.items() if v < 0}, min(mount.items(), key=lambda kv: kv[1]), knob))
    for row in sorted(rows)[:6]:
        d, r, dx, dy, worst, fails, mnt, knob = row
        print(f"  |{d:.2f}| rot {r:3d} off ({dx:.2f},{dy:.2f}) worst {worst[0]} {worst[1]:+.2f} fails {fails} "
              f"mount#{mnt[0]} gap {mnt[1]:.2f} knob choc {knob['choc']:.1f} mx {knob['mx']:.1f}")
