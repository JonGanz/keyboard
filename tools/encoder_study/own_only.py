"""Fine search: smallest shaft offset at which a stock EC11 clears T5's own universal footprint (no diode).
Prints per rotation the nearest passing offset and the full check at that offset."""
import math

import search as S

best = []
for rot in range(0, 360, 15):
    found = None
    cands = sorted(((-10 + i * 0.25, -10 + j * 0.25) for i in range(89) for j in range(89)), key=lambda p: math.hypot(*p))
    for dx, dy in cands:
        H, C = S.pose(S.EH, rot, dx, dy), S.pose(S.EC, rot, dx, dy)
        if (S.gap(H, S.OWN_H) >= 0.25 and S.gap(H, S.OWN_C) >= 0.2 and S.gap(C, S.OWN_H) >= 0.2
                and S.gap(C, S.OWN_C) >= 0.2):
            found = (dx, dy)
            break
    if found:
        s, mount, knob = S.evaluate(rot, *found)
        fails = {k: round(v, 2) for k, v in s.items() if v < 0}
        best.append((math.hypot(*found), rot, found, fails, knob))
for b in sorted(best)[:24]:
    print(f"|{b[0]:.2f}| rot {b[1]:3d} off {b[2]} fails {b[3]} knob choc {b[4]['choc']:.1f}")
