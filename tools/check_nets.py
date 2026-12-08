"""Net audit of the generated KiCad PCB against layout/pin_map.yaml, for both halves.

Usage: .venv/bin/python tools/check_nets.py build/main/pcbs/main.kicad_pcb [layout/pin_map.yaml]
Needs pyyaml (.venv). Parses pad nets only (the board is unrouted), so a net "reaches" a part when a pad of that part
carries the net name. Checks:
  matrix      each switch/diode pair: switch from = column net of the pin map, diode to = row net, anode = switch to;
              per-row / per-column key counts
  controller  each logical net reaches the right module pin on the LEFT half (module on F, jumpers F straight) and on
              the RIGHT half (board flipped: module on B, columns swap, jumpers B crossed); rows 5-12 are plain pads,
              rows 1-4 go through the solder jumpers (the audit follows the jumper pads of the footprint)
  parts       net members (RST, SERIAL, TRRS_*, LED_*, UNDERGLOW chain, VCC, GND, RAW, BAT_P, BAT_SW, encoder push)
  battery     RAW/BAT path JST -> solder jumper -> switch -> RAW; open jumper isolates the battery from RAW
  polarity    JST, RGB LED, power switch, TRRS, encoder: what each half gets, with the assembly rule
Exit code 1 on any failure.
"""
import re
import sys
from collections import defaultdict

import yaml

from pcb_clearance_check import find, first, parse

FAILS = []


def check(ok, text):
    print(("  ok   " if ok else "  FAIL ") + text)
    if not ok:
        FAILS.append(text)


def read_board(path):
    """refs: ref -> {name, pads: [(num, layers, x, y, net)]}; nets: net -> set of (ref, pad number)."""
    tree = parse(open(path).read())[0]
    refs, nets = {}, defaultdict(set)
    for fp in find(tree, "footprint"):
        ref = next(p[2] for p in find(fp, "property") if p[1] == "Reference")
        pads = []
        for pad in find(fp, "pad"):
            at, layers, net = first(pad, "at"), first(pad, "layers")[1:], first(pad, "net")
            net_name = net[2] if net and len(net) > 2 else None
            pads.append((pad[1], layers, float(at[1]), float(at[2]), net_name))
            if net_name:
                nets[net_name].add((ref, pad[1]))
        refs[ref] = {"name": fp[1], "pads": pads}
    return refs, nets


def members(nets, net):
    return {ref for ref, _ in nets.get(net, set())}


def pad_numbers(refs, ref, net):
    """Pad numbers of a footprint on a net, one entry per pad (mirrored pad sets repeat the number)."""
    return sorted(num for num, _, _, _, n in refs[ref]["pads"] if n == net)


def audit_matrix(refs, nets, pin_map):
    print("matrix")
    rows, cols = pin_map["rows"], pin_map["cols"]
    switches = {r: v for r, v in refs.items() if v["name"].endswith("switch_mx_choc_reversible")}
    diodes = {r: v for r, v in refs.items() if v["name"].endswith("diode_tht_do35_reversible")}
    check(len(switches) == 31 and len(diodes) == 31, f"31 switches and 31 diodes ({len(switches)}, {len(diodes)})")
    anode = {}
    for ref, sw in switches.items():
        pad_nets = {num: net for num, _, _, _, net in sw["pads"] if net}
        names = set(pad_nets.values())
        anodes = [n for n in names if n.endswith("_A")]
        colnets = [n for n in names if n.startswith("COL")]
        key = anodes[0][:-2] if anodes else "?"
        col_key, row_key = key.split("_")[0], key.split("_")[1] if "_" in key else "?"
        check(len(anodes) == 1 and colnets == [cols[col_key]], f"{ref} {key}: from {colnets}, expected {cols.get(col_key)}")
        anode[key] = (ref, anodes[0])
    count_row, count_col = defaultdict(int), defaultdict(int)
    for ref, d in diodes.items():
        pad_nets = {num: net for num, _, _, _, net in d["pads"]}
        key = pad_nets["2"][:-2]
        col_key, row_key = key.split("_")
        if not (pad_nets["1"] == rows[row_key] and key in anode):
            check(False, f"{ref} {key}: cathode {pad_nets['1']}, expected {rows[row_key]}")
        count_row[pad_nets["1"]] += 1
        count_col[cols[col_key]] += 1
    expect_rows = {"ROW1": 6, "ROW2": 6, "ROW3": 7, "ROW4": 7, "ROW5": 5}
    expect_cols = {"COL1": 4, "COL2": 4, "COL3": 5, "COL4": 5, "COL5": 5, "COL6": 5, "COL7": 3}
    check(dict(count_row) == expect_rows, f"keys per row {dict(sorted(count_row.items()))}")
    check(dict(count_col) == expect_cols, f"keys per column {dict(sorted(count_col.items()))}")


