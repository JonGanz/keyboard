"""Compare the Ergogen board outline (DXF) with the approved outline of tools/render_placement.py.

Usage: .venv/bin/python tools/check_outline.py build/main/points/points.yaml build/main/outlines/board.dxf
Needs shapely + pyyaml (.venv). Prints size, area, symmetric-difference area and Hausdorff distance
between the two polygons. Exit code 1 if the Hausdorff distance exceeds MAX_DEVIATION.
"""
import math
import os
import sys

from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_placement as rp  # noqa: E402

MAX_DEVIATION = 0.5  # mm
ARC_STEP = 2.0  # degrees per arc segment


def dxf_outline(path):
    """LINE and ARC entities of an Ergogen DXF as one polygon (largest ring, holes ignored)."""
    with open(path) as f:
        lines = [line.strip() for line in f]
    pairs = list(zip(lines[0::2], lines[1::2]))
    entities, current = [], None
    for code, value in pairs:
        if code == "0":
            current = {"type": value, "codes": {}} if value in ("LINE", "ARC") else None
            if current:
                entities.append(current)
        elif current is not None:
            try:
                current["codes"].setdefault(int(code), float(value))
            except ValueError:  # layer / line type names
                pass
    segments = []
    for e in entities:
        c = e["codes"]
        if e["type"] == "LINE":
            segments.append(LineString([(c[10], c[20]), (c[11], c[21])]))
        else:
            start, end = c[50], c[51]
            if end <= start:
                end += 360
            steps = max(2, math.ceil((end - start) / ARC_STEP))
            segments.append(LineString([
                (c[10] + c[40] * math.cos(math.radians(start + (end - start) * i / steps)),
                 c[20] + c[40] * math.sin(math.radians(start + (end - start) * i / steps)))
                for i in range(steps + 1)]))
    polygons = list(polygonize(unary_union(segments)))
    return max(polygons, key=lambda p: p.area)


def main(points_path, dxf_path):
    keys, parts, _ = rp.load_points(points_path)
    reference = rp.board_outline(keys, parts)
    actual = dxf_outline(dxf_path)
    minx, miny, maxx, maxy = actual.bounds
    hausdorff = actual.hausdorff_distance(reference)
    print(f"Ergogen outline {maxx - minx:.2f} x {maxy - miny:.2f} mm, area {actual.area:.1f} mm2")
    print(f"render_placement outline area {reference.area:.1f} mm2")
    print(f"symmetric difference {actual.symmetric_difference(reference).area:.2f} mm2, Hausdorff {hausdorff:.3f} mm")
    return 0 if hausdorff <= MAX_DEVIATION else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
