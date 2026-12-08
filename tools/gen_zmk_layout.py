"""Generate the ZMK physical layout and matrix transform from layout/keys_left.csv.

Usage: .venv/bin/python tools/gen_zmk_layout.py [--csv layout/keys_left.csv]
           [--out firmware/zmk-config/boards/shields/jong/jong-layout.dtsi] [--gap 100]

Output: one dtsi with `physical_layout0` (62 keys, both halves) and `default_transform` (5 rows x 14 columns; the right
overlay sets `col-offset = <7>`). Key order = ZMK key position order, row-major like the QMK layout:
  num, top, home, bottom rows: left c1..c7 (west to east), then right c7..c1; last the thumb row: left T1..T5, right T5..T1.
Naming and matrix (layout/pin_map.yaml): a column's keys are ranked top to bottom (4 keys: num, top, home, bottom;
c7 has 2: home, bottom); thumbs are the keys with ergogen y < 0 sorted by x (T1..T5). Row = ROW1..ROW5 (num, top, home,
bottom, thumb); column c1..c7 = COL1..COL7; thumbs T1..T5 = COL3..COL7.
Units: 100 = 1 u = 19.05 mm. Rotation: centi-degrees, clockwise positive (the CSV is CCW positive, y up).
The right half is the mirror image of the left half (reversible board), `--gap` (centi-u) apart: ASSUMPTION, only
affects the ZMK Studio picture.
"""
import argparse
import csv
import sys
from pathlib import Path

PITCH_MM = 19.05
ROWS = ["num", "top", "home", "bottom"]
THUMB_ROW = 4
THUMB_COLS = [2, 3, 4, 5, 6]  # T1..T5 -> COL3..COL7 (0-based)
EXPECTED_COLUMN_SIZES = [4, 4, 4, 4, 4, 4, 2]
EXPECTED_THUMBS = 5
KEY_SIZE = 100
REQUIRED_FIELDS = ["svg_x_mm", "svg_y_mm", "ergogen_x_mm", "ergogen_y_mm", "ergogen_rot_deg"]
ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CSV = ROOT / "layout" / "keys_left.csv"
DEFAULT_OUT = ROOT / "firmware" / "zmk-config" / "boards" / "shields" / "jong" / "jong-layout.dtsi"


def assign_names(rows):
    """Return left-half keys as dicts: name, row, col, cx, cy (centi-u, y down, not yet shifted), rot (centi-deg)."""
    thumbs = sorted((r for r in rows if r["ey"] < 0), key=lambda r: r["ex"])
    columns = {}
    for r in rows:
        if r["ey"] >= 0:
            columns.setdefault(round(r["ex"], 1), []).append(r)
    columns = [sorted(col, key=lambda r: -r["ey"]) for _, col in sorted(columns.items())]
    sizes = [len(c) for c in columns]
    if sizes != EXPECTED_COLUMN_SIZES or len(thumbs) != EXPECTED_THUMBS:
        sys.exit(f"unexpected key structure: column sizes {sizes}, thumbs {len(thumbs)}")
    keys = []
    for ci, col in enumerate(columns):
        names = ROWS if len(col) == len(ROWS) else ROWS[2:]
        for name, r in zip(names, col):
            keys.append(make_key(f"c{ci + 1}_{name}", ROWS.index(name), ci, r))
    for ti, r in enumerate(thumbs):
        keys.append(make_key(f"T{ti + 1}", THUMB_ROW, THUMB_COLS[ti], r))
    return keys




def build_keys(csv_path, gap):
    """Return the 62 keys (left and right) in ZMK position order, geometry normalised to centi-u from (0, 0)."""
    left = assign_names(read_csv(csv_path))
    min_x = min(k["x"] for k in left)
    min_y = min(k["y"] for k in left)
    for k in left:
        k["x"] = round((k["x"] - min_x) / PITCH_MM * 100 + KEY_SIZE / 2)
        k["y"] = round((k["y"] - min_y) / PITCH_MM * 100 + KEY_SIZE / 2)
        k["rot"] = round(k["rot"] * 100)
        k["half"] = "L"
    axis = max(k["x"] for k in left) + KEY_SIZE / 2 + gap / 2
    right = [mirror_key(k, axis) for k in left]
    return order_keys(left, right)


