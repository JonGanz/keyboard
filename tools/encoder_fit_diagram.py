"""Annotated top-view diagram of the encoder fit-test plate (build/print/encoder-fit-test.stl).

Usage: .venv/bin/python tools/encoder_fit_diagram.py build/main/pcbs/main.kicad_pcb docs/img/encoder-fit-diagram.svg
           [--refs S31,RE1,D31,JUG1,MH1] [--encoder RE1] [--key S31]
Draws what each hole of the plate belongs to (EC11 terminals and tabs, the T5 key holes that stay unused when the encoder is
fitted, diode, strip header, mounting hole) with the EC11 body outline and shaft, in the PCB frame (north up, east right) as
seen from the top face (PCB front). Then convert to PNG with headless Chromium (see CLAUDE.md).
"""
import sys

from shapely.geometry import Point, box
from shapely.ops import unary_union

from footprint_print_stl import CELL, MARGIN, arg, key_centres, part_area
from pcb_clearance_check import read_pads

SCALE = 22  # px per mm
PANEL_W = 330  # px of the legend column
EC11_BODY_HALF = (6.0, 5.9)  # x, y half size in the board frame (footprint Dwgs.User rectangle 11.8 x 12, turned 90 deg)
SHAFT_DIAMETER = 6.0
COLORS = {"encoder": "#1c7ed6", "key": "#868e96", "diode": "#2f9e44", "header": "#e8590c", "mount": "#9c36b5"}
FONT = 'font-family="Helvetica, Arial, sans-serif"'


def kind_of(ref, encoder, key):
    if ref == encoder:
        return "encoder"
    if ref == key:
        return "key"
    if ref.startswith("D"):
        return "diode"
    if ref.startswith("JUG"):
        return "header"
    return "mount"


def path_d(geom, tx):
    parts = []
    for poly in getattr(geom, "geoms", [geom]):
        for ring in [poly.exterior, *poly.interiors]:
            parts.append("M " + " L ".join(f"{tx(x, y)[0]:.1f},{tx(x, y)[1]:.1f}" for x, y in ring.coords) + " Z")
    return " ".join(parts)


