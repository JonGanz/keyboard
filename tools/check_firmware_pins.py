"""Cross-check the ZMK shield against layout/pin_map.yaml, docs/pin-map.md and layout/keys_left.csv.

Usage: .venv/bin/python tools/check_firmware_pins.py [firmware/zmk-config]
Needs pyyaml (.venv). Checks, for both halves:
  matrix      row-gpios (ROW1..ROW5) and col-gpios (COL1..COL7) in jong_left/right.overlay equal the controller pin
              of that net on that half (net side from pin_map.yaml, per-half pin from the table in pin-map.md)
  led         jong_led_*: led-red/green/blue = LED_R / LED_G / LED_B pins
  encoder     jong_encoder_*: left a/b = LED_R/LED_G, right swapped (plan polarity table); polarity vs led overlay
  transform   generated jong-layout.dtsi: key count, RC(row, col) of every key vs the CSV-derived names and the pin map
              (rows num/top/home/bottom/thumb = ROW1..ROW5, c1..c7 = COL1..COL7, T1..T5 = COL3..COL7), right col-offset 7
  keymap      every layer has 62 bindings in rows of 12 / 12 / 14 / 14 / 10
Exit code 1 on any failure.
"""
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_zmk_layout as layout  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FAILS = []
LAYER_ROWS = [12, 12, 14, 14, 10]
ROW_NETS = ["ROW1", "ROW2", "ROW3", "ROW4", "ROW5"]
COL_NETS = [f"COL{i}" for i in range(1, 8)]
ROW_OF = {"num": "ROW1", "top": "ROW2", "home": "ROW3", "bottom": "ROW4"}


def check(ok, text):
    print(("  ok   " if ok else "  FAIL ") + text)
    if not ok:
        FAILS.append(text)


def check_encoder(shield, half, exp):
    text = read(shield / f"jong_encoder_{half}.overlay")
    a, b = gpio_list(text, "a-gpios"), gpio_list(text, "b-gpios")
    red, green = exp["LED_R"], exp["LED_G"]
    want = ([red], [green]) if half == "left" else ([green], [red])  # right: terminals swapped by the flipped footprint
    check((a, b) == want, f"encoder {half}: a {a} b {b} == {want}")
    check(read(shield / f"jong_encoder_{half}.conf").count("CONFIG_EC11=y") == 1, f"encoder {half}: CONFIG_EC11=y")


def check_keymap(path):
    text = strip_comments(read(path))
    layers = re.findall(r"(?<![-\w])bindings\s*=\s*<[ \t]*\n(.*?)>;", text, re.S)
    check(len(layers) == 7, f"keymap: 7 layers found ({len(layers)})")
    for n, body in enumerate(layers):
        lines = [ln for ln in body.splitlines() if ln.strip()]
        counts = [len(re.findall(r"&\w+|\bTH_\w+|\bNUMPAD_TOGGLE", ln)) for ln in lines]
        check(counts == LAYER_ROWS, f"keymap layer {n}: row counts {counts}")
        check(not any(re.search(r"&(kp|mo|tog)\s*(&|$)", ln) for ln in lines), f"keymap layer {n}: no empty parameters")


def check_led(shield, half, exp):
    text = strip_comments(read(shield / f"jong_led_{half}.overlay"))
    for color, net in (("red", "LED_R"), ("green", "LED_G"), ("blue", "LED_B")):
        m = re.search(rf"led_{color}\s*:\s*led_{color}\s*\{{\s*gpios\s*=\s*<&gpio(\d)\s+(\d+)", text)
        got = (int(m.group(1)), int(m.group(2))) if m else None
        check(got == exp[net], f"led {half}: {color} {got} == {net} {exp[net]}")


def check_matrix(shield, half, exp):
    text = read(shield / f"jong_{half}.overlay")
    for prop, nets in (("row-gpios", ROW_NETS), ("col-gpios", COL_NETS)):
        got = gpio_list(text, prop)
        want = [exp[n] for n in nets]
        check(got == want, f"{prop} {half}: {got} == {want}")
    check(len(set(sum((gpio_list(text, p) for p in ("row-gpios", "col-gpios")), []))) == 12, f"matrix {half}: 12 distinct pins")
    check(("col-offset = <7>" in text) == (half == "right"), f"col-offset only on the right half ({half})")


