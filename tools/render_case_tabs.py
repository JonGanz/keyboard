"""Plan view of the cover tabs vs key cutouts, holes and the PCB edge. -> docs/img/case-tabs.{svg,png}"""
import glob, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "case"))
import case as c  # noqa: E402
import board as boardmod  # noqa: E402

S = 6
OUT = "case-tabs"


def main(WINDOW=(-20, -90, 145, 55)):
    p = dict(c.PARAMS)
    bd = boardmod.load()
    geo = c.levels(p, bd)
    X0, Y0, X1, Y1 = WINDOW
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
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{int((X1 - X0) * S)}" height="{int((Y1 - Y0) * S)}" font-family="sans-serif" font-size="12"><rect width="100%" height="100%" fill="#fff"/>']
    s.append(path(geo["outer"], fill="#f3ead8", stroke="#a60"))
    s.append(path(geo["cavity"], fill="#e8f2e8", stroke="#393"))
    s.append(path(bd.outline, fill="none", stroke="#393", stroke_dasharray="3 3"))
    s.append(path(geo["plate_outline"], fill="none", stroke="#06c", stroke_dasharray="5 3"))
    for ref, (x, y, a) in bd.keys.items():
        s.append(path(boardmod.rotate_square(x, y, a, 6.9), fill="#ddd", stroke="#888"))
    for ref, t in geo["tabs"].items():
        s.append(path(t, fill="#f90", fill_opacity="0.7", stroke="#a50"))
    for ref, (x, y, d) in bd.holes.items():
        s.append(f'<circle cx="{(x - X0) * S:.1f}" cy="{(y - Y0) * S:.1f}" r="{d / 2 * S:.1f}" fill="none" stroke="#a00" stroke-width="2"/><text x="{(x - X0) * S + 14:.0f}" y="{(y - Y0) * S - 8:.0f}" fill="#a00">{ref}</text>')
    s.append(path(geo["window"], fill="#9cf", fill_opacity="0.4", stroke="#06c"))
    s.append(path(geo["partition"], fill="#333", fill_opacity="0.6"))
    s.append(path(geo["lip"], fill="#c6e", fill_opacity="0.5"))
    mx, my = bd.points["ctrl_mcu"]
    s.append(path(c.box(mx - 8.9, my - 16.5, mx + 8.9, my + 16.5), fill="none", stroke="#06c", stroke_width="2"))
    s.append(path(c.power_body(bd), fill="#9cf", stroke="#06c"))
    s.append('<text x="8" y="16">Orange: cover tabs. Grey: key cutouts. Dashed green: PCB. Green: cavity. Dashed blue: plate outline. Blue: controller window.</text></svg>')
    svg = os.path.join(HERE, "..", "docs", "img", OUT + ".svg")
    open(svg, "w").write("\n".join(s))
    exe = glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"))[0]
    subprocess.run([exe, "--no-sandbox", f"--screenshot={svg[:-4]}.png", f"--window-size={int((X1 - X0) * S)},{int((Y1 - Y0) * S)}", "file://" + os.path.abspath(svg)], check=True, capture_output=True)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        S = int(sys.argv[2])
        OUT = sys.argv[1]
        main(tuple(float(v) for v in sys.argv[3:7]))
    else:
        main()
