"""Write the approved board outline into ergogen/config.yaml as an Ergogen polygon.

Usage: .venv/bin/python tools/gen_outline.py build/main/points/points.yaml ergogen/config.yaml
Needs shapely + pyyaml (.venv). The outline comes from render_placement.board_outline() (key cells + part bodies
+ 1 mm, notches closed, 2 mm convex corners) with the corner arcs as ARC_SEGMENTS per quarter turn.
Why not Ergogen operations: makerjs unions of touching shapes and its inward offset (needed for the notch
closing and the corner rounding) return broken or empty shapes on this layout.
Replaces the block between the BEGIN/END markers in the config (appends it if missing). Re-run after any change
to the points or to PARTS in render_placement.py; tools/check_outline.py verifies the result.
"""
import os
import sys

from shapely.geometry import Polygon
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_placement as rp  # noqa: E402

ARC_SEGMENTS = 6  # per quarter turn: sagitta 0.017 mm at the 2 mm corner radius
BEGIN = "# BEGIN generated outline (tools/gen_outline.py; do not edit)"
END = "# END generated outline"


def outline_polygon(points_path):
    keys, parts, _ = rp.load_points(points_path)
    shape = rp.board_outline(keys, parts)
    # same recipe as rp.board_outline, but the final rounding with ARC_SEGMENTS per quarter turn
    cells = [rp.rect(k, rp.U, rp.U) for k in keys.values()]
    on_board = [rp.rect(p, *rp.PARTS[n][:2]) for n, p in parts.items() if rp.PARTS[n][2] != "battery"]
    grown = unary_union(cells + on_board).buffer(rp.EDGE, join_style="mitre")
    closed = grown.buffer(4, join_style="mitre").buffer(-4, join_style="mitre")
    rounded = (closed.buffer(-rp.ROUND, quad_segs=ARC_SEGMENTS)
               .buffer(rp.ROUND, quad_segs=ARC_SEGMENTS)).simplify(0.001)
    if not isinstance(rounded, Polygon) or rounded.interiors or abs(rounded.area - shape.area) > 5:
        raise SystemExit("outline is not a single simple polygon, or differs from render_placement")
    return list(rounded.exterior.coords)[:-1]


def block(coords):
    lines = [BEGIN,
             "outlines:",
             "  board:",
             "    - what: polygon",
             "      points:"]
    # Ergogen polygon points chain: each shift is relative to the previous vertex (rounded absolute values
    # are differenced, so rounding errors do not accumulate)
    lines.append("      # each vertex is a shift from the previous one, starting at the origin")
    previous = (0.0, 0.0)
    for x, y in coords:
        x, y = round(x, 3), round(y, 3)
        lines.append(f"        - {{shift: [{x - previous[0]:.3f}, {y - previous[1]:.3f}]}}")
        previous = (x, y)
    lines.append(END)
    return "\n".join(lines) + "\n"


def main(points_path, config_path):
    coords = outline_polygon(points_path)
    with open(config_path) as f:
        text = f.read()
    if BEGIN in text:
        head, rest = text.split(BEGIN, 1)
        tail = rest.split(END, 1)[1].lstrip("\n")
        text = head + block(coords) + tail
    else:
        text = text.rstrip("\n") + "\n" + block(coords)
    with open(config_path, "w") as f:
        f.write(text)
    print(f"wrote {len(coords)} outline vertices to {config_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
