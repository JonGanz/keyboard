"""Render T5 + EC11 offset candidates (zoom on thumb fan + C7).
Usage: .venv/bin/python render.py OUT.svg rot,dx,dy[,label] ...   (offsets in T5 key frame, mm)"""
import math
import sys

from shapely import affinity
from shapely.geometry import Point
from shapely.ops import unary_union

from geom import CAPS, HOLES, POINTS, T5, diode, ec11, local_to_global, pose, rp, switch_footprint

COLORS = ["#7048e8", "#d6336c", "#0c8599"]
ZOOM = (90, -50, 176, 24)  # minx, miny, maxx, maxy (Ergogen)


def d(g):
    out = []
    for poly in getattr(g, "geoms", [g]):
        if poly.is_empty:
            continue
        for ring in [poly.exterior, *poly.interiors]:
            out.append("M " + " L ".join(f"{x:.3f},{-y:.3f}" for x, y in ring.coords) + " Z")
    return " ".join(out)


def path(g, fill="none", stroke="#000", sw=0.2, extra=""):
    return f'<path d="{d(g)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def grown_outline(outline, keys, parts, env):
    cells = [rp.rect(k, rp.U, rp.U) for k in keys.values()]
    on_board = [rp.rect(p, *rp.PARTS[n][:2]) for n, p in parts.items() if rp.PARTS[n][2] != "battery"]
    shape = unary_union(cells + on_board + [env]).buffer(rp.EDGE, join_style="mitre")
    closed = shape.buffer(4, join_style="mitre").buffer(-4, join_style="mitre")
    return closed.buffer(-rp.ROUND).buffer(rp.ROUND)


