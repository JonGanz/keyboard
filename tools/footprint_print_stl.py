"""Printable fit-test plate from footprints on a .kicad_pcb: holes cut through, pads engraved.

Usage: .venv/bin/python tools/footprint_print_stl.py build/test-footprint/pcbs/test.kicad_pcb out.stl
           [--refs S1,S3,PWR1] [--thickness 1.6] [--hole-comp 0.15] [--pad-depth 0.3] [--svg preview.svg]
Needs shapely + manifold3d (.venv). The plate covers each key footprint's 19.05 mm cell plus 1.5 mm, and
each other footprint's pads plus 3 mm. A key footprint has a round centre hole of at least 3 mm.
Top face of the STL = PCB front (F.Cu pads, arrow pointing to the MX pins); bottom face = PCB back (B.Cu pads).
--hole-comp widens every hole by that many mm, since FDM prints holes undersize.
"""
import math
import struct
import sys

import manifold3d as m3d
import numpy as np
from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from pcb_clearance_check import read_pads

CELL = 19.05
KEY_CENTRE_MIN_DIAMETER = 3.0
MARGIN = 1.5
PART_MARGIN = 3.0
ARROW = Polygon([(-0.9, 0), (0.9, 0), (0, -1.6)])  # points north (y down)


def arg(args, name, default):
    return args[args.index(name) + 1] if name in args else default


def cross_section(geom):
    sections = []
    for poly in getattr(geom, "geoms", [geom]):
        if poly.is_empty:
            continue
        rings = [np.array(poly.exterior.coords[:-1])] + [np.array(r.coords[:-1]) for r in poly.interiors]
        sections.append(m3d.CrossSection(rings, m3d.FillRule.EvenOdd))
    return m3d.CrossSection.batch_boolean(sections, m3d.OpType.Add) if sections else m3d.CrossSection()


def key_centres(pads, refs):
    """Centre hole of each key footprint (largest round hole, at least KEY_CENTRE_MIN_DIAMETER)."""
    centres = {}
    for ref in refs:
        own = [p for p in pads if p["fp"] == ref and p["radius"]]
        if not own:
            continue
        centre = max(own, key=lambda p: p["radius"])
        if 2 * centre["radius"] >= KEY_CENTRE_MIN_DIAMETER:
            centres[ref] = (centre["x"], centre["y"])
    return centres


def part_area(pads, ref):
    """Bounding box of a non-key footprint's pads and holes, plus PART_MARGIN."""
    geoms = [g for p in pads if p["fp"] == ref for g in [*p["copper"].values(), p["hole"]] if g is not None]
    return box(*unary_union(geoms).bounds).buffer(PART_MARGIN, join_style="mitre")


