"""Fab-rule audit of a routed KiCad board and its fab zip (JLCPCB 2-layer limits), so the verifier's findings cannot return.

Usage: /usr/bin/python3 tools/check_fab_rules.py [board.kicad_pcb [fab.zip]]
       (defaults: build/route/main-routed.kicad_pcb and fab/main-routed-fab.zip)
Needs pcbnew (system python, like tools/route_pcb.py) and kicad-cli; stdlib only otherwise. Checks:
  slots        every plated oval hole: width >= 0.5 mm, length >= 2.0x width (warn below 2.5x, the recommended ratio)
  rings        plated pad annular ring (pad size - drill) / 2 on both axes: fail < 0.18 mm, warn < 0.25 mm;
               vias: fail < 0.13 mm (JLCPCB via minimum, tools/pcb_setup.py)
  silk         visible silkscreen text height >= 1.0 mm and stroke >= 0.15 mm; silkscreen line / arc / circle / rect width >= 0.15 mm
  drills       hole counts and sizes of the zip's PTH / NPTH Excellon files equal the board (round hits per diameter, slots per
               width x length); slots must be G85 (alternate mode), not routed (M15 / G01)
  freshness    gerbers and drills regenerated from the board (tools/export_fab.sh) equal the zip contents, ignoring date lines
Exit code 1 on any failure.
"""
import re
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

try:
    import pcbnew
except ImportError:
    sys.exit("pcbnew not importable: run with /usr/bin/python3")

ROOT = Path(__file__).resolve().parent.parent
MIN_SLOT_WIDTH = 0.5
MIN_SLOT_RATIO = 2.0
GOOD_SLOT_RATIO = 2.5
MIN_RING = 0.18
GOOD_RING = 0.25
MIN_VIA_RING = 0.13
MIN_SILK_TEXT_HEIGHT = 1.0
MIN_SILK_STROKE = 0.15
EPS = 1e-6
DATE_LINE = re.compile(r"CreationDate|Created by|DRILL file|\"Date\"|GenerationSoftware", re.I)

FAILS = []
WARNS = []


def mm(value):
    return pcbnew.ToMM(value)


def report(level, text):
    print(f"  {level:<5}{text}")
    if level == "FAIL":
        FAILS.append(text)
    elif level == "warn":
        WARNS.append(text)


def plated_holes(board):
    """Plated pads as (ref, number, kind, size_x, size_y, drill_x, drill_y), kind round or oval."""
    holes = []
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            if pad.GetAttribute() != pcbnew.PAD_ATTRIB_PTH:
                continue
            drill, size = pad.GetDrillSize(), pad.GetSize(pcbnew.F_Cu)
            holes.append((footprint.GetReference(), pad.GetNumber(), mm(size.x), mm(size.y), mm(drill.x), mm(drill.y)))
    return holes


def check_slots(board):
    print("slots (plated ovals)")
    count = 0
    for ref, number, _, _, dx, dy in plated_holes(board):
        if abs(dx - dy) < EPS:
            continue
        count += 1
        width, length = min(dx, dy), max(dx, dy)
        ratio = length / width
        label = f"{ref} pad {number or '-'}: {width:.2f} x {length:.2f} mm = {ratio:.2f}x"
        if width < MIN_SLOT_WIDTH - EPS:
            report("FAIL", f"{label}: width below {MIN_SLOT_WIDTH} mm")
        elif ratio < MIN_SLOT_RATIO - EPS:
            report("FAIL", f"{label}: below {MIN_SLOT_RATIO}x")
        elif ratio < GOOD_SLOT_RATIO - EPS:
            report("warn", f"{label}: below the recommended {GOOD_SLOT_RATIO}x")
    print(f"  {count} plated slots checked")


