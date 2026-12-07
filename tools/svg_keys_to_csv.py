"""Convert path points dumped by extract-svg-paths.html into key/hole CSVs.

Usage: python3 tools/svg_keys_to_csv.py raw.json layout/
Ergogen frame: origin = left col1 bottom-row key centre, y up, rotation CCW+.
"""
import csv
import json
import math
import sys

KEY_STROKE = "#159dd9"
HOLE_STROKE = "#c62027"


def dedupe(items):
    seen, out = set(), []
    for item in items:
        sig = (round(item[0], 1), round(item[1], 1))
        if sig not in seen:
            seen.add(sig)
            out.append(item)
    return out


def min_area_rect(pts):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    best = None
    for tenth in range(0, 900):
        t = math.radians(tenth / 10)
        c, s = math.cos(t), math.sin(t)
        us = [(x - cx) * c + (y - cy) * s for x, y in pts]
        vs = [-(x - cx) * s + (y - cy) * c for x, y in pts]
        area = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or area < best[0]:
            mu, mv = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
            angle = tenth / 10 if tenth < 450 else tenth / 10 - 90
            best = (area, cx + mu * c - mv * s, cy + mu * s + mv * c, max(us) - min(us), angle)
    return best[1:]


def main(raw_path, out_dir):
    data = json.load(open(raw_path))
    keys, holes = [], []
    for path in data:
        x, y, size, angle = min_area_rect(path["pts"])
        if path["c"] == KEY_STROKE:
            keys.append((x, y, angle))
        elif path["c"] == HOLE_STROKE:
            holes.append((x, y, size))
    keys, holes = dedupe(keys), dedupe(holes)
    ox, oy = min(k[0] for k in keys), max(k[1] for k in keys if k[2] == 0 and k[0] < 50)
    keys.sort(key=lambda k: (round(k[0]), round(k[1])))
    with open(f"{out_dir}/keys_left.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["svg_x_mm", "svg_y_mm", "ergogen_x_mm", "ergogen_y_mm", "ergogen_rot_deg"])
        for x, y, a in keys:
            w.writerow([f"{x:.2f}", f"{y:.2f}", f"{x - ox:.2f}", f"{oy - y:.2f}", f"{(-a) + 0.0:.1f}"])
    with open(f"{out_dir}/holes_left.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["svg_x_mm", "svg_y_mm", "ergogen_x_mm", "ergogen_y_mm", "diameter_mm"])
        for x, y, d in sorted(holes):
            w.writerow([f"{x:.2f}", f"{y:.2f}", f"{x - ox:.2f}", f"{oy - y:.2f}", f"{d:.1f}"])
    print(f"{len(keys)} keys, {len(holes)} holes")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