def check_transform(shield, pin_map):
    keys = layout.build_keys(layout.DEFAULT_CSV, 100)
    check(len(keys) == 62, f"layout: {len(keys)} keys")
    text = read(shield / "jong-layout.dtsi")
    rcs = [(int(a), int(b)) for a, b in re.findall(r"RC\((\d+),(\d+)\)", text)]
    want = [(k["row"], k["col"] + (7 if k["half"] == "R" else 0)) for k in keys]
    check(rcs == want, "jong-layout.dtsi: RC() list equals the generator output (regenerate if this fails)")
    check(len(set(rcs)) == len(rcs), "transform: no duplicate matrix positions")
    row_index = {v: int(v[3:]) - 1 for v in pin_map["rows"].values()}
    col_index = {k: int(v[3:]) - 1 for k, v in pin_map["cols"].items()}
    bad = []
    for k in keys:
        name = k["name"]
        if name.startswith("T"):
            exp_rc = (row_index[pin_map["rows"]["thumb"]], col_index[name.lower()])
        else:
            col, rowname = name.split("_")
            exp_rc = (row_index[pin_map["rows"][rowname]], col_index[col])
        if (k["row"], k["col"]) != exp_rc:
            bad.append((name, (k["row"], k["col"]), exp_rc))
    check(not bad, f"transform vs pin_map.yaml rows/cols (mismatches: {bad})")
    per_half = {h: {(k["row"], k["col"]) for k in keys if k["half"] == h} for h in "LR"}
    check(per_half["L"] == per_half["R"] and len(per_half["L"]) == 31, "both halves use the same 31 matrix cells")
    check(text.count("key_physical_attrs") == 62, "physical layout: 62 keys")


def expected_pins(pin_map, table):
    """Return {half: {net: (port, pin)}} from the yaml (net sides) and the md table (pins per half)."""
    result = {"left": {}, "right": {}}
    for index, (_, _, west_net, east_net) in enumerate(pin_map["controller"]):
        row = table.get(index + 1)
        if row is None:
            continue
        for half, west_col, east_col in (("left", "west_left", "east_left"), ("right", "west_right", "east_right")):
            for net, col in ((west_net, west_col), (east_net, east_col)):
                if row[col] is not None:
                    result[half][net] = row[col]
    return result


def gpio_list(text, prop):
    """Return [(port, pin), ...] of `prop = < ... ;` in order; comments stripped first."""
    text = strip_comments(text)
    m = re.search(rf"\b{re.escape(prop)}\s*=([^;]*);", text)
    if not m:
        return None
    return [(int(a), int(b)) for a, b in re.findall(r"<&gpio(\d)\s+(\d+)", m.group(1))]


def main():
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "firmware" / "zmk-config"
    shield = base / "boards" / "shields" / "jong"
    pin_map = yaml.safe_load((ROOT / "layout" / "pin_map.yaml").read_text())
    expected = expected_pins(pin_map, parse_table(ROOT / "docs" / "pin-map.md"))
    for half in ("left", "right"):
        print(f"{half} half")
        check_matrix(shield, half, expected[half])
        check_led(shield, half, expected[half])
        check_encoder(shield, half, expected[half])
    check_transform(shield, pin_map)
    check_keymap(base / "config" / "jong.keymap")
    print(f"{len(FAILS)} failure(s)")
    sys.exit(1 if FAILS else 0)


def parse_pin(cell):
    m = re.search(r"P(\d)\.(\d+)", cell)
    return (int(m.group(1)), int(m.group(2))) if m else None


def parse_table(path):
    """Return {row number: {west_left, west_right, east_left, east_right: (port, pin) or None}} from pin-map.md."""
    table = {}
    for line in read(path).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 7 or not cells[0].isdigit():
            continue
        table[int(cells[0])] = dict(zip(("west_left", "west_right", "east_left", "east_right"),
                                        (parse_pin(c) for c in cells[2:6])))
    if len(table) != 12:
        sys.exit(f"{path}: expected 12 table rows, got {len(table)}")
    return table


def read(path):
    if not Path(path).is_file():
        sys.exit(f"missing file: {path}")
    return Path(path).read_text()


def strip_comments(text):
    return re.sub(r"//[^\n]*", "", re.sub(r"/\*.*?\*/", "", text, flags=re.S))


if __name__ == "__main__":
    main()