def text(x, y, content, size=13, weight="normal", color="#212529", anchor="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}" {FONT}>{content}</text>'


def main(pcb_path, svg_path, args):
    refs = arg(args, "--refs", "S31,RE1,D31,JUG1,MH1").split(",")
    encoder = arg(args, "--encoder", "RE1")
    key = arg(args, "--key", "S31")
    pads = [p for p in read_pads(pcb_path) if p["fp"] in refs]
    missing = set(refs) - {p["fp"] for p in pads}
    if missing:
        raise SystemExit(f"footprints not found: {', '.join(sorted(missing))}")
    centres = key_centres(pads, refs)
    if key not in centres or encoder not in {p["fp"] for p in pads}:
        raise SystemExit("key and encoder footprints must be in --refs")
    plate = unary_union([box(x - CELL / 2, y - CELL / 2, x + CELL / 2, y + CELL / 2) for x, y in centres.values()])
    plate = unary_union([plate.buffer(MARGIN, join_style="mitre"), *(part_area(pads, r) for r in refs if r not in centres)])
    minx, miny, maxx, maxy = plate.bounds
    pad = 40

    def tx(x, y):
        return pad + (x - minx) * SCALE, pad + 20 + (y - miny) * SCALE

    height = int((maxy - miny) * SCALE + 2 * pad + 20)
    width = int((maxx - minx) * SCALE + 2 * pad + PANEL_W)
    out = [f'<rect width="{width}" height="{height}" fill="white"/>',
           text(pad, 28, "Encoder fit-test plate, top face (PCB front), north up, east right", 16, "bold"),
           f'<path d="{path_d(plate, tx)}" fill="#f1f3f5" stroke="#495057" stroke-width="1.5"/>']

    ec = [p for p in pads if p["fp"] == encoder]
    tabs = [p for p in ec if not p["num"]]  # the two unnamed pads are the mounting tabs, centred on the footprint origin
    if len(tabs) != 2:
        raise SystemExit(f"{encoder}: expected 2 mounting tab pads, found {len(tabs)}")
    cx = sum(p["x"] for p in tabs) / 2
    cy = sum(p["y"] for p in tabs) / 2
    # EC11 body and shaft
    x0, y0 = tx(cx - EC11_BODY_HALF[0], cy - EC11_BODY_HALF[1])
    x1, y1 = tx(cx + EC11_BODY_HALF[0], cy + EC11_BODY_HALF[1])
    out.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="#d0ebff" fill-opacity="0.55" '
               f'stroke="#1c7ed6" stroke-width="2" stroke-dasharray="7 4"/>')
    sx, sy = tx(cx, cy)
    out.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{SHAFT_DIAMETER / 2 * SCALE:.1f}" fill="#a5d8ff" stroke="#1c7ed6" stroke-width="1.5"/>')
    out.append(text(sx, sy + 4, "EC11", 14, "bold", "#1864ab", "middle"))
    out.append(text(sx, sy + 20, "body + shaft", 11, "normal", "#1864ab", "middle"))

    # holes by owner
    for p in pads:
        if p["hole"] is None:
            continue
        color = COLORS[kind_of(p["fp"], encoder, key)]
        out.append(f'<path d="{path_d(p["hole"], tx)}" fill="white" stroke="{color}" stroke-width="2"/>')

    # EC11 pad labels
    ec_pad_labels = {"A": "A", "B": "B", "C": "C", "S1": "S1", "S2": "S2"}
    for p in ec:
        label = ec_pad_labels.get(p["num"])
        px, py = tx(p["x"], p["y"])
        if label:
            side = 1 if p["x"] > cx else -1
            out.append(text(px + side * 22, py + 4, f'{label}', 13, "bold", "#1864ab", "middle"))
            out.append(text(px + side * 22, py + 17, p["net"] or "", 9, "normal", "#495057", "middle"))
        elif not p["num"]:
            side = 1 if p["y"] > cy else -1
            out.append(text(px + 36, py + 4, "tab", 12, "bold", "#1864ab"))

    # other owners
    for p in pads:
        px, py = tx(p["x"], p["y"])
        if p["fp"] == "MH1" and p["hole"] is not None:
            out.append(text(px + 20, py + 4, "MH1 (M2 hole)", 12, "bold", COLORS["mount"]))
    jug = [p for p in pads if p["fp"] == "JUG1"]
    if jug:
        jx, jy = tx(jug[0]["x"], jug[0]["y"])
        out.append(text(jx - 14, jy - 14, "JUG1 strip header", 12, "bold", COLORS["header"], "middle"))
    diode = [p for p in pads if p["fp"].startswith("D")]
    if diode:
        dx, dy = tx(sum(p["x"] for p in diode) / len(diode), sum(p["y"] for p in diode) / len(diode))
        out.append(text(dx + 22, dy - 14, "D31 diode", 12, "bold", COLORS["diode"]))
    kx, ky = tx(*centres[key])
    out.append(text(kx, ky + 190, f"{key} = T5 key holes", 12, "bold", COLORS["key"], "middle"))
    out.append(text(kx, ky + 204, "unused when the encoder is fitted", 11, "normal", COLORS["key"], "middle"))

    # legend column
    lx = pad + (maxx - minx) * SCALE + 30
    ly = pad + 30
    legend = [
        ("encoder", "EC11 terminals and tabs (blue)", "5 oval slots for the terminals: A B C on the east side, S1 S2 on the west side; 2 oval slots for the metal mounting tabs, north and south."),
        ("key", "T5 key holes (grey)", "Left over from the key footprint. Ignore them: the encoder replaces the T5 switch."),
        ("diode", "Diode holes (green)", "D31, the diode of the T5 key. Not used by the encoder."),
        ("header", "Strip header holes (orange)", "Three pin holes of JUG1, beside the encoder."),
        ("mount", "Mounting hole (purple)", "MH1, 2.2 mm M2 hole."),
    ]
    out.append(text(lx, ly, "What each hole is", 14, "bold"))
    ly += 22
    for kind, title, body in legend:
        out.append(f'<rect x="{lx}" y="{ly - 11}" width="12" height="12" fill="white" stroke="{COLORS[kind]}" stroke-width="2"/>')
        out.append(text(lx + 20, ly, title, 12, "bold"))
        words, line, lines = body.split(), "", []
        for w in words:
            if len(line) + len(w) > 42:
                lines.append(line)
                line = ""
            line += w + " "
        lines.append(line)
        for i, ln in enumerate(lines):
            out.append(text(lx + 20, ly + 15 * (i + 1), ln.strip(), 11, "normal", "#495057"))
        ly += 15 * (len(lines) + 1) + 14
    ly += 6
    out.append(text(lx, ly, "How to test", 14, "bold"))
    steps = [
        "1. Push an EC11 into the plate from this (top) face, shaft up: five terminals into the five slots, both tabs into the tab slots.",
        "2. The body should sit flat on the plate with no force.",
        "3. Optional: flip the plate and push the EC11 in from the bottom face (shaft down). It should fit the same way, the three-terminal side still on the east edge of the plate.",
        "4. Report: terminals too tight or loose, tabs too tight or loose.",
    ]
    ly += 20
    for step in steps:
        words, line, lines = step.split(), "", []
        for w in words:
            if len(line) + len(w) > 46:
                lines.append(line)
                line = ""
            line += w + " "
        lines.append(line)
        for i, ln in enumerate(lines):
            out.append(text(lx, ly + 15 * i, ln.strip(), 11, "normal", "#343a40"))
        ly += 15 * len(lines) + 6

    with open(svg_path, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">{"".join(out)}</svg>')
    print(f"{svg_path}: {width} x {height} px")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