def main(out, cands):
    keys, parts, _ = rp.load_points(POINTS)
    parts.pop("ctrl_encoder", None)
    k5 = keys[T5]
    outline = rp.board_outline(keys, parts)
    swh, swc = switch_footprint()
    eh, ec, eb = ec11()
    others = {n: k for n, k in keys.items() if n != T5}
    choc = unary_union([rp.rect(k, *CAPS["choc"]) for k in others.values()])
    mx = unary_union([rp.rect(k, *CAPS["mx"]) for k in others.values()])
    s = [path(outline, "#f8f9fa", "#212529", 0.35)]
    for n, k in keys.items():
        s.append(path(rp.rect(k, *CAPS["mx"]), "none", "#adb5bd", 0.15, 'stroke-dasharray="0.8,0.5"'))
        s.append(path(rp.rect(k, *CAPS["choc"]), "none", "#868e96", 0.2))
        s.append(path(rp.rect(k, rp.SWITCH, rp.SWITCH), "none", "#2b8a3e", 0.25))
        s.append(path(rp.place(diode(), k), "#1c7ed6", "#1c7ed6", 0.1, 'fill-opacity="0.25"'))
        s.append(path(rp.place(swc, k), "#f59f00", "#e67700", 0.08, 'fill-opacity="0.55"'))
        s.append(path(rp.place(swh, k), "white", "#495057", 0.12))
    for name, p in parts.items():
        if rp.PARTS[name][2] in ("top", "bottom"):
            s.append(path(rp.rect(p, *rp.PARTS[name][:2]), "#e8590c", "#e8590c", 0.2, 'fill-opacity="0.2"'))
    for hx, hy in HOLES:
        s.append(f'<circle cx="{hx}" cy="{-hy}" r="1.1" fill="white" stroke="#c92a2a" stroke-width="0.35"/>')
        s.append(f'<circle cx="{hx}" cy="{-hy}" r="2" fill="none" stroke="#c92a2a" stroke-width="0.12" stroke-dasharray="0.5,0.3"/>')
    legend = []
    for i, c in enumerate(cands):
        rot, dx, dy = (float(v) for v in c.split(",")[:3])
        f = c.split(",")
        label = f[3] if len(f) > 3 else f"{chr(65 + i)}"
        moved = None
        if len(f) > 5:  # relocated T5 diode keep-out centre (T5 frame)
            mx_, my_ = float(f[4]), float(f[5])
            moved = rp.place(affinity.translate(diode(), mx_ - rp.DIODE[0], my_ - rp.DIODE[1]), k5)
        col = COLORS[i % len(COLORS)]
        place = lambda g: rp.place(pose(g, rot, dx, dy), k5)
        H, C, B = place(eh), place(ec), place(eb)
        gx, gy = local_to_global(k5, dx, dy)
        kd = {t: 2 * Point(gx, gy).distance(g) for t, g in (("choc", choc), ("mx", mx))}
        env = unary_union([H, C, B])
        grown = grown_outline(outline, keys, parts, env)
        if grown.area - outline.area > 1:
            s.append(path(grown.difference(outline), col, col, 0.15, 'fill-opacity="0.12" stroke-dasharray="1,0.6"'))
        if moved is not None:
            s.append(path(moved, col, col, 0.2, 'fill-opacity="0.35" stroke-dasharray="0.6,0.3"'))
        s.append(path(B, col, col, 0.25, 'fill-opacity="0.12"'))
        s.append(path(C, col, col, 0.08, 'fill-opacity="0.6"'))
        s.append(path(H, "white", col, 0.08))
        s.append(f'<circle cx="{gx:.3f}" cy="{-gy:.3f}" r="9" fill="none" stroke="{col}" stroke-width="0.35"/>')
        s.append(f'<circle cx="{gx:.3f}" cy="{-gy:.3f}" r="{kd["choc"] / 2:.3f}" fill="none" stroke="{col}" '
                 'stroke-width="0.2" stroke-dasharray="0.8,0.5"/>')
        s.append(f'<circle cx="{gx:.3f}" cy="{-gy:.3f}" r="0.5" fill="{col}"/>')
        s.append(f'<text x="{gx + 1:.2f}" y="{-gy - 1:.2f}" font-size="2.2" font-weight="bold" fill="{col}">{label}</text>')
        legend.append((col, f"{label}: shaft {dx:+.2f} E / {dy:+.2f} N of T5 centre (T5 frame), EC11 rot {rot:.0f}°"))
        legend.append((None, (f"T5 diode moved to ({mx_:+.1f}, {my_:+.2f}) (dashed); " if moved is not None else "")
                       + f"max knob Choc {kd['choc']:.1f} / MX {kd['mx']:.1f} mm; "
                       f"outline +{grown.bounds[2] - outline.bounds[2]:.1f} mm east (shaded)"))
    k = keys[T5]
    s.append(f'<text x="{k["x"]:.2f}" y="{-k["y"] + 0.8:.2f}" font-size="1.8" text-anchor="middle" fill="#2b8a3e">T5</text>')
    k = keys["thumb_fan_t4_thumb"]
    s.append(f'<text x="{k["x"]:.2f}" y="{-k["y"] + 0.8:.2f}" font-size="1.8" text-anchor="middle" fill="#2b8a3e">T4</text>')
    k = keys["matrix_c7_bottom"]
    s.append(f'<text x="{k["x"]:.2f}" y="{-k["y"] + 0.8:.2f}" font-size="1.8" text-anchor="middle" fill="#2b8a3e">C7</text>')
    minx, miny, maxx, maxy = ZOOM
    w, title_h, leg_h = maxx - minx, 7, 6 + 2.6 * (len(legend) + 3)
    h = maxy - miny
    s = [f'<clipPath id="z"><rect x="{minx}" y="{-maxy}" width="{maxx - minx}" height="{maxy - miny}"/></clipPath>',
         '<g clip-path="url(#z)">'] + s + ['</g>']
    s.append(f'<text x="{minx + 1}" y="{-maxy - 2.5}" font-size="2.2" font-weight="bold">Stock EC11 offset from T5 '
                f'(T5 frame: east +x, north +y)</text>')
    ly = -miny + 4
    notes = legend + [("#e67700", "Orange: universal switch pads (both faces); white: NPTH; blue: THT diode keep-out"),
                      ("#868e96", "Grey: Choc caps 17.5 × 16.5 (solid), MX 18 × 18 (dashed); green: switch 14 × 14"),
                      ("#7048e8", "Solid circle: 18 mm knob; dashed: max knob (touches nearest Choc cap); red: M2 holes")]
    for i, (col, text) in enumerate(notes):
        if col:
            s.append(f'<rect x="{minx + 1}" y="{ly + i * 2.6 - 1.4}" width="3" height="1.6" fill="{col}" fill-opacity="0.5"/>')
        s.append(f'<text x="{minx + 5}" y="{ly + i * 2.6}" font-size="1.45">{text}</text>')
    vb = (minx, -maxy - title_h, w, h + title_h + leg_h)
    scale = 16
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}" '
           f'width="{vb[2] * scale:.0f}" height="{vb[3] * scale:.0f}" font-family="Helvetica, Arial, sans-serif">'
           f'<rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="white"/>' + "".join(s) + "</svg>")
    with open(out, "w") as f:
        f.write(svg)
    print(f"size {vb[2] * scale:.0f}x{vb[3] * scale:.0f}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2:])