def main():
    args = parse_args()
    keys = build_keys(args.csv, args.gap)
    write_output(args.out, render_layout(keys) + "\n" + render_transform(keys))
    print(f"wrote {args.out} ({len(keys)} keys)")


def make_key(name, row, col, r):
    return {"name": name, "row": row, "col": col, "x": r["sx"], "y": r["sy"], "rot": -r["rot"]}


def mirror_key(key, axis):
    return {**key, "half": "R", "x": round(2 * axis - key["x"]), "rot": -key["rot"]}


def order_keys(left, right):
    def order(half_keys, reverse_cols):
        out = []
        for row in range(THUMB_ROW + 1):
            row_keys = sorted((k for k in half_keys if k["row"] == row), key=lambda k: k["col"])
            out.append(row_keys[::-1] if reverse_cols else row_keys)
        return out

    lrows, rrows = order(left, False), order(right, True)
    return [k for lr, rr in zip(lrows, rrows) for k in lr + rr]


def parse_args():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    p.add_argument("--gap", type=int, default=100, help="gap between the halves, centi-u (assumption)")
    args = p.parse_args()
    if not args.csv.is_file():
        p.error(f"CSV not found: {args.csv}")
    if not 0 <= args.gap <= 2000:
        p.error("--gap must be 0..2000")
    return args


def read_csv(path):
    """Read the CSV; every numeric field is validated (missing or non-numeric values abort)."""
    rows = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_FIELDS if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"{path}: missing columns {missing}")
        for n, row in enumerate(reader, start=2):
            try:
                rows.append({"sx": float(row["svg_x_mm"]), "sy": float(row["svg_y_mm"]),
                             "ex": float(row["ergogen_x_mm"]), "ey": float(row["ergogen_y_mm"]),
                             "rot": float(row["ergogen_rot_deg"])})
            except (TypeError, ValueError):
                sys.exit(f"{path}:{n}: non-numeric value")
    if not rows:
        sys.exit(f"{path}: no keys")
    return rows


def render_layout(keys):
    lines = [
        "/* GENERATED by tools/gen_zmk_layout.py from layout/keys_left.csv. Do not edit; regenerate.",
        " * Key position order (ZMK keymap order, 0-based):"]
    for i, k in enumerate(keys):
        lines.append(f" *   {i:2d}  {k['half']} {k['name']:10s} matrix row {k['row']} col {k['col']}")
    lines += [" */", "", "#include <dt-bindings/zmk/matrix_transform.h>", "#include <physical_layouts.dtsi>", "",
              "/ {", "    physical_layout0: physical_layout_0 {",
              '        compatible = "zmk,physical-layout";', '        display-name = "jong";',
              "        kscan = <&kscan0>;", "        transform = <&default_transform>;", "        keys"]
    for i, k in enumerate(keys):
        rot = f"({k['rot']})" if k["rot"] < 0 else k["rot"]  # dtc needs parentheses around negatives
        if k["rot"]:
            attrs = f"{KEY_SIZE} {KEY_SIZE} {k['x'] - KEY_SIZE // 2} {k['y'] - KEY_SIZE // 2} {rot} {k['x']} {k['y']}"
        else:
            attrs = f"{KEY_SIZE} {KEY_SIZE} {k['x'] - KEY_SIZE // 2} {k['y'] - KEY_SIZE // 2} 0 0 0"
        lines.append(f"            {'=' if i == 0 else ','} <&key_physical_attrs {attrs}>  /* {i} {k['half']} {k['name']} */")
    lines += ["            ;", "    };", "};"]
    return "\n".join(lines) + "\n"


def render_transform(keys):
    rc = []
    for k in keys:
        rc.append(f"RC({k['row']},{k['col'] + (7 if k['half'] == 'R' else 0)})")
    lines = ["/ {", "    default_transform: keymap_transform_0 {", '        compatible = "zmk,matrix-transform";',
             "        columns = <14>;", "        rows = <5>;", "        map = <"]
    for i in range(0, len(rc), 7):
        lines.append("            " + " ".join(rc[i:i + 7]))
    lines += ["        >;", "    };", "};"]
    return "\n".join(lines) + "\n"


def write_output(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


if __name__ == "__main__":
    main()