def module_nets(refs, half):
    """(west hole net, east hole net) per module row on the chosen half, following the jumper pads of the footprint.

    Rows 5-12 are plain plated holes. Rows 1-4: the F-face jumper pads join each hole to the via of its own side
    (straight, bridged on the left half), the B-face pads join it to the via of the other side (crossed, right half).
    """
    pads = defaultdict(list)  # pad number -> [(first layer, net)]
    for num, layers, _, _, net in refs["MCU1"]["pads"]:
        pads[num].append((layers[0], net))

    def net_on(num, layer):
        return next(n for l, n in pads[num] if l == layer)

    result = {}
    for row in range(12):
        west_hole, east_hole = str(24 - row), str(1 + row)
        west_via, east_via = str(124 - row), str(101 + row)
        if row >= 4:
            result[row] = (net_on(west_hole, "*.Cu"), net_on(east_hole, "*.Cu"))
        elif half == "left":
            result[row] = (net_on(west_via, "F.Cu"), net_on(east_via, "F.Cu"))
        else:
            result[row] = (net_on(east_via, "B.Cu"), net_on(west_via, "B.Cu"))
    return result


def audit_controller(refs, nets, pin_map):
    print("controller (module pins reach the nets of layout/pin_map.yaml)")
    ctrl = pin_map["controller"]
    for half in ("left", "right"):
        seen = module_nets(refs, half)
        for row, (west_pin, east_pin, west_net, east_net) in enumerate(ctrl):
            west, east = seen[row]
            # module pin in the RAW column (pin map west pin, left half) sits in the west hole on the left half and in
            # the east hole on the right half; the other column is the opposite hole.
            pin_nets = {west_pin: west if half == "left" else east, east_pin: east if half == "left" else west}
            expect = {west_pin: west_net, east_pin: east_net} if (half == "left" or row < 4) else \
                {west_pin: east_net, east_pin: west_net}
            for pin, net in pin_nets.items():
                check(net == expect[pin], f"{half:5} row {row + 1:2} pin {pin:3} -> {net} (expected {expect[pin]})")
    return None


def audit_jumper_pads(refs):
    """Jumper pads of rows 1-4 pair holes and vias as assumed by module_nets: F straight, B crossed, none on rows 5-12."""
    smd = defaultdict(set)  # (layer, side of the pair by x sign) -> pad numbers
    for num, layers, x, y, _ in refs["MCU1"]["pads"]:
        if layers[0] in ("F.Cu", "B.Cu"):
            smd[(layers[0], round(y, 2), 1 if x > 0 else -1)].add(int(num))
    ok = True
    for row in range(4):
        y = round(-12.7 + 2.54 * row, 2)
        west_hole, east_hole, west_via, east_via = 24 - row, 1 + row, 124 - row, 101 + row
        want = {("F.Cu", y, -1): {west_hole, west_via}, ("F.Cu", y, 1): {east_hole, east_via},
                ("B.Cu", y, -1): {west_hole, east_via}, ("B.Cu", y, 1): {east_hole, west_via}}
        for key, numbers in want.items():
            ok &= smd.get(key) == numbers
    check(ok, "MCU jumper pads rows 1-4: F pairs hole with its own via (straight), B pairs it with the other via (crossed)")
    check(not any(k[1] > round(-12.7 + 2.54 * 3, 2) + 0.01 for k in smd), "no jumper pads on rows 5-12 (only_required_jumpers)")