def check_rings(board):
    print("annular rings")
    pads = vias = 0
    smallest = (9.0, "")
    for ref, number, sx, sy, dx, dy in plated_holes(board):
        pads += 1
        ring = min((sx - dx) / 2, (sy - dy) / 2)
        smallest = min(smallest, (ring, f"{ref} pad {number or '-'}"))
        label = f"{ref} pad {number or '-'}: ring {ring:.3f} mm"
        if ring < MIN_RING - EPS:
            report("FAIL", f"{label} < {MIN_RING}")
        elif ring < GOOD_RING - EPS:
            report("warn", f"{label} < {GOOD_RING}")
    via_ring = (9.0, "")
    for track in board.GetTracks():
        if track.Type() != pcbnew.PCB_VIA_T:
            continue
        vias += 1
        ring = (mm(track.GetWidth(pcbnew.F_Cu)) - mm(track.GetDrillValue())) / 2
        via_ring = min(via_ring, (ring, f"via at ({mm(track.GetX()):.2f}, {mm(track.GetY()):.2f})"))
        if ring < MIN_VIA_RING - EPS:
            report("FAIL", f"via at ({mm(track.GetX()):.2f}, {mm(track.GetY()):.2f}): ring {ring:.3f} mm < {MIN_VIA_RING}")
    print(f"  {pads} plated pads, smallest ring {smallest[0]:.3f} mm ({smallest[1]}); {vias} vias, smallest ring {via_ring[0]:.3f} mm")


def silk_layers():
    return {pcbnew.F_SilkS, pcbnew.B_SilkS}


def check_silk(board):
    print("silkscreen")
    texts = lines = 0
    items = list(board.GetDrawings())
    for footprint in board.GetFootprints():
        items.extend(footprint.GraphicalItems())
        items.extend(field for field in footprint.GetFields() if field.IsVisible())
    for item in items:
        if item.GetLayer() not in silk_layers():
            continue
        where = f"{item.GetParentFootprint().GetReference() if item.GetParentFootprint() else 'board'}"
        if isinstance(item, pcbnew.PCB_TEXT) or isinstance(item, pcbnew.PCB_FIELD):
            texts += 1
            height, stroke = mm(item.GetTextHeight()), mm(item.GetTextThickness())
            label = f"{where} text '{item.GetText()}' height {height:.2f} stroke {stroke:.2f}"
            if height < MIN_SILK_TEXT_HEIGHT - EPS or stroke < MIN_SILK_STROKE - EPS:
                report("FAIL", label)
        elif isinstance(item, pcbnew.PCB_SHAPE):
            lines += 1
            width = mm(item.GetWidth())
            if width < MIN_SILK_STROKE - EPS:
                report("FAIL", f"{where} {item.GetShapeStr()} width {width:.2f} at ({mm(item.GetStart().x):.2f}, {mm(item.GetStart().y):.2f})")
    print(f"  {texts} texts, {lines} lines / shapes checked")


def board_drills(board):
    """Expected counts: {'PTH' or 'NPTH': (Counter of round diameters, Counter of (width, length) slots)}."""
    out = {"PTH": (Counter(), Counter()), "NPTH": (Counter(), Counter())}
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            attribute = pad.GetAttribute()
            drill = pad.GetDrillSize()
            if drill.x == 0 or drill.y == 0:
                continue
            kind = "PTH" if attribute == pcbnew.PAD_ATTRIB_PTH else "NPTH" if attribute == pcbnew.PAD_ATTRIB_NPTH else None
            if kind is None:
                continue
            dx, dy = round(mm(drill.x), 3), round(mm(drill.y), 3)
            if dx == dy:
                out[kind][0][dx] += 1
            else:
                out[kind][1][(min(dx, dy), max(dx, dy))] += 1
    for track in board.GetTracks():
        if track.Type() == pcbnew.PCB_VIA_T:
            out["PTH"][0][round(mm(track.GetDrillValue()), 3)] += 1
    return out


