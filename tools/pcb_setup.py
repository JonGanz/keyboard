"""Write the KiCad project file (board design rules + net classes) next to a generated board.

Usage: python3 tools/pcb_setup.py build/route/main.kicad_pcb
KiCad 9 keeps net classes and design rules in <board>.kicad_pro, not in the .kicad_pcb, so Ergogen cannot carry
them. This script is the single source of the rules (JLCPCB 2-layer standard); route.sh runs it on the working copy,
and kicad-cli drc / pcbnew / Freerouting pick the file up automatically. Stdlib only.
"""
import json
import sys
from pathlib import Path

# Nets carried by the wide "Power" class (decision 26 draft; adjust here only).
POWER_NETS = ["BAT_P", "BAT_SW", "GND", "RAW", "TRRS_VCC", "VCC"]

DEFAULT = {"clearance": 0.15, "track_width": 0.2, "via_diameter": 0.6, "via_drill": 0.3}
POWER = {"clearance": 0.2, "track_width": 0.5, "via_diameter": 0.6, "via_drill": 0.3}

# Fab limits (JLCPCB 2-layer): DRC flags anything below these.
RULES = {
    "min_clearance": 0.127,
    "min_copper_edge_clearance": 0.5,
    "min_hole_clearance": 0.25,
    "min_hole_to_hole": 0.25,
    "min_through_hole_diameter": 0.3,
    "min_track_width": 0.127,
    "min_via_annular_width": 0.13,
    "min_via_diameter": 0.5,
}


def netclass(name, values):
    return {
        "name": name,
        "bus_width": 12,
        "diff_pair_gap": 0.25,
        "diff_pair_via_gap": 0.25,
        "diff_pair_width": 0.2,
        "line_style": 0,
        "microvia_diameter": 0.3,
        "microvia_drill": 0.1,
        "pcb_color": "rgba(0, 0, 0, 0.000)",
        "schematic_color": "rgba(0, 0, 0, 0.000)",
        "wire_width": 6,
        **values,
    }


def project(filename):
    return {
        "board": {"design_settings": {"rules": RULES, "track_widths": [0.0], "via_dimensions": [{"diameter": 0.0, "drill": 0.0}]}},
        "meta": {"filename": filename, "version": 1},
        "net_settings": {
            "classes": [netclass("Default", DEFAULT), netclass("Power", POWER)],
            "meta": {"version": 3},
            "netclass_assignments": None,
            "netclass_patterns": [{"netclass": "Power", "pattern": net} for net in POWER_NETS],
        },
    }


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    board = Path(sys.argv[1])
    out = board.with_suffix(".kicad_pro")
    out.write_text(json.dumps(project(out.name), indent=2) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
