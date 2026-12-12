"""Generate the QMK bring-up keyboard (left half, wired Pro Micro, bare test keymap) from the design sources.

Usage: .venv/bin/python tools/gen_qmk_bringup.py [points.yaml] [pin_map.yaml] [out_dir]
Inputs:  build/main/points/points.yaml (key positions and row/col nets), layout/pin_map.yaml (net -> pin, LEFT half).
Outputs: <out>/keyboard.json, <out>/keymaps/default/keymap.json, docs table of key -> (row, col, keycode) on stdout.
Matrix: COL2ROW, rows ROW1..ROW5, cols COL1..COL7. Key order: columns west to east, rows top to bottom, thumbs last.
"""
import json
import os
import re
import sys

import yaml

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
points_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build/main/points/points.yaml")
pin_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "layout/pin_map.yaml")
out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "firmware/qmk/keyboards/jong_bringup")

pins = {}
for west, east, wnet, enet in yaml.safe_load(open(pin_path))["controller"]:
    pins[wnet], pins[enet] = west, east  # left half: module on the front face, jumpers straight
rows = [f"ROW{i}" for i in range(1, 6)]
cols = [f"COL{i}" for i in range(1, 8)]

keys = []
for name, pt in yaml.safe_load(open(points_path)).items():
    m = pt["meta"]
    if name.startswith("ctrl_") or "row_net" not in m:
        continue
    keys.append((m["colrow"], pt["x"], pt["y"], rows.index(m["row_net"]), cols.index(m["col_net"])))
assert len(keys) == 31, len(keys)
order = {"num": 0, "top": 1, "home": 2, "bottom": 3, "thumb": 4}
keys.sort(key=lambda k: (k[0].startswith("t"), int(re.match(r"[ct](\d)", k[0]).group(1)), order[k[0].split("_")[1]]))
x0 = min(k[1] for k in keys)
y1 = max(k[2] for k in keys)
codes = [f"KC_{c}" for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"] + ["KC_1", "KC_2", "KC_3", "KC_4", "KC_5"]
layout = [{"matrix": [r, c], "x": round((x - x0) / 19.05, 2), "y": round((y1 - y) / 19.05, 2)} for _, x, y, r, c in keys]

kb = {
    "keyboard_name": "jong bringup (left, wired)",
    "manufacturer": "jong",
    "maintainer": "JonGanz",
    "processor": "atmega32u4",
    "bootloader": "caterina",
    "usb": {"vid": "0xFEED", "pid": "0x0001", "device_version": "0.0.1"},
    "diode_direction": "COL2ROW",
    "matrix_pins": {"cols": [pins[c] for c in cols], "rows": [pins[r] for r in rows]},
    "features": {"bootmagic": True, "command": False, "console": True, "extrakey": True, "mousekey": False, "nkro": False},
    "layouts": {"LAYOUT": {"layout": layout}},
}
os.makedirs(os.path.join(out, "keymaps/default"), exist_ok=True)
json.dump(kb, open(os.path.join(out, "keyboard.json"), "w"), indent=4)
json.dump({"keyboard": "jong_bringup", "keymap": "default", "layout": "LAYOUT", "layers": [codes]},
          open(os.path.join(out, "keymaps/default/keymap.json"), "w"), indent=4)
print("| key | row | col | sends |\n|---|---|---|---|")
for (n, _, _, r, c), kc in zip(keys, codes):
    print(f"| {n} | {rows[r]} | {cols[c]} | {kc[3:]} |")
