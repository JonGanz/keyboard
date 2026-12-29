"""Whole-board top view: PCB outline, case outer outline (raw buffer and smoothed), keys, holes, power switch. -> docs/img/case-outline.{svg,png}"""
import glob, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "case"))
import case as c  # noqa: E402
import board as boardmod  # noqa: E402

S = 6


def main():
    p = dict(c.PARAMS)
    bd = boardmod.load()
    geo = c.levels(p, bd)
    X0, Y0, X1, Y1 = -20, -90, 145, 55
    def path(g, **kw):
        out = []
        for poly in getattr(g, "geoms", [g]):
            if poly.is_empty:
                continue
            d = ""
            for ring in [poly.exterior, *poly.interiors]:
                d += "M" + " L".join(f"{(x - X0) * S:.1f},{(y - Y0) * S:.1f}" for x, y in ring.coords) + "Z "
            out.append(f'<path d="{d}" fill-rule="evenodd" ' + " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items()) + "/>")
        return "".join(out)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{(X1 - X0) * S}" height="{(Y1 - Y0) * S}" font-family="sans-serif" font-size="12"><rect width="100%" height="100%" fill="#fff"/>']
    raw = bd.outline.buffer(p["gap"] + p["wall"], quad_segs=8)
    s.append(path(raw, fill="none", stroke="#c33", stroke_dasharray="4 3"))
    s.append(path(geo["outer"], fill="#f3ead8", stroke="#a60", stroke_width="2"))
    s.append(path(bd.outline, fill="#e8f2e8", stroke="#393"))
    for ref, (x, y, a) in bd.keys.items():
        s.append(path(boardmod.rotate_square(x, y, a, 6.9), fill="#ddd", stroke="#888"))
        s.append(f'<text x="{(x - X0) * S - 8:.0f}" y="{(y - Y0) * S + 4:.0f}" fill="#555">{ref}</text>')
    for ref, (x, y, d) in bd.holes.items():
        s.append(f'<circle cx="{(x - X0) * S:.1f}" cy="{(y - Y0) * S:.1f}" r="{3.6 / 2 * S:.1f}" fill="none" stroke="#a00" stroke-width="2"/><text x="{(x - X0) * S + 12:.0f}" y="{(y - Y0) * S - 8:.0f}" fill="#a00">{ref}</text>')
    s.append(path(c.power_body(bd), fill="#9cf", stroke="#06c"))
    mx, my = bd.points["ctrl_mcu"]
    s.append(path(c.box(mx - 8.9, my - 16.5, mx + 8.9, my + 16.5), fill="none", stroke="#06c", stroke_width="2"))
    s.append('<text x="8" y="16">Green: PCB. Orange: case outer. Red dashes: raw PCB + gap + wall. Grey: key cutouts. Red circles: M2 holes. Blue: module, power switch.</text></svg>')
    svg = os.path.join(HERE, "..", "docs", "img", "case-outline.svg")
    open(svg, "w").write("\n".join(s))
    exe = glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"))[0]
    subprocess.run([exe, "--no-sandbox", f"--screenshot={svg[:-4]}.png", f"--window-size={(X1 - X0) * S},{(Y1 - Y0) * S}", "file://" + os.path.abspath(svg)], check=True, capture_output=True)


main()
