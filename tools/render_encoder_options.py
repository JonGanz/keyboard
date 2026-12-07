"""Encoder location options (EC11, optional on wired builds), drawn over the approved placement.

Usage: .venv/bin/python tools/render_encoder_options.py build/main/points/points.yaml docs/img/encoder-options.svg
Needs shapely + pyyaml (.venv). Positions and knob limits from the encoder study (2026-12-07):
max knob = largest diameter that just touches a neighbouring Choc keycap; plan knobs <= PLAN_KNOB.
"""
import sys

from shapely.geometry import box
from shapely.ops import unary_union

from render_placement import EDGE, PARTS, ROUND, SWITCH, U, board_outline, load_points, place, rect

PLAN_KNOB = 18.0
EC11_BODY = 12.0
# number: (point name or fixed (x, y), max knob mm (Choc), title, note)
OPTIONS = {
    1: ((133.35, 21.43), 20.8, "Dedicated, 1U east of C7", "stock EC11, tabs soldered; outline +9 mm east"),
    2: ("thumb_fan_top_t5_thumb", 21.6, "Shared with T5", "bent legs; lose T5 when fitted"),
    3: ("matrix_c7_bottom", 20.8, "Shared with C7 bottom", "bent legs; in typing path"),
}
COLOR = "#7048e8"


def centre(where, keys):
    if isinstance(where, str):
        p = keys[where]
        return round(p["x"], 2), round(p["y"], 2), p["r"]
    return where[0], where[1], 0.0


def main(points_path, svg_path):
    keys, parts = load_points(points_path)
    outline = board_outline(keys, parts)
    x1, y1 = OPTIONS[1][0]
    grown = unary_union([outline, box(x1 - U / 2, y1 - U / 2, x1 + U / 2, y1 + U / 2).buffer(EDGE, join_style="mitre")])
    grown = grown.buffer(4, join_style="mitre").buffer(-4, join_style="mitre").buffer(-ROUND).buffer(ROUND)
    for n, (where, knob, title, _) in OPTIONS.items():
        print(f"Option {n} {title}: centre {centre(where, keys)}, max knob {knob} mm")
    print(f"Outline width: {outline.bounds[2] - outline.bounds[0]:.1f} mm, with option 1: "
          f"{grown.bounds[2] - grown.bounds[0]:.1f} mm")
    write_svg(keys, parts, outline, grown, svg_path)


def write_svg(keys, parts, outline, grown, path):
    minx, miny, maxx, maxy = grown.bounds
    pad, legend_h = 6, 34
    vb = (minx - pad, -(maxy + pad + 8), maxx - minx + 2 * pad, maxy - miny + 2 * pad + 8 + legend_h)

    def d(g):
        out = []
        for poly in getattr(g, "geoms", [g]):
            for ring in [poly.exterior, *poly.interiors]:
                out.append("M " + " L ".join(f"{x:.2f},{-y:.2f}" for x, y in ring.coords) + " Z")
        return " ".join(out)

    svg = [f'<path d="{d(grown)}" fill="#f3f0ff" stroke="{COLOR}" stroke-width="0.35" stroke-dasharray="1.5,1"/>',
           f'<path d="{d(outline)}" fill="#f8f9fa" stroke="#212529" stroke-width="0.4"/>']
    for k in keys.values():
        svg.append(f'<path d="{d(place(box(-8.75, -8.25, 8.75, 8.25), k))}" fill="none" stroke="#ced4da" '
                   'stroke-width="0.25"/>')
        svg.append(f'<path d="{d(place(box(-SWITCH / 2, -SWITCH / 2, SWITCH / 2, SWITCH / 2), k))}" fill="white" '
                   'stroke="#2b8a3e" stroke-width="0.3"/>')
    for name, p in parts.items():
        if PARTS[name][2] == "top":
            svg.append(f'<path d="{d(rect(p, *PARTS[name][:2]))}" fill="#e8590c" fill-opacity="0.2" '
                       'stroke="#e8590c" stroke-width="0.25"/>')
    for n, (where, knob, title, note) in OPTIONS.items():
        x, y, r = centre(where, keys)
        body = place(box(-EC11_BODY / 2, -EC11_BODY / 2, EC11_BODY / 2, EC11_BODY / 2), {"x": x, "y": y, "r": r})
        svg.append(f'<path d="{d(body)}" fill="{COLOR}" fill-opacity="0.15" stroke="{COLOR}" stroke-width="0.3"/>')
        svg.append(f'<circle cx="{x:.2f}" cy="{-y:.2f}" r="{PLAN_KNOB / 2}" fill="none" stroke="{COLOR}" '
                   'stroke-width="0.5"/>')
        svg.append(f'<circle cx="{x:.2f}" cy="{-y:.2f}" r="{knob / 2}" fill="none" stroke="{COLOR}" '
                   'stroke-width="0.25" stroke-dasharray="0.8,0.6"/>')
        svg.append(f'<circle cx="{x:.2f}" cy="{-y:.2f}" r="3.2" fill="{COLOR}"/>')
        svg.append(f'<text x="{x:.2f}" y="{-y + 1.5:.2f}" font-size="4" font-weight="bold" text-anchor="middle" '
                   f'fill="white">{n}</text>')
    svg.append(f'<text x="{minx:.2f}" y="{-(maxy + pad + 2):.2f}" font-size="3.4" font-weight="bold">'
               'EC11 encoder location options (left half, top view; optional, wired builds)</text>')
    ly = -(miny - pad) + 4
    lines = [f"{n}. {title}: max knob {knob} mm; {note}" for n, (_, knob, title, note) in OPTIONS.items()]
    lines += [f"Solid circle: planned knob {PLAN_KNOB:.0f} mm. Dashed circle: max knob (touches a Choc keycap).",
              "Filled square: EC11 body 12 × 12. Dashed purple outline: board grown for option 1.",
              "Grey: Choc keycaps 17.5 × 16.5. Orange: approved top-face parts."]
    for i, text in enumerate(lines):
        svg.append(f'<text x="{minx:.2f}" y="{ly + i * 4:.2f}" font-size="2.6">{text}</text>')
    scale = 10
    with open(path, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]:.2f} {vb[1]:.2f} {vb[2]:.2f} {vb[3]:.2f}" '
                f'width="{vb[2] * scale:.0f}" height="{vb[3] * scale:.0f}" font-family="Helvetica, Arial, sans-serif">'
                f'<rect x="{vb[0]:.2f}" y="{vb[1]:.2f}" width="{vb[2]:.2f}" height="{vb[3]:.2f}" fill="white"/>'
                + "".join(svg) + "</svg>")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
