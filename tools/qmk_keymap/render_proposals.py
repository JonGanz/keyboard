"""Render the ZMK keymap proposals (numpad, system, mouse options) as keymap-drawer SVG + PNG.

Usage: .venv/bin/python tools/qmk_keymap/render_proposals.py [OUT_DIR]   (default docs/keymap)
Reads OUT_DIR/keymap.yaml (physical key order) and writes OUT_DIR/drawer/proposals.yaml plus
OUT_DIR/img/proposal-<name>.svg|png. Keys not listed in a layer are transparent. Needs keymap-drawer in .venv and the
headless Chromium from CLAUDE.md. Layers mirror firmware/zmk-config/config/jong.keymap; edit the tables below to match.
"""
import re
import subprocess
import sys
from pathlib import Path

import yaml

TOOLS = Path(__file__).resolve().parent

HELD = {"type": "held"}

NUMPAD = {
    "L c1_home": "NUM",
    "R c5_top": "7", "R c4_top": "8", "R c3_top": "9",
    "R c5_home": "4", "R c4_home": "5", "R c3_home": "6",
    "R c5_bottom": "1", "R c4_bottom": "2", "R c3_bottom": "3",
    "R T3": "NUM",
    "R T2": "0",
}

SYSTEM = {
    "L c1_num": "BT clr",
    "L c2_num": "BT 1", "L c3_num": "BT 2", "L c4_num": "BT 3", "L c5_num": "BT 4", "L c6_num": "BT 5",
    "R c6_num": "USB/ BLE",
    "L c1_top": "Boot L", "L c2_top": "Reset L",
    "R c1_top": "Boot R", "R c2_top": "Reset R",
    "L T3": ("LOWER", HELD), "L T4": ("RAISE", HELD),
}

# Option 1: hold layer on right T1, right hand moves, left thumbs click, U/O/Y/P scroll.
MOUSE_HOLD = {
    "R T1": ("MOUSE", HELD),
    "R c4_top": "Mv ↑", "R c5_home": "Mv ←", "R c4_home": "Mv ↓", "R c3_home": "Mv →",
    "R c5_top": "Whl ↑", "R c3_top": "Whl ↓", "R c6_top": "Whl ←", "R c2_top": "Whl →",
    "L T2": "LMB", "L T3": "RMB", "L T4": "MMB",
}

# Option 2: mouse keys added to the numpad toggle layer, left hand (WASD) so the right hand keeps the keypad.
MOUSE_NUMPAD = dict(
    NUMPAD,
    **{
        "L c3_top": "Mv ↑", "L c2_home": "Mv ←", "L c3_home": "Mv ↓", "L c4_home": "Mv →",
        "L c2_top": "Whl ↑", "L c4_top": "Whl ↓",
        "L T2": "LMB", "L T3": "RMB", "L T4": "MMB",
    },
)

# Option 3: option 1 without the scroll keys; the encoder (T5 position) scrolls, its push switch is MMB.
MOUSE_ENCODER = {k: v for k, v in MOUSE_HOLD.items() if not str(v).startswith("Whl") and k != "L T4"}
MOUSE_ENCODER.update({"L T4": "RAISE", "L T5": "Enc ↕", "R T5": "Enc ↕"})  # push = MMB, label in the title

# RAISE as corrected by the user (decision 34): vim arrows on H J K L, PgDn moved down to N, nothing on I.
RAISE = {
    "L c1_num": "Pause", **{f"L c{i}_num": f"F{i - 1}" for i in range(2, 7)},
    "R c6_num": "F6", "R c5_num": "F7", "R c4_num": "F8", "R c3_num": "F9",
    "R c6_top": "PgUp", "R c5_top": "Home", "R c3_top": "End",
    "R c6_home": "←", "R c5_home": "↓", "R c4_home": "↑", "R c3_home": "→",
    "R c6_bottom": "PgDn",
    "L T4": ("RAISE", HELD),
}

LAYERS = {
    "raise": ("RAISE (corrected, vim arrows)", RAISE),
    "numpad": ("NUMPAD (toggle, as implemented)", NUMPAD),
    "system": ("SYSTEM (LOWER+RAISE, as implemented)", SYSTEM),
    "mouse-1-hold": ("MOUSE option 1: hold right T1", MOUSE_HOLD),
    "mouse-2-numpad": ("MOUSE option 2: added to NUMPAD layer", MOUSE_NUMPAD),
    "mouse-3-encoder": ("MOUSE option 3: encoder scrolls, push = MMB", MOUSE_ENCODER),
}


def build_layer(key_names, table):
    """Per-index keymap-drawer key list from a {key name: legend or (legend, extras)} table."""
    unknown = set(table) - set(key_names)
    if unknown:
        raise SystemExit(f"unknown key names {sorted(unknown)}")
    keys = []
    for name in key_names:
        entry = table.get(name)
        if entry is None:
            keys.append({"t": "", "type": "trans"})
            continue
        legend, extras = entry if isinstance(entry, tuple) else (entry, {})
        keys.append({"t": legend, **extras})
    return keys


def draw(out_dir, layer_title, name):
    """Run keymap-drawer for one layer and screenshot the SVG to PNG at 2x."""
    img = out_dir / "img"
    svg = img / f"proposal-{name}.svg"
    config = TOOLS / "drawer-config.yaml"
    keymap = out_dir.parent.parent / ".venv" / "bin" / "keymap"
    subprocess.run([str(keymap), "-c", str(config), "draw", "drawer/proposals.yaml", "-s", layer_title, "-o", str(svg)],
                   cwd=out_dir, check=True)
    box = re.search(r'viewBox="0 0 ([0-9.]+) ([0-9.]+)"', svg.read_text())
    if not box:
        raise SystemExit(f"{svg}: no viewBox")
    width, height = (int(float(v)) for v in box.groups())
    chrome = sorted(Path.home().glob(".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"))[-1]
    subprocess.run([str(chrome), "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    "--default-background-color=FFFFFFFF", f"--window-size={width},{height}",
                    f"--screenshot={img / f'proposal-{name}.png'}", f"file://{svg}"],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def key_names_in_order(keymap_yaml):
    """Physical key names ('L c4_home') in QMK index order, from the BASE layer of keymap.yaml."""
    base = next(layer for layer in keymap_yaml["layers"] if layer["name"] == "BASE")
    names = {entry["i"]: entry["key"] for entry in base["keys"]}
    if sorted(names) != list(range(len(names))):
        raise SystemExit("BASE layer indices are not contiguous")
    return [names[i] for i in range(len(names))]


def main(argv):
    out_dir = Path(argv[1] if len(argv) > 1 else TOOLS.parent.parent / "docs" / "keymap").resolve()
    keymap_yaml = yaml.safe_load((out_dir / "keymap.yaml").read_text())
    key_names = key_names_in_order(keymap_yaml)
    drawer = yaml.safe_load((out_dir / "drawer" / "keymap-drawer.yaml").read_text())
    drawer["layers"] = {title: build_layer(key_names, table) for title, table in LAYERS.values()}
    (out_dir / "drawer" / "proposals.yaml").write_text(yaml.safe_dump(drawer, allow_unicode=True, sort_keys=False))
    for name, (title, _) in LAYERS.items():
        draw(out_dir, title, name)
        print(out_dir / "img" / f"proposal-{name}.png")


if __name__ == "__main__":
    main(sys.argv)