def parse_excellon(text):
    """Return (round Counter, slot Counter, routed slot count) of an Excellon file written by kicad-cli."""
    tools, rounds, slots, routed = {}, Counter(), Counter(), 0
    current = None
    for line in text.splitlines():
        match = re.match(r"T(\d+)C([\d.]+)", line)
        if match:
            tools[match.group(1)] = float(match.group(2))
            continue
        if re.match(r"T\d+$", line):
            current = tools[line[1:]]
            continue
        if line.startswith(("M15", "G01")):
            routed += 1
        slot = re.match(r"X(-?[\d.]+)Y(-?[\d.]+)G85X(-?[\d.]+)Y(-?[\d.]+)", line)
        if slot and current:
            x1, y1, x2, y2 = map(float, slot.groups())
            length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 + current
            slots[(round(current, 3), round(length, 3))] += 1
        elif re.match(r"X-?[\d.]+Y-?[\d.]+$", line) and current:
            rounds[round(current, 3)] += 1
    return rounds, slots, routed


def check_drills(board, zip_path):
    print("drill files vs board")
    expected = board_drills(board)
    with zipfile.ZipFile(zip_path) as archive:
        names = {name.rsplit("-", 1)[-1]: name for name in archive.namelist() if name.endswith(".drl")}
        for kind in ("PTH", "NPTH"):
            if f"{kind}.drl" not in names:
                report("FAIL", f"{kind}.drl missing from {zip_path}")
                continue
            rounds, slots, routed = parse_excellon(archive.read(names[f"{kind}.drl"]).decode())
            want_rounds, want_slots = expected[kind]
            if routed:
                report("FAIL", f"{kind}: {routed} routed (M15 / G01) slot commands, expected G85 alternate mode")
            if rounds != want_rounds:
                report("FAIL", f"{kind} round hits differ: file {dict(sorted(rounds.items()))} board {dict(sorted(want_rounds.items()))}")
            # G85 slot length in the file is centre to centre (+ the tool diameter added above)
            if slots != Counter({(w, round(l, 3)): n for (w, l), n in want_slots.items()}):
                report("FAIL", f"{kind} slots differ: file {dict(sorted(slots.items()))} board {dict(sorted(want_slots.items()))}")
            print(f"  {kind}: {sum(rounds.values())} round hits, {sum(slots.values())} G85 slots (board {sum(want_rounds.values())} + {sum(want_slots.values())})")


def normalised(data):
    return [line for line in data.decode(errors="replace").splitlines() if not DATE_LINE.search(line)]


def check_freshness(board_path, zip_path):
    print("zip freshness")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([str(ROOT / "tools" / "export_fab.sh"), str(board_path), tmp], check=True, capture_output=True, cwd=ROOT)
        fresh_zip = Path(tmp) / (Path(board_path).stem + "-fab.zip")
        with zipfile.ZipFile(zip_path) as old, zipfile.ZipFile(fresh_zip) as new:
            old_names, new_names = set(old.namelist()), set(new.namelist())
            if old_names != new_names:
                report("FAIL", f"file lists differ: only in zip {sorted(old_names - new_names)}, only regenerated {sorted(new_names - old_names)}")
            for name in sorted(old_names & new_names):
                if normalised(old.read(name)) != normalised(new.read(name)):
                    report("FAIL", f"{name} differs from a fresh export of the board")
            print(f"  {len(old_names & new_names)} files compared")


def main():
    board_path = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "build/route/main-routed.kicad_pcb")
    zip_path = Path(sys.argv[2] if len(sys.argv) > 2 else ROOT / "fab" / (board_path.stem + "-fab.zip"))
    board = pcbnew.LoadBoard(str(board_path))
    print(f"{board_path} / {zip_path}")
    check_slots(board)
    check_rings(board)
    check_silk(board)
    check_drills(board, zip_path)
    check_freshness(board_path, zip_path)
    print(f"{len(FAILS)} failures, {len(WARNS)} warnings")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