def main(pcb_path, stl_path, args):
    refs = arg(args, "--refs", "S1,S3,PWR1").split(",")
    thickness = float(arg(args, "--thickness", 1.6))
    hole_comp = float(arg(args, "--hole-comp", 0.15))
    pad_depth = float(arg(args, "--pad-depth", 0.3))
    if not 0 < pad_depth < thickness / 2:
        raise SystemExit("--pad-depth must be between 0 and half the thickness")

    pads = [p for p in read_pads(pcb_path) if p["fp"] in refs]
    missing = set(refs) - {p["fp"] for p in pads}
    if missing:
        raise SystemExit(f"footprints not found: {', '.join(sorted(missing))}")
    centres = key_centres(pads, refs)
    if not centres:
        raise SystemExit("no key footprint among --refs; the plate needs at least one")

    plate = unary_union([box(x - CELL / 2, y - CELL / 2, x + CELL / 2, y + CELL / 2) for x, y in centres.values()])
    plate = plate.buffer(MARGIN, join_style="mitre")
    plate = unary_union([plate, *(part_area(pads, ref) for ref in refs if ref not in centres)])
    if plate.geom_type != "Polygon":
        raise SystemExit("footprints do not form one connected plate; pick refs that touch")
    holes = unary_union([p["hole"].buffer(hole_comp / 2, quad_segs=32) for p in pads if p["hole"] is not None])
    back = unary_union([p["copper"]["B.Cu"] for p in pads if "B.Cu" in p["copper"]]).difference(holes)
    front = unary_union([p["copper"]["F.Cu"] for p in pads if "F.Cu" in p["copper"]]).difference(holes)
    _, miny, _, _ = plate.bounds
    xs = sorted(x for x, _ in centres.values())
    arrow_x = (xs[0] + xs[1]) / 2 if len(xs) > 1 else xs[0]
    front = front.union(affinity.translate(ARROW, arrow_x, miny + 2.2))

    def flip(g):  # PCB y down -> model y up
        return affinity.scale(g, 1, -1, origin=(0, 0))

    eps = 0.01
    body = m3d.Manifold.extrude(cross_section(flip(plate.difference(holes))), thickness)
    body -= m3d.Manifold.extrude(cross_section(flip(back)), pad_depth + eps).translate((0, 0, -eps))
    body -= m3d.Manifold.extrude(cross_section(flip(front)), pad_depth + eps).translate((0, 0, thickness - pad_depth))
    write_stl(body.to_mesh(), stl_path)

    w = plate.bounds[2] - plate.bounds[0]
    h = plate.bounds[3] - plate.bounds[1]
    print(f"{stl_path}: {len(refs)} footprints, plate {w:.1f} x {h:.1f} x {thickness} mm, "
          f"volume {body.volume():.0f} mm3, genus {body.genus()}")
    svg = arg(args, "--svg", None)
    if svg:
        write_svg(plate, holes, front, back, svg)


def write_stl(mesh, path):
    verts = np.asarray(mesh.vert_properties)[:, :3]
    tris = np.asarray(mesh.tri_verts)
    with open(path, "wb") as f:
        f.write(b"fit-test plate".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        for a, b, c in verts[tris]:
            n = np.cross(b - a, c - a)
            n = n / (np.linalg.norm(n) or 1)
            f.write(struct.pack("<12fH", *n, *a, *b, *c, 0))


def write_svg(plate, holes, front, back, path):
    """Two panels: top face (front) and bottom face seen from below (back, mirrored)."""
    minx, miny, maxx, maxy = plate.bounds
    w, h = maxx - minx, maxy - miny
    gap = 4

    def path_d(g):
        d = []
        for poly in getattr(g, "geoms", [g]):
            for ring in [poly.exterior, *poly.interiors]:
                d.append("M " + " L ".join(f"{x:.3f},{y:.3f}" for x, y in ring.coords) + " Z")
        return " ".join(d)

    def panel(pads, color, title, mirror, dx):
        def t(g):
            g = affinity.scale(g, -1, 1, origin=((minx + maxx) / 2, 0)) if mirror else g
            return affinity.translate(g, dx - minx, 3 - miny)
        return (f'<path d="{path_d(t(plate))}" fill="#dee2e6" stroke="#495057" stroke-width="0.1"/>'
                f'<path d="{path_d(t(pads))}" fill="{color}" fill-opacity="0.7"/>'
                f'<path d="{path_d(t(holes))}" fill="white" stroke="#212529" stroke-width="0.08"/>'
                f'<text x="{dx + w / 2:.2f}" y="1.8" font-size="1.6" text-anchor="middle" '
                f'font-family="Helvetica, Arial, sans-serif">{title}</text>')

    tw, th = 2 * w + gap, h + 4
    body = (panel(front, "#e8590c", "Top face = PCB front (F.Cu)", False, 0)
            + panel(back, "#1c7ed6", "Bottom face, seen from below = PCB back (B.Cu)", True, w + gap))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {tw:.2f} {th:.2f}" width="{tw * 25:.0f}" '
           f'height="{th * 25:.0f}"><rect width="{tw}" height="{th}" fill="white"/>{body}</svg>')
    with open(path, "w") as f:
        f.write(svg)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
