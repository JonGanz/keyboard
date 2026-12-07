"""Render an annotated SVG of the left-half key layout from layout/keys_left.csv.

Usage: python3 tools/render_layout_diagram.py layout/keys_left.csv docs/img/layout-annotated.svg
Highlights the two drawing anomalies: column 7 X offset and thumb rotation.
"""
import csv
import sys

CAP = 18.0
CUT = 14.0
GRID_COL7_X = 48.36 + 6 * 19.05
HIGHLIGHT = "#e8590c"
NORMAL = "#1c7ed6"


def column_labels(keys):
    xs = sorted({round(k["x"], 1) for k in keys if k["rot"] == 0 and k["y"] < 125})
    return [(x, i + 1) for i, x in enumerate(xs)]


def key_group(k, color, label=""):
    x, y, rot = k["x"], k["y"], -k["rot"]
    return (
        f'<g transform="translate({x:.2f},{y:.2f}) rotate({rot:.1f})">'
        f'<rect x="{-CAP/2}" y="{-CAP/2}" width="{CAP}" height="{CAP}" rx="1.5" fill="#f1f3f5" stroke="#adb5bd" stroke-width="0.3"/>'
        f'<rect x="{-CUT/2}" y="{-CUT/2}" width="{CUT}" height="{CUT}" fill="none" stroke="{color}" stroke-width="0.5"/>'
        f'<text y="1.5" font-size="4" text-anchor="middle" fill="{color}" transform="rotate({-rot:.1f})">{label}</text></g>'
    )


def load(csv_path):
    with open(csv_path) as f:
        return [
            {"x": float(r["svg_x_mm"]), "y": float(r["svg_y_mm"]), "rot": float(r["ergogen_rot_deg"])}
            for r in csv.DictReader(f)
        ]


def main(csv_path, out_path):
    keys = load(csv_path)
    cols = column_labels(keys)
    thumbs = sorted([k for k in keys if k["y"] > 125], key=lambda k: k["x"])
    parts = []
    for k in keys:
        if k in thumbs:
            i = thumbs.index(k) + 1
            color = HIGHLIGHT if abs(k["rot"]) > 20 else NORMAL
            parts.append(key_group(k, color, f"T{i}"))
        else:
            color = HIGHLIGHT if abs(k["x"] - GRID_COL7_X) < 1 else NORMAL
            parts.append(key_group(k, color))
    for x, n in cols:
        color = HIGHLIGHT if n == 7 else "#495057"
        parts.append(f'<text x="{x}" y="44" font-size="5" font-weight="bold" text-anchor="middle" fill="{color}">C{n}</text>')
    parts.append('<text x="40" y="34" font-size="5" fill="#212529">Left half, top view. C = column, T = thumb key.</text>')

    # Column 7 callout with 50x zoom inset
    zx, zy, zs = 205, 60, 50.0
    dx = (114.40 - 114.30) * zs
    parts.append(f'<line x1="172" y1="99" x2="{zx}" y2="{zy + 20}" stroke="{HIGHLIGHT}" stroke-width="0.3" stroke-dasharray="1,1"/>')
    parts.append(f'<rect x="{zx}" y="{zy}" width="92" height="58" fill="#fff4e6" stroke="{HIGHLIGHT}" stroke-width="0.4"/>')
    parts.append(f'<text x="{zx + 3}" y="{zy + 7}" font-size="3.6" font-weight="bold">Issue 1: column 7 (C7) X position</text>')
    parts.append(f'<line x1="{zx + 30}" y1="{zy + 14}" x2="{zx + 30}" y2="{zy + 38}" stroke="#2b8a3e" stroke-width="0.6"/>')
    parts.append(f'<line x1="{zx + 30 + dx}" y1="{zy + 14}" x2="{zx + 30 + dx}" y2="{zy + 38}" stroke="{HIGHLIGHT}" stroke-width="0.6"/>')
    parts.append(f'<text x="{zx + 28}" y="{zy + 42}" font-size="2.8" text-anchor="end" fill="#2b8a3e">grid: 6 × 19.05 mm</text>')
    parts.append(f'<text x="{zx + 32 + dx}" y="{zy + 42}" font-size="2.8" fill="{HIGHLIGHT}">as drawn</text>')
    parts.append(f'<text x="{zx + 3}" y="{zy + 49}" font-size="3">Drawn 0.11 mm right of grid (shown 50× zoom).</text>')
    parts.append(f'<text x="{zx + 3}" y="{zy + 54}" font-size="3">Fix: move C7 left 0.11 mm (C6–C7 cap gap 1.16 → 1.05 mm).</text>')

    # Thumb callout
    tx, ty = 205, 130
    parts.append(f'<line x1="170" y1="142" x2="{tx}" y2="{ty + 20}" stroke="{HIGHLIGHT}" stroke-width="0.3" stroke-dasharray="1,1"/>')
    parts.append(f'<rect x="{tx}" y="{ty}" width="92" height="40" fill="#fff4e6" stroke="{HIGHLIGHT}" stroke-width="0.4"/>')
    parts.append(f'<text x="{tx + 3}" y="{ty + 7}" font-size="3.6" font-weight="bold">Issue 2: thumb keys T4, T5 angle</text>')
    parts.append(f'<text x="{tx + 3}" y="{ty + 14}" font-size="3">Measured 30.1°, likely meant 30°.</text>')
    parts.append(f'<text x="{tx + 3}" y="{ty + 20}" font-size="3">Fix: rotate 0.1° back. Keycap corner moves 0.02 mm.</text>')
    parts.append(f'<text x="{tx + 3}" y="{ty + 26}" font-size="3">T3 is 15° (exact). T1, T2 are 0°.</text>')
    parts.append(f'<text x="{tx + 3}" y="{ty + 34}" font-size="3" fill="#495057">Both changes are below 3D-print/PCB tolerance.</text>')

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="25 25 277 160" width="1385" height="800" '
        'font-family="Helvetica, Arial, sans-serif"><rect x="25" y="25" width="277" height="160" fill="white"/>'
        + "".join(parts) + "</svg>"
    )
    with open(out_path, "w") as f:
        f.write(svg)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
