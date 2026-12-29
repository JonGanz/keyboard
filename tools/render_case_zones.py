"""Top view of the controller zone: keycaps, bump inner/wall, module, switch. -> docs/img/case-zones.{svg,png}"""
import os, subprocess, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "case"))
import case as c  # noqa: E402
import board as boardmod  # noqa: E402
from shapely.geometry import box  # noqa: E402

X0, Y0, X1, Y1, S = 78, -88, 140, -12, 14  # window (KiCad mm), px per mm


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


def main():
    p = dict(c.PARAMS)
    bd = boardmod.load()
    geo = c.levels(p, bd)
    wall = c.bump_outer_geom(p, bd, geo).difference(geo["bump_geom"])
    w, h = p["cap"]
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{(X1 - X0) * S}" height="{(Y1 - Y0) * S}" font-family="sans-serif" font-size="13">',
         f'<rect width="100%" height="100%" fill="#fff"/>', path(bd.outline, fill="#e8f2e8", stroke="#393")]
    for ref, (x, y, a) in sorted(bd.keys.items()):
        cap = c.affinity.translate(c.affinity.rotate(box(-w / 2, -h / 2, w / 2, h / 2), -a, origin=(0, 0)), x, y)
        s.append(path(cap, fill="#ccc", fill_opacity="0.7", stroke="#666"))
        s.append(f'<text x="{(x - X0) * S - 10:.0f}" y="{(y - Y0) * S + 4:.0f}" fill="#444">{ref}</text>')
    s.append(path(c.cap_zone(p, bd), fill="none", stroke="#c33", stroke_dasharray="3 3"))
    s.append(path(geo["bump_geom"], fill="#ffd9a0", fill_opacity="0.8", stroke="#e80"))
    s.append(path(wall, fill="#333", fill_opacity="0.85"))
    mx, my = bd.points["ctrl_mcu"]
    s.append(path(box(mx - 8.9, my - 16.5, mx + 8.9, my + 16.5), fill="none", stroke="#06c", stroke_width="2"))
    s.append(path(c.power_body(bd), fill="#9cf", stroke="#06c"))
    for ref, (x, y, d) in bd.holes.items():
        s.append(f'<circle cx="{(x - X0) * S:.1f}" cy="{(y - Y0) * S:.1f}" r="{d / 2 * S:.1f}" fill="none" stroke="#a00"/>')
    s.append(f'<text x="8" y="18">Grey: Choc keycaps {w} x {h}. Red dashes: cap envelope + {p["cap_margin"]} margin. Orange: bump inner. Black: bump wall (trimmed out of the caps). Blue: module, power switch.</text></svg>')
    svg = os.path.join(HERE, "..", "docs", "img", "case-zones.svg")
    open(svg, "w").write("\n".join(s))
    exe = glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"))[0]
    subprocess.run([exe, "--no-sandbox", f"--screenshot={svg[:-4]}.png", f"--window-size={(X1 - X0) * S},{(Y1 - Y0) * S}", "file://" + os.path.abspath(svg)], check=True, capture_output=True)


main()
