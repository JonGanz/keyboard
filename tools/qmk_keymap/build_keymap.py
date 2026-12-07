#!/usr/bin/env python3
"""Parse the QMK keymap.c of handwired/dowhiletrue and emit:
  - keymap.yaml               tool-neutral description
  - drawer/info.json          QMK-style physical layout from Ergogen points.yaml
  - drawer/keymap-drawer.yaml keymap-drawer input (layers + key-name layer)

Usage: build_keymap.py KEYMAP_C POINTS_YAML OUT_DIR
Only reads the QMK source as text; nothing from the cloned repo is executed.
"""
import json
import re
import sys
from pathlib import Path

import yaml

U = 19.05
MIRROR_AXIS_U = 7.3  # right half = left mirrored around this x (key units)

SOURCE = {
    "repo": "https://github.com/JonGanz/qmk_firmware",
    "branch": "keyboard/jong",
    "commit": "7ba194f77a42e225b0831366068eca6860a490ae",
    "commits_ahead_of_upstream": [
        "c90b5163e7 2022-04-17 added my own keyboard",
        "7ba194f77a 2022-04-17 added readme update so I remember how to build it",
    ],
    "keyboard_path": "keyboards/handwired/dowhiletrue",
    "keymap_path": "keyboards/handwired/dowhiletrue/keymaps/default/keymap.c",
    "layout_macro": "LAYOUT_6x6 (keyboards/handwired/dowhiletrue/dowhiletrue.h)",
    "build": "qmk flash -kb handwired/dowhiletrue -km default",
}

# QMK LAYOUT_6x6 argument order -> (our key name, QMK matrix [row, col], note).
# Matrix positions from the LAYOUT_6x6 macro body in dowhiletrue.h.
LEFT = (
    [(f"L0{c}", f"c{c+1}_num", [0, c]) for c in range(6)]
    + [(f"L1{c}", f"c{c+1}_top", [1, c]) for c in range(6)]
    + [(f"L2{c}", f"c{c+1}_home", [2, c]) for c in range(6)] + [("L26", "c7_home", [4, 5])]
    + [(f"L3{c}", f"c{c+1}_bottom", [3, c]) for c in range(6)] + [("L36", "c7_bottom", [5, 5])]
    + [("L40", "t5", [5, 4])]
    + [("L50", "t1", [5, 0]), ("L51", "t2", [5, 1]), ("L52", "t3", [5, 2]), ("L53", "t4", [5, 3])]
)
RIGHT = (
    [(f"R0{c}", f"c{6-c}_num", [6, c]) for c in range(6)]
    + [(f"R1{c}", f"c{6-c}_top", [7, c]) for c in range(6)]
    + [("R20", "c7_home", [11, 0])] + [(f"R2{c}", f"c{7-c}_home", [8, c - 1]) for c in range(1, 7)]
    + [("R30", "c7_bottom", [10, 0])] + [(f"R3{c}", f"c{7-c}_bottom", [9, c - 1]) for c in range(1, 7)]
    + [("R40", "t5", [10, 1])]
    + [("R50", "t4", [10, 2]), ("R51", "t3", [10, 3]), ("R52", "t2", [10, 4]), ("R53", "t1", [10, 5])]
)
# LAYOUT_6x6 interleaves halves per row; this is the real argument order.
LAYOUT_ORDER = (
    LEFT[0:6] + RIGHT[0:6] + LEFT[6:12] + RIGHT[6:12] + LEFT[12:19] + RIGHT[12:19]
    + LEFT[19:26] + RIGHT[19:26] + LEFT[26:27] + RIGHT[26:27] + LEFT[27:31] + RIGHT[27:31]
)
THUMB_NOTE = ("thumb order inferred from geometry: QMK L50-L53 = 4-key row (T1-T4, outer->inner), "
              "L40 = single key above the inner end (T5); right side mirrored. Confirm on the board.")

