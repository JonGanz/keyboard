"""Phase 2 check: Ergogen points vs the measured layout, plus keycap overlap.

Usage: .venv/bin/python tools/check_points.py build/main/points/points.yaml layout/keys_left.csv [--svg out.svg]
Needs shapely + pyyaml (.venv). Run `npx ergogen ergogen -o build/main -d --clean` first (-d writes points.yaml).

1. Position: every measured key must have an Ergogen point within POS_TOL mm and ROT_TOL degrees.
   Snapped keys (decision 5) move about 0.1 mm / 0.1°, inside the tolerance.
2. Keycaps: one rectangle per point for each cap profile in CAPS, rotated with the key.
   Fails if two caps overlap; warns if the gap between two caps is below MIN_GAP.
Exit code 1 on any failure. Optional SVG overlays the points and caps on original.svg.
"""
import csv
import math
import sys

import yaml
from shapely import affinity
from shapely.geometry import box

POS_TOL = 0.15  # mm
ROT_TOL = 0.25  # degrees
MIN_GAP = 0.5  # mm between neighbouring caps; less is tight for wobble and print/PCB tolerance
# Cap footprint (width along the row, height along the column), mm
CAPS = {
    "Choc v1 (Kailh)": (17.5, 16.5),
    "Choc MBK": (17.5, 17.5),
    "MX": (18.0, 18.0),
}
SVG_ORIGIN = (48.36, 120.89)  # original.svg position of Ergogen (0, 0): column 1, bottom row
SWITCH = 14.0


def cap_shape(point, size):
    w, h = size
    shape = affinity.rotate(box(-w / 2, -h / 2, w / 2, h / 2), point["r"], origin=(0, 0))
    return affinity.translate(shape, point["x"], point["y"])


def check_caps(points):
    """Per cap profile: (minimum gap, [(gap, name_a, name_b)] below MIN_GAP)."""
    results = {}
    for profile, size in CAPS.items():
        shapes = {name: cap_shape(p, size) for name, p in points.items()}
        names = sorted(shapes)
        minimum, close = math.inf, []
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                sa, sb = shapes[a], shapes[b]
                gap = -sa.intersection(sb).area if sa.intersects(sb) else sa.distance(sb)
                minimum = min(minimum, gap)
                if gap < MIN_GAP:
                    close.append((gap, a, b))
        results[profile] = (minimum, sorted(close))
    return results


def check_positions(points, measured):
    """Match each measured key to its nearest point. Returns [(name, distance, rotation diff, measured)]."""
    matches = []
    unused = set(points)
    for m in measured:
        name = min(unused, key=lambda n: math.dist((points[n]["x"], points[n]["y"]), (m["x"], m["y"])))
        unused.discard(name)
        p = points[name]
        matches.append((name, math.dist((p["x"], p["y"]), (m["x"], m["y"])), p["r"] - m["r"], m))
    return matches, sorted(unused)


def label(colrow):
    """c3_home -> c3_home; t1_thumb -> T1."""
    return colrow.split("_")[0].upper() if colrow.endswith("_thumb") else colrow


def load_measured(path):
    with open(path) as f:
        return [{"x": float(r["ergogen_x_mm"]), "y": float(r["ergogen_y_mm"]), "r": float(r["ergogen_rot_deg"])}
                for r in csv.DictReader(f)]


def load_points(path):
    with open(path) as f:
        raw = yaml.safe_load(f)
    return {name: {"x": float(p["x"]), "y": float(p["y"]), "r": float(p["r"]), "label": label(p["meta"]["colrow"])}
            for name, p in raw.items() if not name.startswith("ctrl_")}  # ctrl_*: non-key parts



