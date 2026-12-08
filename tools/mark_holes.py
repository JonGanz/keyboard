"""Draw the NPTH mounting holes (red ring + cross) into a kicad-cli SVG export, which does not show them.

Usage: tools/mark_holes.py board.kicad_pcb out.svg [--mirror]
The export uses --page-size-mode 2 (page = Edge.Cuts bounding box plus half the line width, 0.075 mm), so board
coordinates map to the page by a plain offset (mirrored in X for the back view). Holes: footprints named
*mounting_hole_npth*, drill read from the footprint.
"""
import re
import sys

EDGE_HALF_WIDTH = 0.075


def main(pcb_path, svg_path, mirror):
    with open(pcb_path) as f:
        pcb = f.read()
    xs, ys = [], []
    # Ergogen writes one-line gr_lines, KiCad saves multi-line ones with a stroke and a quoted layer.
    for m in re.finditer(r"\(gr_line\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)(?:(?!\(gr_|\(footprint ).)*?\(layer \"?Edge\.Cuts\"?\)", pcb, re.S):
        xs += [float(m[1]), float(m[3])]
        ys += [float(m[2]), float(m[4])]
    if not xs:
        raise SystemExit("no Edge.Cuts lines found")
    minx, maxx, miny = min(xs) - EDGE_HALF_WIDTH, max(xs) + EDGE_HALF_WIDTH, min(ys) - EDGE_HALF_WIDTH
    marks = []
    for block in pcb.split("(footprint ")[1:]:
        if "mounting_hole_npth" not in block.split("\n", 1)[0]:
            continue
        x, y = (float(v) for v in re.search(r"\(at ([-\d.]+) ([-\d.]+)", block).groups())
        radius = float(re.search(r"\(drill ([\d.]+)\)", block)[1]) / 2
        px, py = (maxx - x if mirror else x - minx), y - miny
        marks.append(f'<circle cx="{px:.4f}" cy="{py:.4f}" r="{radius}" fill="white" stroke="#E00000" stroke-width="0.25"/>'
                     f'<path d="M{px - radius - 0.6:.4f} {py:.4f}H{px + radius + 0.6:.4f}M{px:.4f} {py - radius - 0.6:.4f}'
                     f'V{py + radius + 0.6:.4f}" stroke="#E00000" stroke-width="0.15"/>')
    with open(svg_path) as f:
        svg = f.read()
    with open(svg_path, "w") as f:
        f.write(svg.replace("</svg>", "<g>" + "".join(marks) + "</g>\n</svg>"))
    print(f"marked {len(marks)} mounting holes in {svg_path}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], "--mirror" in sys.argv[3:])