LAYERS = [
    ("BASE", 0, "default", "QWERTY with number row; thumbs Ctrl/Alt/LOWER/RAISE (L), Ctrl/Space/Enter (R)"),
    ("RAISE", 1, "MO(1) hold: left T4", "F1-F9, Pause; nav cluster on right (arrows, Home/End, PgUp/PgDn)"),
    ("LOWER", 2, "MO(2) hold: left T3", "symbols (!@#$%&*), F10-F12, _ + - =, brackets/braces/parens, ` ~, Del"),
    ("GAME", 3, "TG(3): right c7_home", "gaming overlay: left thumbs become Ctrl/Space/Alt/Enter (no LOWER/RAISE)"),
]
HELD = {"RAISE": [("left", "t4")], "LOWER": [("left", "t3")], "GAME": [("right", "c7_home")]}

CUSTOM = {
    "LCBRC": ("{", "custom: SEND_STRING(\"{\")"), "RCBRC": ("}", "custom: SEND_STRING(\"}\")"),
    "CK_EXC": ("!", "custom: SEND_STRING(\"!\")"), "CK_AT": ("@", "custom: SEND_STRING(\"@\")"),
    "CK_HASH": ("#", "custom: SEND_STRING(\"#\")"), "CK_DOLLAR": ("$", "custom: SEND_STRING(\"$\")"),
    "CK_PERC": ("%", "custom: SEND_STRING(\"%\")"), "CK_AMP": ("&", "custom: SEND_STRING(\"&\")"),
    "CK_AST": ("*", "custom: SEND_STRING(\"*\")"),
}
LABELS = {
    "KC_ESC": "Esc", "KC_TAB": "Tab", "KC_BSPC": "Bksp", "KC_BSLASH": "\\", "KC_DEL": "Del",
    "KC_SCLN": ";", "KC_QUOT": "'", "KC_COMM": ",", "KC_DOT": ".", "KC_SLSH": "/",
    "KC_LSFT": "Shift", "KC_RSHIFT": "Shift", "KC_LGUI": "Gui", "KC_LCTRL": "Ctrl", "KC_LALT": "Alt",
    "KC_SPC": "Space", "KC_ENTER": "Enter", "KC_PAUSE": "Pause",
    "KC_PGUP": "PgUp", "KC_PGDN": "PgDn", "KC_HOME": "Home", "KC_END": "End",
    "KC_UP": "↑", "KC_DOWN": "↓", "KC_LEFT": "←", "KC_RGHT": "→",
    "KC_UNDS": "_", "KC_PLUS": "+", "KC_MINS": "-", "KC_EQL": "=", "KC_LPRN": "(", "KC_RPRN": ")",
    "KC_GRV": "`", "KC_TILD": "~", "KC_LBRC": "[", "KC_RBRC": "]",
    "RAISE": "RAISE", "LOWER": "LOWER", "GAME": "GAME",
}
ALIASES = {"RAISE": "MO(1)", "LOWER": "MO(2)", "GAME": "TG(3)", "____": "KC_TRNS"}


def build_drawer(layers, out):
    left_pts = {}
    points = yaml.safe_load(Path(sys.argv[2]).read_text())
    for name, p in points.items():
        m = re.match(r"(?:matrix_(c\d_\w+)|thumb\w*_(t\d)_thumb)$", name)
        if m:
            left_pts[m.group(1) or m.group(2)] = (p["x"], p["y"], p["r"])
    ytop = max(y for _, y, _ in left_pts.values())
    keys = []
    for arg, key, _ in LAYOUT_ORDER:
        x, y, r = left_pts[key]
        cx, cy, rot = x / U + 0.5, (ytop - y) / U + 0.5, -r  # QMK: y down, rotation clockwise+
        if arg[0] == "R":
            cx, rot = 2 * MIRROR_AXIS_U - cx, -rot
        k = {"x": round(cx - 0.5, 4), "y": round(cy - 0.5, 4)}
        if rot:
            k.update({"r": rot, "rx": round(cx, 4), "ry": round(cy, 4)})
        keys.append(k)
    info = {"keyboard_name": "dowhiletrue (our points)", "layouts": {"LAYOUT_6x6": {"layout": keys}}}
    (out / "drawer").mkdir(exist_ok=True)
    (out / "drawer" / "info.json").write_text(json.dumps(info, indent=1) + "\n")

    def side_key(arg):
        return ("left" if arg[0] == "L" else "right", dict((a, k) for a, k, _ in LAYOUT_ORDER)[arg])

    dl = {}
    for name, idx, _, _ in LAYERS:
        row = []
        held = HELD.get(name, [])
        for (arg, _, _), kc in zip(LAYOUT_ORDER, layers[name]):
            if kc == "____":
                item = {"t": "" if idx == 0 else "▽", "type": "trans"}
            else:
                item = {"t": label(kc)}
            if side_key(arg) in held:
                item["type"] = "held"
            row.append(item)
        dl[name] = row
    dl["KEY NAMES"] = [{"t": (k.upper() if k.startswith("t") else k).replace("_", " "), "s": f"{a} r{m[0]}c{m[1]}"} for a, k, m in LAYOUT_ORDER]
    doc = {"layout": {"qmk_info_json": "drawer/info.json", "layout_name": "LAYOUT_6x6"},
           "layers": dl}
    (out / "drawer" / "keymap-drawer.yaml").write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False))


