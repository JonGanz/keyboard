"""Bring-up renders for the wireless left half (docs/img/bringup-*.svg/png), from the routed PCB.

Views are as you look at the board: 'front' = F face (key side, controller), 'back' = B face (floor side: Choc sockets,
diodes, JST), mirrored left-right the way you turn the board over. Usage: .venv/bin/python tools/render_bringup.py [outdir]
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "case"))
import board as boardmod  # noqa: E402

TEST = {  # key ref -> (what it types in BASE, role)
    "S4": "Esc", "S7": "Q", "S10": "S", "S13": "C", "S29": "LOWER", "S21": "B", "S26": "Del",
}
WEST = ["RAW", "GND", "RST", "VCC", "F4 ROW1", "F5 ROW2", "F6 ROW3", "F7 ROW4", "B1 ROW5", "B3 COL7", "B2 COL6", "B6 COL5"]
EAST = ["D3", "D2", "GND", "GND", "D1", "D0", "D4", "C6", "D7 COL1", "E6 COL2", "B4 COL3", "B5 COL4"]
STYLE = """<style>
.bg{fill:var(--bu-bg,#ffffff)} .out{fill:var(--bu-board,#e6efe8);stroke:var(--bu-ink,#1c2420);stroke-width:.35}
.key{fill:none;stroke:var(--bu-line,#aeb8b0);stroke-width:.25} .keyl{fill:var(--bu-line,#7d8982);font:2.2px sans-serif;text-anchor:middle}
.test{fill:var(--bu-acc,#1f6b4a);fill-opacity:.22;stroke:var(--bu-acc,#1f6b4a);stroke-width:.5}
.tl{fill:var(--bu-ink,#1c2420);font:600 3.1px sans-serif;text-anchor:middle} .ts{fill:var(--bu-ink,#1c2420);font:2.4px sans-serif;text-anchor:middle}
.pad{fill:#c9a24a;fill-opacity:.8} .pad2{fill:#c9a24a;fill-opacity:.35}
.body{fill:var(--bu-card,#fff);stroke:var(--bu-ink,#1c2420);stroke-width:.3} .band{fill:var(--bu-ink,#1c2420)}
.lbl{fill:var(--bu-ink,#1c2420);font:2.4px sans-serif} .lblm{fill:var(--bu-muted,#5b6760);font:1.9px sans-serif}
.red{fill:#d23b3b} .blk{fill:#111} .probe{stroke:var(--bu-ink,#1c2420);stroke-width:.25;fill:none}
.brg{fill:#e08a00;stroke:#7a4a00;stroke-width:.2} .hole{fill:var(--bu-bg,#fff);stroke:var(--bu-line,#7d8982);stroke-width:.25}
.dash{fill:none;stroke:var(--bu-muted,#5b6760);stroke-width:.3;stroke-dasharray:1.2 .8}
.tg{fill:var(--bu-bg,#fff);stroke:var(--bu-ink,#1c2420);stroke-width:.25} .tgt{fill:var(--bu-ink,#1c2420);font:600 2.4px sans-serif;text-anchor:middle}
.usb{fill:var(--bu-ink,#1c2420);font:600 2.4px sans-serif;text-anchor:middle}
</style>"""


class View:
    def __init__(self, bd, face, bbox, scale=6.0, pad=6.0, fs=1.0):
        self.bd, self.face, self.s, self.fs = bd, face, scale, fs
        x0, y0, x1, y1 = bbox
        self.x0, self.y0, self.x1, self.y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
        self.out = []

    def X(self, x):  # mirrored on the back
        return (self.x1 - x) if self.face == "B" else (x - self.x0)

    def Y(self, y):
        return y - self.y0

    def add(self, s):
        self.out.append(s)

    def poly(self, geom, cls):
        if geom is None or geom.is_empty:
            return
        for g in getattr(geom, "geoms", [geom]):
            pts = " ".join(f"{self.X(x):.2f},{self.Y(y):.2f}" for x, y in g.exterior.coords)
            self.add(f'<polygon class="{cls}" points="{pts}"/>')

    def rect_rot(self, cx, cy, w, h, ang, cls):
        a = -ang if self.face == "F" else ang
        self.add(f'<rect class="{cls}" x="{-w/2:.2f}" y="{-h/2:.2f}" width="{w}" height="{h}" rx=".8" '
                 f'transform="translate({self.X(cx):.2f},{self.Y(cy):.2f}) rotate({a:.2f})"/>')

    def text(self, x, y, t, cls="lbl", anchor=None):
        a = f' text-anchor="{anchor}"' if anchor else ""
        self.add(f'<text class="{cls}" x="{self.X(x):.2f}" y="{self.Y(y):.2f}"{a}>{t}</text>')

    def tag(self, x, y, t, w=None):
        w = w or ((2.2 + 1.55 * len(t)) * self.fs)
        self.add(f'<rect class="tg" x="{self.X(x)-w/2:.2f}" y="{self.Y(y)-1.9:.2f}" width="{w:.2f}" height="3.8" rx="1"/>'
                 f'<text class="tgt" x="{self.X(x):.2f}" y="{self.Y(y)+.9:.2f}">{t}</text>')

    def dot(self, x, y, r, cls):
        self.add(f'<circle class="{cls}" cx="{self.X(x):.2f}" cy="{self.Y(y):.2f}" r="{r}"/>')

    def svg(self, ident="bu"):
        w, h = (self.x1 - self.x0), (self.y1 - self.y0)
        style = re.sub(r'(\d+(?:\.\d+)?)px', lambda m: f'{float(m[1]) * self.fs:.2f}px', STYLE)
        style = re.sub(r'\.([a-z0-9]+)\{', lambda m: f'#{ident} .{m[1]}{{', style)
        return (f'<svg id="{ident}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}" width="{w*self.s:.0f}" height="{h*self.s:.0f}" '
                f'role="img">{style}<rect class="bg" width="{w:.1f}" height="{h:.1f}"/>' + "".join(self.out) + "</svg>")


def pads_of(bd, fp):
    return [p for p in bd.pads if p["fp"] == fp]


def local(bd, key, p):
    kx, ky, ang = bd.keys[key]
    dx, dy = p["x"] - kx, p["y"] - ky
    a = math.radians(ang)  # KiCad: positive angle is counter-clockwise on screen (y down)
    return (dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a))


def board_base(v, bd):
    v.poly(bd.outline, "out")
    for ref, (x, y, d) in bd.holes.items():
        v.dot(x, y, d / 2 + .4, "hole")
    for ref, (x, y, ang) in bd.keys.items():
        v.rect_rot(x, y, 17.6, 16.6, ang, "test" if ref in TEST else "key")
        if ref not in TEST:
            v.text(x, y + .8, ref, "keyl")


def diode(v, bd, ref, emphasise):
    p1 = next(p for p in pads_of(bd, ref) if p["num"] == "1")
    p2 = next(p for p in pads_of(bd, ref) if p["num"] == "2")
    cx, cy = (p1["x"] + p2["x"]) / 2, (p1["y"] + p2["y"]) / 2
    for p in (p1, p2):
        v.dot(p["x"], p["y"], 1.0 if emphasise else .7, "pad")
    sx = 1 if p2["x"] > p1["x"] else -1
    if emphasise:
        v.add(f'<rect class="body" x="{v.X(cx)-2.6:.2f}" y="{v.Y(cy)-1.15:.2f}" width="5.2" height="2.3" rx=".6"/>')
        bx = v.X(p1["x"]) - v.X(cx)
        d = 1 if bx > 0 else -1
        v.add(f'<rect class="band" x="{v.X(cx)+d*2.6-(.9 if d>0 else 0):.2f}" y="{v.Y(cy)-1.15:.2f}" width=".9" height="2.3"/>')
    return p1, p2


def front(bd):
    v = View(bd, "F", bd.bounds())
    board_base(v, bd)
    for ref, t in TEST.items():
        x, y, a = bd.keys[ref]
        v.text(x, y - 1.6, ref, "tl")
        v.text(x, y + 2.4, t, "ts")
    # controller
    mx0, mx1, my0, my1 = 105.0, 123.6, -73.2, -40.6
    v.add(f'<rect class="dash" x="{v.X(mx0):.2f}" y="{v.Y(my0):.2f}" width="{mx1-mx0:.2f}" height="{my1-my0:.2f}" rx="1.5"/>')
    v.text((mx0 + mx1) / 2, -74.6, "nice!nano, USB north", "usb", "middle")
    v.tag(114.3, -52.5, "MCU1 sockets", 20)
    for ref, nm, dx in (("RST1", "RST1", -6), ("PWR1", "PWR1", -6)):
        x, y, _ = bd.footprints[ref]
        for p in pads_of(bd, ref):
            if p["num"] in ("1", "2", "3"):
                v.dot(p["x"], p["y"], 1.0, "pad")
        v.tag(x + dx, y + (-4 if ref == "RST1" else 6), nm, 9)
    return v.svg("bu-front")


def back(bd):
    v = View(bd, "B", bd.bounds())
    board_base(v, bd)
    for ref in TEST:
        x, y, a = bd.keys[ref]
        for p in pads_of(bd, ref):
            lx, ly = local(bd, ref, p)
            if p["num"] in ("1", "2") and ly > 2 and "B.Cu" in p["copper"]:
                v.poly(p["copper"]["B.Cu"], "pad")
        v.text(x, y - 1.2, ref, "tl")
        v.text(x, y + 2.2, TEST[ref], "ts")
        d = "D" + ref[1:]
        diode(v, bd, d, True)
        v.text(bd.footprints[d][0], bd.footprints[d][1] - 2.0, d, "ts")
    for ref in bd.keys:
        if ref not in TEST:
            diode(v, bd, "D" + ref[1:], False)
    # battery pocket and JST
    import case as casemod
    p = dict(casemod.PARAMS)
    cx, cy = bd.points["ctrl_battery"]
    cx, cy = cx + p["battery_offset"][0], cy + p["battery_offset"][1]
    w, h, _ = p["battery_dims"]
    v.add(f'<rect class="dash" x="{v.X(cx+w/2):.2f}" y="{v.Y(cy-h/2):.2f}" width="{w}" height="{h}"/>')
    v.tag(cx, cy - h / 2 + 3, f"LiPo {w} x {h} mm", 30)
    for ref, nm, dy in (("JST1", "JST1 body", 2.5), ("JP1", "JP1", -2.5)):
        x, y, _ = bd.footprints[ref]
        v.tag(x, y + dy, nm, 14)
    return v.svg("bu-back")


def controller(bd, face="F"):
    back = face == "B"
    box = (88.0, -80.0, 158.0, -33.0)
    v = View(bd, face, box, scale=13.0, pad=1.5, fs=.55)
    v.add(f'<rect class="out" x="0" y="0" width="{v.x1-v.x0:.1f}" height="{v.y1-v.y0:.1f}"/>')
    v.add(f'<rect class="dash" x="{v.X(123.6 if back else 105.0):.2f}" y="{v.Y(-73.2):.2f}" width="18.6" height="32.6" rx="1.5"/>')
    pins = {}
    for p in pads_of(bd, "MCU1"):
        n = p["num"]
        if n.isdigit() and 1 <= int(n) <= 24 and p["hole"] is not None and min(abs(p["x"] - 106.68), abs(p["x"] - 121.92)) < 0.01:
            pins[int(n)] = (p["x"], p["y"])
    for n, (x, y) in pins.items():
        east = x > 114
        row = n if east else 25 - n
        nm = ((WEST if east else EAST) if back else (EAST if east else WEST))[row - 1]
        v.dot(x, y, 1.0, "pad")
        v.dot(x, y, .45, "hole")
        v.text(x + (1.9 if east else -1.9), y + .8, (f"{n} {nm.split()[0]}" if back else f"{n} {nm}".replace(" COL", "·C").replace(" ROW", "·R")), "lbl", ("end" if east else "start") if back else ("start" if east else "end"))
    if not back:
        for y in (-70.36, -67.82, -65.28, -62.74):
            for xs, lab in ((109.16, "W"), (119.44, "E")):
                v.add(f'<rect class="brg" x="{v.X(xs)-.9:.2f}" y="{v.Y(y)-.8:.2f}" width="1.8" height="1.6" rx=".3"/>')
        v.text(114.3, -67.5, "orange = bridge", "lblm", "middle")
        v.text(114.3, -66.2, "these 8 on F", "lblm", "middle")
    else:
        v.text(114.3, -67.5, "names are the B-face silk", "lblm", "middle")
        v.text(114.3, -66.2, "(not the front names)", "lblm", "middle")
    v.text(114.3, -74.4, "USB end of module (north)", "usb", "middle")
    # JP1, JST1, JST jumper pads, RST1, PWR1
    for p in pads_of(bd, "JP1"):
        v.dot(p["x"], p["y"], 1.0, "pad")
    v.text(114.3, -56.7, "JP1 (open)", "lbl", "middle")
    for xs in (113.3, 115.3):
        if not back:
            v.add(f'<rect class="brg" x="{v.X(xs)-.8:.2f}" y="{v.Y(-49.2)-.55:.2f}" width="1.6" height="1.1" rx=".3"/>')
    for p in pads_of(bd, "JST1"):
        if p["num"] in ("1", "2"):
            lab = {"1": "BAT_P", "2": "GND"}[p["num"]]
            v.dot(p["x"], p["y"], 0.9, "pad")
    if not back:
        v.text(114.3, -46.6, "JST1 F pair", "lbl", "middle")
        v.text(114.3, -45.4, "(bridge)", "lblm", "middle")
        v.text(112.3, -48.9, "+", "lbl", "end")
        v.text(116.3, -48.9, "-", "lbl", "start")
    for p in (pads_of(bd, "RST1") if not back else []):
        v.dot(p["x"], p["y"], .8, "pad")
        v.text(131.0, p["y"] + .8, "← RST1." + p["num"] + (" RST" if p["num"] == "1" else " GND"), "lbl", "start")
    for p in (pads_of(bd, "PWR1") if not back else []):
        if p["num"] in ("1", "2", "3"):
            v.dot(p["x"], p["y"], .8, "pad")
            lab = {"1": "RAW (ON throw)", "2": "BAT_SW (common)", "3": "unused"}[p["num"]]
            v.text(131.0, p["y"] + .8, "← PWR1." + p["num"] + " " + lab, "lbl", "start")
    return v.svg("bu-controller-back" if back else "bu-controller")


def key(bd):
    ref = "S4"
    x, y, a = bd.keys[ref]
    v = View(bd, "B", (x - 24, y - 16, x + 26, y + 14), scale=16.0, pad=1.0, fs=.6)
    v.add(f'<rect class="out" x="0" y="0" width="{v.x1-v.x0:.1f}" height="{v.y1-v.y0:.1f}"/>')
    v.rect_rot(x, y, 17.6, 16.6, a, "test")
    for p in pads_of(bd, ref):
        lx, ly = local(bd, ref, p)
        if p["num"] in ("1", "2") and ly > 2 and "B.Cu" in p["copper"]:
            v.poly(p["copper"]["B.Cu"], "pad")
            v.dot(p["x"], p["y"], .5, "hole")
            lab = "socket pad 1 = COL1 (red lead)" if p["num"] == "1" else "socket pad 2 (to diode D4 pad 2)"
            v.text(p["x"], p["y"] + (3.4 if p["num"] == "1" else -2.4), lab, "lbl", "middle")
    d1, d2 = diode(v, bd, "D4", True)
    v.text(d1["x"] - 2.0, d1["y"] - 2.2, "D4 pad 1 = ROW1 (black lead), band side", "lbl", "start")
    v.text(d2["x"] + 2.0, d2["y"] - 2.2, "D4 pad 2 = S4 pad 2", "lbl", "end")
    v.text(x, y - 13.2, "S4 (Esc) seen from the back", "tl")
    return v.svg("bu-key")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "docs", "img")
    bd = boardmod.load()
    for name, fn in (("bringup-front", front), ("bringup-back", back), ("bringup-controller", controller), ("bringup-controller-back", lambda b: controller(b, "B")), ("bringup-key", key)):
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(fn(bd))
        print("wrote", name)


if __name__ == "__main__":
    main()