def audit_parts(refs, nets):
    print("parts")
    ug = sorted((r for r in refs if r.startswith("UG")), key=lambda r: int(r[2:]))

    def reaches(net, expected):
        got = members(nets, net)
        check(got == set(expected), f"{net}: {sorted(got)} (expected {sorted(expected)})")

    reaches("RST", {"MCU1", "RST1"})
    reaches("SERIAL", {"MCU1", "R1"})
    reaches("TRRS_SERIAL", {"R1", "TRRS1"})
    reaches("TRRS_VCC", {"F1", "TRRS1"})
    reaches("LED_R", {"MCU1", "RLR1", "RE1"})
    reaches("LED_G", {"MCU1", "RLG1", "RE1"})
    reaches("LED_B", {"MCU1", "RLB1"})
    reaches("LED_R_K", {"RLR1", "LED1"})
    reaches("LED_G_K", {"RLG1", "LED1"})
    reaches("LED_B_K", {"RLB1", "LED1"})
    reaches("SPARE", {"MCU1"})
    reaches("VCC", {"MCU1", "F1", "JUG1", *ug})
    reaches("GND", {"MCU1", "TRRS1", "RST1", "JST1", "LED1", "RE1", "JUG1", *ug})
    reaches("UNDERGLOW", {"MCU1", "JUG1", ug[0]})
    for a, b in zip(ug, ug[1:]):
        reaches(f"UG_{a[2:]}", {a, b})
    check(members(nets, f"UG_{ug[-1][2:]}") == {ug[-1]}, f"last LED data out UG_{ug[-1][2:]} only on {ug[-1]}")
    t5 = "t5_thumb_A"
    check("RE1" in members(nets, "COL7") and "RE1" in members(nets, t5), "encoder push switch S1/S2 on COL7 and t5_thumb_A")
    check(pad_numbers(refs, "RE1", "COL7") == ["S1"] and pad_numbers(refs, "RE1", t5) == ["S2"], "encoder push: S1 = COL7, S2 = T5 anode")
    check(pad_numbers(refs, "RE1", "GND") == ["B"], "encoder common (pad B, centre) on GND")
    check(pad_numbers(refs, "RE1", "LED_R") == ["A"] and pad_numbers(refs, "RE1", "LED_G") == ["C"], "encoder A = LED_R, C = LED_G")
    check(pad_numbers(refs, "TRRS1", "GND") == ["2", "2"] and pad_numbers(refs, "TRRS1", "TRRS_SERIAL") == ["3", "3"]
          and pad_numbers(refs, "TRRS1", "TRRS_VCC") == ["4", "4"], "TRRS sleeve GND, ring 2 SERIAL, tip VCC, on both mirrored pad sets")


def audit_battery(refs, nets):
    print("battery path (JST -> jumper -> switch -> RAW)")
    check(members(nets, "BAT_P") == {"JST1", "JP1"}, f"BAT_P only on JST1 and JP1: {sorted(members(nets, 'BAT_P'))}")
    check(members(nets, "BAT_SW") == {"JP1", "PWR1"}, f"BAT_SW only on JP1 and PWR1: {sorted(members(nets, 'BAT_SW'))}")
    check(members(nets, "RAW") == {"MCU1", "PWR1"}, f"RAW only on MCU1 and PWR1: {sorted(members(nets, 'RAW'))}")
    check(pad_numbers(refs, "PWR1", "RAW") == ["1"] and pad_numbers(refs, "PWR1", "BAT_SW") == ["2"],
          "switch: pin 1 (ON throw) = RAW, pin 2 (common) = BAT_SW, pin 3 unused")
    jp = {num: net for num, _, _, _, net in refs["JP1"]["pads"]}
    check(jp["1"] == "BAT_P" and jp["2"] == "BAT_SW", "jumper pads: BAT_P | BAT_SW, open by default")
    # open jumper: BAT_P reaches neither RAW nor BAT_SW through any footprint other than JP1
    parts_p = members(nets, "BAT_P") - {"JP1"}
    check(parts_p == {"JST1"}, "Pro Micro build (jumper open): battery connector reaches only itself")