def main(points_path, csv_path, svg_path=None):
    points = load_points(points_path)
    measured = load_measured(csv_path)
    failed = False

    matches, extra = check_positions(points, measured)
    print(f"Positions: {len(points)} points, {len(measured)} measured keys")
    if len(points) != len(measured) or extra:
        failed = True
        print(f"  FAIL count mismatch; unmatched points: {', '.join(extra) or '-'}")
    for name, dist, drot, m in sorted(matches, key=lambda t: -t[1]):
        bad = dist > POS_TOL or abs(drot) > ROT_TOL
        failed |= bad
        if bad or dist > 0.02 or abs(drot) > 0.02:
            print(f"  {'FAIL' if bad else 'moved'} {name}: {dist:.3f} mm, {drot:+.2f}° vs measured")
    print(f"  max move {max(t[1] for t in matches):.3f} mm (limit {POS_TOL}), "
          f"max turn {max(abs(t[2]) for t in matches):.2f}° (limit {ROT_TOL})")

    caps = check_caps(points)
    print(f"Keycaps (warn below {MIN_GAP} mm gap, fail on overlap):")
    for profile, (minimum, close) in caps.items():
        print(f"  {profile} {CAPS[profile][0]} x {CAPS[profile][1]}: min gap {minimum:.2f} mm")
        for gap, a, b in close:
            failed |= gap < 0
            print(f"    {'FAIL overlap' if gap < 0 else 'tight'} {a} <-> {b}: {gap:.2f} mm")

    if svg_path:
        write_svg(points, caps, svg_path)
    return 1 if failed else 0


def write_svg(points, caps, path):
    """Overlay on original.svg (mm, y down). Path to original.svg is relative to docs/img/."""
    ox, oy = SVG_ORIGIN
    profile_style = {"Choc v1 (Kailh)": "#1c7ed6", "MX": "#868e96"}
    flagged = {n for _, close in caps.values() for gap, a, b in close for n in (a, b)}
    parts = ['<image href="../../original.svg" x="0" y="0" width="210" height="297" opacity="0.35"/>']
    for name, p in points.items():
        transform = f'translate({ox + p["x"]:.3f},{oy - p["y"]:.3f}) rotate({-p["r"]:.3f})'
        group = [f'<rect x="{-SWITCH / 2}" y="{-SWITCH / 2}" width="{SWITCH}" height="{SWITCH}" fill="none" '
                 f'stroke="#2b8a3e" stroke-width="0.35"/>']
        for profile, color in profile_style.items():
            w, h = CAPS[profile]
            dash = ' stroke-dasharray="1,0.7"' if profile == "MX" else ""
            stroke = "#e03131" if name in flagged else color
            group.append(f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="1" fill="none" '
                         f'stroke="{stroke}" stroke-width="0.3"{dash}/>')
        group.append(f'<text y="0.9" font-size="2.4" text-anchor="middle" fill="#212529" '
                     f'transform="rotate({p["r"]:.3f})">{p["label"]}</text>')
        parts.append(f'<g transform="{transform}">{"".join(group)}</g>')
    legend = [("#2b8a3e", "", "Switch 14 x 14 at Ergogen point"),
              ("#1c7ed6", "", "Choc v1 cap 17.5 x 16.5"),
              ("#868e96", ' stroke-dasharray="1,0.7"', "MX cap 18 x 18"),
              ("#e03131", "", f"Cap gap below {MIN_GAP} mm"),
              ("#adb5bd", "", "original.svg plate and MX cutouts (faded)")]
    for i, (color, dash, text) in enumerate(legend):
        y = 176 + i * 4
        parts.append(f'<rect x="36" y="{y - 2.4}" width="5" height="3" fill="none" stroke="{color}" stroke-width="0.4"{dash}/>')
        parts.append(f'<text x="43" y="{y}" font-size="2.8">{text}</text>')
    parts.append('<text x="36" y="38" font-size="3.6" font-weight="bold">Phase 2: Ergogen points over original layout '
                 '(left half, top view)</text>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           'viewBox="32 32 150 166" width="1500" height="1660" font-family="Helvetica, Arial, sans-serif">'
           '<rect x="32" y="32" width="150" height="166" fill="white"/>' + "".join(parts) + "</svg>")
    with open(path, "w") as f:
        f.write(svg)


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) < 2:
        raise SystemExit(__doc__)
    svg = args[args.index("--svg") + 1] if "--svg" in args else None
    sys.exit(main(args[0], args[1], svg))
