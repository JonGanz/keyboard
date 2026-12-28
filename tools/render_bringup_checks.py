"""One render per bare-board continuity check (docs/img/bringup-check-NN.svg|png): where to put the red and black probes.

Usage: .venv/bin/python tools/render_bringup_checks.py [outdir]. Prints a JSON list of the checks for the walkthrough page.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_bringup as rb  # noqa: E402

BEEP, OPEN = "BEEP", "OPEN"
# (title, net note, a, b, expect, face) ; pad = (footprint, number)
CHECKS = [
    ("GND: reset switch to JST1", "GND", ("RST1", "2"), ("JST1", "2"), BEEP, "F"),
    ("GND: reset switch to controller pad 103", "GND", ("RST1", "2"), ("MCU1", "103"), BEEP, "F"),
    ("GND: reset switch to controller pad 104", "GND", ("RST1", "2"), ("MCU1", "104"), BEEP, "F"),
    ("GND: reset switch to controller pad 123", "GND", ("RST1", "2"), ("MCU1", "123"), BEEP, "F"),
    ("VCC: controller pad 121 to the PTC fuse pad F1.1", "VCC", ("MCU1", "121"), ("F1", "1"), BEEP, "F"),
    ("VCC: controller pad 121 to the test header JUG1.1", "VCC", ("MCU1", "121"), ("JUG1", "1"), BEEP, "F"),
    ("RAW: controller pad 124 to the power switch pad 1", "RAW", ("MCU1", "124"), ("PWR1", "1"), BEEP, "F"),
    ("BAT_P: JST1 pad 1 to JP1 pad 1", "BAT_P", ("JST1", "1"), ("JP1", "1"), BEEP, "F"),
    ("BAT_SW: JP1 pad 2 to the power switch pad 2", "BAT_SW", ("JP1", "2"), ("PWR1", "2"), BEEP, "F"),
    ("RST: controller pad 122 to the reset switch pad 1", "RST", ("MCU1", "122"), ("RST1", "1"), BEEP, "F"),
    ("JP1 is open: pad 1 to pad 2 (BAT_P to BAT_SW)", "jumper", ("JP1", "1"), ("JP1", "2"), OPEN, "F"),
    ("GND to RAW", "no short", ("RST1", "2"), ("MCU1", "124"), OPEN, "F"),
    ("GND to VCC", "no short", ("RST1", "2"), ("MCU1", "121"), OPEN, "F"),
    ("GND to BAT_P", "no short", ("RST1", "2"), ("JST1", "1"), OPEN, "F"),
    ("GND to BAT_SW", "no short", ("RST1", "2"), ("PWR1", "2"), OPEN, "F"),
    ("RAW to VCC", "no short", ("MCU1", "124"), ("MCU1", "121"), OPEN, "F"),
    ("RAW to BAT_P", "no short", ("MCU1", "124"), ("JST1", "1"), OPEN, "F"),
    ("RST to GND", "no short", ("RST1", "1"), ("RST1", "2"), OPEN, "F"),
    ("Matrix column: S4 socket pad 1 (COL1) to controller pad 9", "COL1", ("S4", "1"), ("MCU1", "9"), BEEP, "B"),
    ("Matrix row: D4 pad 1 (ROW1) to controller pad 20", "ROW1", ("D4", "1"), ("MCU1", "20"), BEEP, "F"),
    ("Neighbouring matrix pins, e.g. D7 to E6 (repeat for every adjacent pair, pads 9 to 20)", "no short", ("MCU1", "9"), ("MCU1", "10"), OPEN, "F"),
]
# names printed on the F-face silk of the left half (module fitted on F), by MCU1 pad number
_E = ["D3", "D2", "GND", "GND", "D1", "D0", "D4", "C6", "D7", "E6", "B4", "B5"]
_W = ["RAW", "GND", "RST", "VCC", "F4", "F5", "F6", "F7", "B1", "B3", "B2", "B6"]
SILK = {n: _E[n - 1] for n in range(1, 13)}
SILK.update({n: _W[24 - n] for n in range(13, 25)})
SILK.update({101: "D3", 102: "D2", 103: "GND", 104: "GND", 121: "VCC", 122: "RST", 123: "GND", 124: "RAW"})


# the back silk is the mirror case: names of a module fitted on B (column A, RAW side, lands on the east pads)
SILK_B = dict(SILK)
SILK_B.update({n: _W[n - 1] for n in range(1, 13)})
SILK_B.update({n: _E[24 - n] for n in range(13, 25)})


def lab(fp, num, face="F"):
    if fp == "MCU1":
        n = int(num)
        if face == "B" and n <= 24:
            return f"{SILK_B[n]} (pad {num}; the front silk says {SILK[n]})"
        return f"{SILK[n]} (pad {num})"
    return f"{fp}.{num}"


def short(fp, num, face="F"):
    if fp == "MCU1":
        return (SILK_B if face == "B" else SILK)[int(num)]
    return f"{fp}.{num}"


SPECIAL = {"MCU1", "JP1", "JST1", "PWR1", "RST1", "F1", "JUG1"}


def probe(bd, pad, face):
    fp, num = pad
    cands = [p for p in bd.pads if p["fp"] == fp and p["num"] == num]
    if fp in ("S4",):
        for p in cands:
            lx, ly = rb.local(bd, fp, p)
            if "B.Cu" in p["copper"] and ly > 2:
                return p
    both = [p for p in cands if "F.Cu" in p["copper"] and "B.Cu" in p["copper"]]
    if both:
        return both[0]
    layer = "F.Cu" if face == "F" else "B.Cu"
    one = [p for p in cands if layer in p["copper"]]
    return (one or cands)[0]


def render(bd, idx, chk):
    title, note, a, b, expect, face = chk
    pa, pb = probe(bd, a, face), probe(bd, b, face)
    xs, ys = [pa["x"], pb["x"]], [pa["y"], pb["y"]]
    far = max(max(xs) - min(xs), max(ys) - min(ys)) > 60
    if far:
        v = rb.View(bd, face, bd.bounds(), scale=6.0, pad=6.0, fs=1.0)
        rb.board_base(v, bd)
        for ref in rb.TEST:
            v.text(bd.keys[ref][0], bd.keys[ref][1] + 1, ref, "keyl")
        r, fsz = 2.6, 1.0
    else:
        x0, x1, y0, y1 = min(xs) - 9, max(xs) + 9, min(ys) - 9, max(ys) + 9
        if min(xs) > 95:  # controller zone: always show the whole module
            x0, x1, y0, y1 = min(x0, 100), max(x1, 133), min(y0, -78), max(y1, -40)
        w, h = x1 - x0, y1 - y0
        v = rb.View(bd, face, (x0, y0 - 5, x1, y1), scale=900 / (w + 12), pad=6.0, fs=.55)
        v.add(f'<rect class="out" x="0" y="0" width="{v.x1-v.x0:.1f}" height="{v.y1-v.y0:.1f}"/>')
        v.poly(bd.outline, "out")
        seen = set()
        for p in bd.pads:
            key = (p["fp"], p["num"])
            lim = {"MCU1": 24, "JST1": 2}.get(p["fp"], 9)
            jump = p["fp"] == "MCU1" and p["num"].isdigit() and 101 <= int(p["num"]) <= 124 and int(p["num"]) % 20 <= 4 and int(p["num"]) % 20 > 0
            if (p["fp"] in SPECIAL and key not in seen and p["num"].isdigit() and (int(p["num"]) <= lim or jump)
                    and v.x0 <= p["x"] <= v.x1 and v.y0 <= p["y"] <= v.y1):
                q = probe(bd, key, face)
                seen.add(key)
                v.dot(q["x"], q["y"], .75 if not jump else .55, "pad")
                if jump:
                    v.text(q["x"] + (-.9 if q["x"] < 114 else .9), q["y"] + .4, short("MCU1", p["num"], face), "lblm", "end" if q["x"] < 114 else "start")
                else:
                    v.text(q["x"] + (1.1 if q["x"] > 114 or p["fp"] != "MCU1" else -1.1), q["y"] + .5, short(p["fp"], p["num"], face), "lblm",
                           "start" if (q["x"] > 114 or p["fp"] != "MCU1") else "end")
        r, fsz = 1.25, .55
    for p, col, name in ((pa, "red", "RED"), (pb, "blk", "BLACK")):
        v.dot(p["x"], p["y"], r, col)
        v.dot(p["x"], p["y"], r * .38, "hole")
    la, lb = lab(*a, face), lab(*b, face)
    for p, short_lab, name, col in ((pa, short(*a, face), "RED", "red"), (pb, short(*b, face), "BLACK", "blk")):
        v.add(f'<text class="tl" x="{v.X(p["x"]) + r + .6:.2f}" y="{v.Y(p["y"]) - r - .3:.2f}" style="text-anchor:start;font-size:{3.0 * fsz * (1 if far else 1.0):.2f}px">{name} {short_lab}</text>')
    bw = 30 * fsz
    colr = "#1f6b4a" if expect == BEEP else "#a4570b"
    v.add(f'<rect x="1" y="1" width="{bw:.1f}" height="{6.2*fsz:.1f}" rx="1" fill="{colr}"/>'
          f'<text x="{1+bw/2:.1f}" y="{1+4.3*fsz:.1f}" fill="#fff" font-family="sans-serif" font-weight="600" font-size="{3.4*fsz:.2f}" text-anchor="middle">'
          f'{idx:02d}  expect {expect}</text>')
    title = re.sub(r"controller pad (\d+)", lambda m: f"controller {(SILK_B if face == 'B' else SILK)[int(m[1])]} pin (pad {m[1]})", title)
    return v.svg(f"bu-check-{idx:02d}"), {"id": idx, "title": title, "net": note, "red": la, "black": lb, "expect": expect, "face": face}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "docs", "img")
    bd = rb.boardmod.load()
    meta = []
    for i, chk in enumerate(CHECKS, 1):
        svg, m = render(bd, i, chk)
        open(os.path.join(out, f"bringup-check-{i:02d}.svg"), "w").write(svg)
        meta.append(m)
    json.dump(meta, open(os.path.join(out, "bringup-checks.json"), "w"), indent=1)
    print(len(meta), "checks")


if __name__ == "__main__":
    main()