def audit_polarity(refs, nets):
    print("polarity per half (assembly rule in docs/plan.md)")
    jst = refs["JST1"]["pads"]
    # holes 11 (x=-1) and 12 (x=+1) carry local nets; a jumper pad pair on one face joins hole to the BAT pad at the same x
    local_by_x = {x: net for num, layers, x, _, net in jst if num in ("11", "12")}
    for half, body_face, bridge in (("left", "B", "F.Cu"), ("right", "F", "B.Cu")):
        hole_net = {}
        for x, local in local_by_x.items():
            jumper = [n for num, layers, jx, _, n in jst if layers[0] == bridge and jx == x and n == local]
            bat = [n for num, layers, jx, _, n in jst if layers[0] == bridge and jx == x and n in ("BAT_P", "GND")]
            hole_net[x] = bat[0] if jumper and bat else None
        sign = 1 if body_face == "F" else -1  # looking at the body face, the file x is mirrored when the body is on B
        seen = {sign * x: net for x, net in hole_net.items()}
        check(seen == {-1.0: "GND", 1.0: "BAT_P"},
              f"JST {half:5}: body on {body_face}, bridge {bridge[0]} jumpers; seen from the body: -1 mm GND, +1 mm BAT_P ({seen})")
    led = {num: (x, net) for num, _, x, _, net in refs["LED1"]["pads"]}
    order = {"1": "R", "2": "common", "3": "G", "4": "B"}
    want = {"R": "LED_R_K", "common": "GND", "G": "LED_G_K", "B": "LED_B_K"}
    net_at = {x: net for x, net in led.values()}

    def landing_net(num, mirrored):
        """Net of the pad where lead `num` lands: pad x, or -x when the part is seen from the back without turning it."""
        x = led[num][0]
        return net_at[next(px for px in net_at if abs(px - (-x if mirrored else x)) < 1e-6)]

    for half, mirrored in (("left", False), ("right (turned 180 degrees)", False)):
        for num, colour in order.items():
            check(landing_net(num, mirrored) == want[colour], f"LED {half}: {colour} lead lands in net {landing_net(num, mirrored)}")
    wrong = [colour for num, colour in order.items() if landing_net(num, True) != want[colour]]
    check(len(wrong) > 0, f"LED right, NOT turned: leads {wrong} would land in the wrong net, so the rule is needed")
    # Strip header: pins in a column along Y. Flipping the board mirrors X only, so the north-to-south order is the same on both halves.
    header = sorted((y, net) for _, _, _, y, net in refs["JUG1"]["pads"])
    check([net for _, net in header] == ["VCC", "UNDERGLOW", "GND"],
          f"strip header JUG1, both halves: pins north to south {[net for _, net in header]} (column along Y, order survives the flip)")
    check(len({x for _, _, x, _, _ in refs["JUG1"]["pads"]}) == 1, "strip header JUG1: all pins on one X (column)")
    print("  info Power switch: holes on one line, pad pattern symmetric; right half: part turned so the lever still faces the board edge -> "
          "physical pin 3 lands in the RAW hole; function identical, ON label (north end) valid on both halves")
    print("  info TRRS (symmetric footprint): both mirrored pad sets carry the same nets; same cable orientation on both halves")
    print("  info Encoder: A and C swap sides on the flipped half (B common stays centre): swap LED_R/LED_G encoder roles in firmware")


def main(pcb_path, pin_map_path):
    refs, nets = read_board(pcb_path)
    pin_map = yaml.safe_load(open(pin_map_path))
    audit_matrix(refs, nets, pin_map)
    audit_controller(refs, nets, pin_map)
    audit_jumper_pads(refs)
    audit_parts(refs, nets)
    audit_battery(refs, nets)
    audit_polarity(refs, nets)
    print(f"{len(FAILS)} failures")
    return 1 if FAILS else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "layout/pin_map.yaml"))