def label(kc):
    if kc in CUSTOM:
        return CUSTOM[kc][0]
    if kc in LABELS:
        return LABELS[kc]
    m = re.match(r"KC_(F\d+|[A-Z]|\d)$", kc)
    if m:
        return m.group(1)
    raise SystemExit(f"no label for {kc}")


def parse_keymap(text):
    layers = {}
    for name, body in re.findall(r"\[_(\w+)\]\s*=\s*LAYOUT_6x6\((.*?)\)\s*,?\s*(?=\[_|\};)", text, re.S):
        toks = [t.strip() for t in body.split(",") if t.strip()]
        if len(toks) != len(LAYOUT_ORDER):
            raise SystemExit(f"layer {name}: {len(toks)} keys, expected {len(LAYOUT_ORDER)}")
        layers[name] = toks
    if list(layers) != [n for n, *_ in LAYERS]:
        raise SystemExit(f"unexpected layers {list(layers)}")
    return layers


def write_keymap_yaml(layers, out):
    flagged = {"t1", "t2", "t3", "t4", "t5"}
    lines = ["# Generated by build_keymap.py from the QMK source; edit the script, not this file.", ""]
    lines += [yaml.safe_dump({"source": SOURCE}, sort_keys=False, width=200).rstrip(), ""]
    lines += ["physical_keys:  # QMK LAYOUT_6x6 argument order (index = position in every layer list)"]
    for i, (arg, key, m) in enumerate(LAYOUT_ORDER):
        side = "left" if arg[0] == "L" else "right"
        name = key.upper() if key.startswith("t") else key
        note = ", uncertain: thumb_order" if key in flagged else ""
        lines.append(f"  - {{i: {i}, qmk: {arg}, half: {side}, key: {name}, matrix: [{m[0]}, {m[1]}]{note}}}")
    lines += [f"physical_keys_notes:", f"  thumb_order: {json.dumps(THUMB_NOTE)}",
              "  matrix: 12 rows x 6 cols; left rows 0-5, right rows 6-11 (QMK split convention).",
              "  stale_info_json: keyboards/.../info.json is an unedited 10-key template; not a real layout.", ""]
    lines.append("layers:")
    for name, idx, act, purpose in LAYERS:
        lines += [f"  - name: {name}", f"    index: {idx}", f"    activation: {json.dumps(act)}",
                  f"    purpose: {json.dumps(purpose)}", "    keys:"]
        for i, ((arg, key, _), kc) in enumerate(zip(LAYOUT_ORDER, layers[name])):
            side = "L" if arg[0] == "L" else "R"
            name_ = key.upper() if key.startswith("t") else key
            qmk = ALIASES.get(kc, kc)
            if kc == "____":
                lbl = "none (KC_TRNS on base = no action)" if idx == 0 else "transparent"
            else:
                lbl = label(kc)
            extra = f", custom: {json.dumps(CUSTOM[kc][1])}" if kc in CUSTOM else ""
            lines.append(f"      - {{i: {i}, key: {side} {name_}, qmk: {qmk}, label: {json.dumps(lbl)}{extra}}}")
    lines.append("")
    (out / "keymap.yaml").write_text("\n".join(lines) + (Path(__file__).parent / "features.yaml.part").read_text())


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    out = Path(sys.argv[3]).resolve()
    layers = parse_keymap(Path(sys.argv[1]).read_text())
    write_keymap_yaml(layers, out)
    build_drawer(layers, out)
    yaml.safe_load((out / "keymap.yaml").read_text())  # validate


if __name__ == "__main__":
    main()
