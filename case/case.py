"""Parametric 3D-printable case, left half (phase 5, Choc v1). The right half is the X mirror (the PCB is reversible, the case is not).

Why Python and not OpenSCAD: openscad is not installed here (no sudo), so the model is built with manifold3d + shapely
like tools/footprint_print_stl.py. Every parameter is in PARAMS below; override on the command line: --name value.

Usage: .venv/bin/python case/case.py [--out build/case] [--pcb build/route/main-routed.kicad_pcb] [--param value ...]
Writes {left,right}-{tray,plate,cover}.stl and fit-test-{left,right}-{tray,plate,cover}.stl, and prints the size summary.

Frame: model x = KiCad x, model y = -KiCad y (north is +y), z up; z = 0 is the PCB underside, the PCB occupies
z 0..pcb_t, keys point +z. Bottom plate below z = -floor_depth.
"""
import math
import os
import sys

import manifold3d as m3d
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import board as boardmod  # noqa: E402
from footprint_print_stl import cross_section, write_stl  # noqa: E402

# ---------------------------------------------------------------- parameters (mm unless noted)
PARAMS = {
    # --- build variant
    "controller": "nice_nano",     # nice_nano (USB-C) | pro_micro (micro-USB)
    "mcu_socketed": True,          # True: module plugs into round female headers (mcu_socket_h, measured); False: solder direct on male header plastic (mcu_header_h)
    "mcu_socket_h": 4.5,           # female header height over the PCB top (measured 2026-12-25)
    "mcu_header_h": 2.54,          # module underside above the PCB top when not socketed. Space saver: lower pins / solder direct (the USB
                                   # receptacle hangs below the module, so below about 3.3 mm it needs a PCB cutout the board does not have)
    "jst": "right_angle",          # right_angle: S2B-PH-K side entry (jst_h tall) | direct: battery leads soldered into the JST holes (jst_direct_h)
    "jst_h": 4.8, "jst_direct_h": 1.5,
    "switch": "choc",              # choc only; mx = phase 7 (not implemented)
    "trrs": False,                 # wired builds: TRRS jack opening, PTC + serial resistor in the bump
    "encoder": False,              # wired builds: EC11 knob opening at ctrl_encoder, T5 plate cutout dropped (decision 18)
    "underglow": False,            # wired Pro Micro only (decisions 25/30/32): lens clearance on the floor side
    "strip_header": False,         # wired build: JUG1 strip header, needs 8.5 mm on the floor side
    "battery": None,               # None = on for nice_nano, off for pro_micro (LiPo pocket + JST clearance)
    "status_led": False,           # skipped 2026-12-10; True = LED1 + resistors sit in the bump
    # --- shell
    "wall": 3.0,                   # cover wall thickness beyond the PCB gap (was 2.5; the rabbet takes 1.4 mm of it)
    "gap": 0.6,                    # PCB edge to cavity wall (check wants >= 0.5)
    "plate_t": 1.3,                # switch plate thickness; research: Choc plate 1.2-1.5 mm at the cutouts (assumed 1.3)
    "plate_seat": 2.0,             # PCB top to plate TOP face (switch shoulder seat); measured on the fit-test print 2026-12-29 (about 2 mm). Plate underside = seat - plate_t
    "cut": 13.8,                   # Choc v1 plate cutout (13.8 square, Kailh drawing)
    "cut_comp": 0.0,               # added to the cutout for printing tolerance; tune with the fit test
    "roof_t": 1.2,                 # roof thickness of the raised bump over tall parts
    "skirt": 0.6,                  # partition wall thickness round the controller window; uniform (the gap to the neighbouring keycaps is 0.65 mm), no keycap trimming
    "wall_smooth": 6.0, "wall_min": 1.8,            # closing radius for the cover inner wall: fills the small steps of the PCB outline
    "cap": (17.5, 16.5),           # Choc v1 keycap footprint (x, y), owned set; the bump wall may not enter it
    "cap_margin": 0.2,            # extra clearance round each keycap
    "bump_gap": 0.5,               # module / tall part to bump inner wall
    "top_clear": 0.3,              # tallest top-face part to bump ceiling
    "floor_clear": 0.3,            # tallest floor-side part to bottom plate
    "floor_trim": 0.8,             # user 2026-12-29: about 0.8 mm of spare room under the PCB; taken off the floor depth (the assumed part heights are the pessimistic side)
    "plate_ribs": True,            # stiffness at no thickness cost: ribs under the plate in the webs between the key cutouts, stopping rib_gap above the PCB
    "rib_gap": 0.2, "rib_clear": 0.5,   # rib to PCB top face; rib to key cutout edge
    "foam": 0.0,                   # extra depth for 1-2 mm foam under the PCB (research); 0 = none, adds to floor depth
    # --- bottom plate
    "bottom_t": 2.0,
    "ledge_w": 1.0, "plate_tol": 0.2,   # tray: ledge under the PCB edge (the PCB sits on it, tray top = PCB underside); plate-to-cover clearance
    "lip_w": 1.2, "lip_t": 1.0, "lip_gap": 0.2,   # cover lip over the plate edge: width inward, thickness, gap above the plate top (plate is sandwiched tray / PCB switches below, cover lip above)
    "skin_style": "cutouts",       # cover top opening: smooth (hulls of the main block and the thumb cluster, parallel to the outside on the north) | keys (closed up keycap footprints)
    "skin_min": 3.8,               # smooth style: skin at least this wide (from the outside) all round
    "skin_taper": 20.0,            # smooth style: the north edge tapers in over this length before the controller window (instead of a 90 degree corner at its north-west corner)
    "skin_margin": 0.0, "skin_r": 2.0, "skin_web": 1.5, "skin_neck": 2.0,            # cutouts / waffle styles: gap between a keycap envelope and the edge of its hole; skin_web = cover left between the two cutouts
    "skin_pad": 1.5,               # smooth style: opening grows this far past the keycap envelopes (rounds their corners)
    "skin_fillet": 18.0,           # smooth style: radius of the concave corners between the main block and the thumb cluster
    "skin_close": 6.0,             # closing radius for the cover top opening (it hugs the keycaps, not the PCB outline)
    "fill_tol": 0.15,              # side clearance between the tray wall fillers (under the USB and power openings) and the cover slots
    "power_bevel_max": 5.0,        # beveled access to the power lever: rectangular slot at the lever, flaring out to the outer wall (max flare, 45 degrees)
    "front_h": 3.0,                # cover top over the PCB top at the front (south end of the slope)
    "tab_over": 0.4,               # tab top above the plate top (keycap skirt is about 0.8 above the plate)
    "tab_w": 3.2, "tab_r": 1.6, "tab_margin": 0.35,   # cover tab (corridor width, boss radius, clear web left in the plate); the holes sit 2.2-2.6 mm from the key cutouts
    "tab_reach": 9.0,              # holes closer than this to the PCB edge get a cover tab, the others a plate boss
    "boss_skin": 0.3,              # plastic left over the blind pilot of a plate boss / cover tab (top face)
    "fastener": "boss",            # boss: M2 self-tapping into printed boss | insert: M2 heat-set insert in the boss
    "boss_d": 3.6,                 # top boss OD; limited by the 2.0 mm hole keep-out radius of the PCB
    "boss_hole_d": 1.5,            # printed pilot hole for M2 (was 1.7: screws did not grip, 2026-12-29)
    "insert_hole_d": 3.0,          # heat-set insert bore (assumed M2 short insert, OD 3.2: wall only 0.3-0.4 mm, see README)
    "insert_depth": 3.0,           # insert / pilot depth from the PCB top face up
    "standoff_d": 3.6,             # bottom plate standoff OD
    "screw_d": 2.4, "head_d": 4.2, "head_h": 1.4,  # clearance hole and counterbore for an M2 pan head
    # --- battery pocket (decision 3a)
    "battery_dims": (65.5, 37.4, 3.4),  # LiPo measured: along x, along y, thickness
    "battery_offset": (-2.6, 0.0), # shift of the LiPo pocket from ctrl_battery (x, y in board frame); keeps the 65.5 mm cell off the MH5 standoff
    "battery_swell": 0.3,          # allowance over the measured cell
    "battery_rib_h": 2.0, "battery_rib_w": 1.2, "battery_gap": 0.5,
    "battery_lead_side": "north_east",  # where the leads leave: north_east (wire out of the north rib at the east end, user 2026-12-29) | east | west
    "battery_cable_w": 8.0,
    # --- openings
    "usb_z_shift": 0.0,            # extra shift of the USB opening (any controller)
    "usb_port_h": 3.0,             # nice!nano build: the USB-C receptacle starts this far above the PCB top (measured 2026-12-30); None = derive from the header height
    "diode_relief_h": 0.7,         # pockets in the plate underside over the through-pin diode pads (leads poke up through the PCB): depth from the plate bottom
    "diode_relief_margin": 1.0,    # pocket outline beyond the pads
    "usb_tol": 1.0,                # receptacle opening = receptacle + this
    "plug_recess": 2.0,            # outer part of the USB opening widened to the plug overmold
    "trrs_open": (8.0, 7.0),       # TRRS plug opening width x height (assumed; PJ-320A plug barrel 6 mm)
    "reset_hole_d": 1.9,           # round paper-clip hole above the reset button, with a guide tube down to it
    "reset_tube_wall": 1.2, "reset_tube_gap": 0.55,   # tube wall; the tube stops this far above the button top
    "power_margin": 0.5,           # lever slot margin each side
    "power_notch_depth": 0.5,      # outer face notch around the lever (decision 19)
    "power_wall_extra": 0.0,       # wall thicker at the lever (decision 19); 0 now that the cover wall is 3.0 mm
    "encoder_bore_d": 9.0,         # EC11 M7 bushing, clearance
    # --- external mounting (decision 2026-12-10): no screws; the case only carries glued-in magnets and alignment pin holes
    "mount": "none",               # none | magnet (removed by default 2026-12-30): pockets on the outer face of the bottom plate for an external tenting stand
    "mount_count": 4.0,            # spots, spread over the board
    "magnet_d": 5.0, "magnet_h": 1.5, "magnet_tol": 0.15,   # disc magnet 5 x 1.5; pocket = d + tol, open to the outside, glue in
    "pin_d": 2.0, "pin_depth": 1.0, "pin_offset": 5.5,      # alignment pin hole beside each magnet (pin sticks out of the stand)
    "mount_min_skin": 0.4,         # plate left above the deepest pocket
    "tent": "none",                # none only: tenting is external
    # --- fit-test window (KiCad frame x0, y0, x1, y1): controller north edge + east strip
    # plus a two-key strip (S24 over S23, 19.05 pitch) so switch / plate cutout fit is checked in the same print
    "fit_window": [(85.6, -78.0, 142.0, 50.0), (76.0, 5.0, 85.6, 50.0)],   # column west of the controller and everything east of it, plus the thumb key at its south-west
}

# Heights above the PCB TOP face (z = pcb_t), part -> (mm, source). ASSUMED unless a source is named.
TOP_HEIGHTS = {
    "ctrl_mcu": None,  # computed: header + module + pins
    "ctrl_trrs": (5.0, "assumed, PJ-320A body"),
    "ctrl_ptc": (8.0, "assumed, radial 5.08 mm pitch PTC standing"),
    "ctrl_res_serial": (5.5, "assumed, axial resistor standing (3.6 body + lead)"),
    "ctrl_reset": (4.3, "assumed, PTS636 SL43 plunger"),
    "ctrl_power": (4.7, "datasheet drawing docs/ref/sk12d07vg-drawing.png (body 4.7)"),
    "ctrl_led": (6.0, "assumed, 3 mm LED seated"),
    "ctrl_led_res": (5.5, "assumed, axial resistor standing"),
    "ctrl_encoder": (6.5, "assumed, EC11 body without shaft"),
}
MODULE_T = 1.6          # nice!nano / Pro Micro module PCB, assumed
MODULE_TIPS = 1.0       # solder joints and pin tips over the module, assumed
HEADER_PLASTIC = 2.54   # male header body
USB = {  # receptacle width, height, plug overmold width, height; all ASSUMED typical values
    "nice_nano": (8.94, 3.26, 13.0, 7.0),
    "pro_micro": (7.5, 2.6, 11.0, 8.0),
}
USB_OVERHANG = 1.1      # receptacle front past the module edge, assumed
LEVER_W, LEVER_TRAVEL, LEVER_Z, LEVER_H, LEVER_LEN = 2.0, 2.0, 2.55, 2.0, 4.0  # drawing: width 2, travel 2, centre 2.55 above the PCB top
TRRS_CENTRE_Z = 2.5     # jack bore centre above the PCB top, assumed
# Floor-side heights below the PCB underside, mm. ASSUMED unless a source is named.
FLOOR_HEIGHTS = {
    "socket_choc": (2.0, "assumed, Kailh Choc hotswap socket"),
    "diode": (2.5, "1N4148 DO-35 body 2.0 mm + lead bend (datasheet body max 2.0)"),
    "tails": (1.5, "assumed, trimmed through-hole pin tails + joint"),
    "jst": (4.8, "measured 2026-12-25, S2B-PH-K style side entry connector"),
    "underglow": (0.5, "assumed, SK6812MINI-E lens through the cutout"),
    "strip_header": (8.5, "assumed, 2.5 plastic + 6 mm mating pin pointing down"),
    "encoder_tails": (2.0, "assumed, EC11 terminals"),
}
PCB_T = 1.6


def mcu_header(p):
    return p["mcu_socket_h"] if p["mcu_socketed"] else p["mcu_header_h"]


def floor_heights(p):
    """FLOOR_HEIGHTS with the JST entry following the jst option."""
    fh = dict(FLOOR_HEIGHTS)
    fh["jst"] = ((p["jst_h"], "measured, S2B-PH-K style side entry connector") if p["jst"] == "right_angle"
                 else (p["jst_direct_h"], "assumed, leads soldered into the JST holes, joint + wire bend"))
    return fh


def battery_centre(p, board):
    cx, cy = board.points["ctrl_battery"]
    return cx + p["battery_offset"][0], cy + p["battery_offset"][1]


def battery_frame(p, board, floor_z):
    """Ribs around the LiPo on the bottom plate, with a gap on the lead side (cable channel towards JST1)."""
    if not p["battery"]:
        return None
    w, h, _ = p["battery_dims"]
    cx, cy = battery_centre(p, board)
    inner = box(cx - w / 2 - p["battery_gap"], cy - h / 2 - p["battery_gap"], cx + w / 2 + p["battery_gap"], cy + h / 2 + p["battery_gap"])
    ribs = inner.buffer(p["battery_rib_w"], join_style="mitre").difference(inner)
    cw = p["battery_cable_w"]
    if p["battery_lead_side"] == "north_east":
        gx = cx + w / 2 - cw / 2 - 1.0      # 1 mm in from the east end, wire leaves north
        gy = cy - h / 2 - p["battery_gap"] - p["battery_rib_w"] / 2
        ribs = ribs.difference(box(gx - cw / 2, gy - 3, gx + cw / 2, gy + 3))
    else:
        side = {"east": (1, 0), "west": (-1, 0)}.get(p["battery_lead_side"])
        if side is None:
            raise SystemExit("battery_lead_side must be north_east, east or west")
        gx = cx + side[0] * (w / 2 + p["battery_gap"] + p["battery_rib_w"] / 2)
        ribs = ribs.difference(box(gx - 3, cy - cw / 2, gx + 3, cy + cw / 2))
    return prism(flip(ribs), floor_z, floor_z + p["battery_rib_h"])


def boss_solid(p, board, geo):
    """Plate bosses on the PCB top face for the holes that are far from the edge (no cover tab), blind pilot bore."""
    parts, holes = [], []
    bore = p["boss_hole_d"] if p["fastener"] == "boss" else p["insert_hole_d"]
    depth = min(p["insert_depth"], geo["plate_top"] - geo["pcb_top"] - p["boss_skin"])
    for ref, (x, y, _d) in sorted(board.holes.items()):
        if ref in geo["tabs"]:
            continue
        parts.append(cylinder(x, -y, p["boss_d"] / 2, geo["pcb_top"], geo["plate_top"] - 0.01))
        holes.append(cylinder(x, -y, bore / 2, geo["pcb_top"] - 0.1, geo["pcb_top"] + depth))
    return union(parts), union(holes)


def tray(p, board, geo, ops):
    """Bottom plate: full footprint, floor, walls up to the PCB underside (flat top, z = 0, where the cover sits), an inner ledge under
    the PCB edge for the PCB to sit on, 7 standoffs under the holes, LiPo ribs. Printed floor down, no supports."""
    floor_z = -geo["floor_depth"]
    z_bot = floor_z - p["bottom_t"]
    ledge_ring = board.outline.difference(board.outline.buffer(-p["ledge_w"]))
    by_fp = {}
    for pad in board.pads:
        by_fp.setdefault(pad["fp"], []).extend(list(pad["copper"].values()) + ([pad["hole"]] if pad["hole"] is not None else []))
    parts_b = unary_union([unary_union(g).convex_hull for g in by_fp.values()] + [board.parts["ctrl_jst"]])
    ledge = ledge_ring.difference(parts_b.buffer(1.7))          # the PCB edge rests on the ledge except beside floor-side parts and pads
    body = prism(flip(geo["outer"]), z_bot, 0.0)
    void = prism(flip(board.outline.buffer(0.0).difference(ledge)), floor_z, 0.1)
    parts = [body - void]
    cuts = []
    for ref, (x, y, _d) in sorted(board.holes.items()):
        parts.append(cylinder(x, -y, p["standoff_d"] / 2, floor_z - 0.01, 0.0))
        cuts.append(cylinder(x, -y, p["screw_d"] / 2, z_bot - 0.1, 0.1))
        cuts.append(cylinder(x, -y, p["head_d"] / 2, z_bot - 0.1, z_bot + p["head_h"]))
    if p["mount"] == "magnet":
        face = z_bot
        for x, y in mount_spots(p, board, geo):
            cuts.append(cylinder(x, -y, p["magnet_d"] / 2 + p["magnet_tol"], face - 0.1, face + p["magnet_h"]))
            cuts.append(cylinder(x + p["pin_offset"], -y, p["pin_d"] / 2 + 0.1, face - 0.1, face + p["pin_depth"]))
    frame = battery_frame(p, board, floor_z)
    if frame is not None:
        parts.append(frame)
    parts.extend(tray_fillers(p, geo, ops))
    wall = prism(flip(geo["outer"].difference(geo["cavity_s"])), z_bot, 0.0)
    for o in ops:
        if o["name"] in FILLED and o["centre"][2] - o["size"][2] / 2 < 0.0:      # opening reaches below the wall top (USB cable recess): notch the tray wall
            cuts.append(opening_shape(o, None, 0.0) ^ wall)
    return union(parts) - union(cuts)


def build(p, board):
    """Left-half meshes {tray, plate, cover, pcb} (+ top = plate + cover, bottom = tray for the checker) plus info dict."""
    geo = levels(p, board)
    ops = openings(p, board, geo)
    tr = tray(p, board, geo, ops)
    pl = plate(p, board, geo, ops)
    cv = cover(p, board, geo, ops)
    pcb = prism(flip(board.outline), 0.0, PCB_T)
    return {"tray": tr, "plate": pl, "cover": cv, "top": pl + cv, "bottom": tr, "pcb": pcb}, {"geo": geo, "openings": ops}


def bump_zone(p, board, geo):
    """Polygon (KiCad frame) of the raised roof over the tall top-face parts, and its ceiling height."""
    names = ["ctrl_mcu", "ctrl_reset", "ctrl_power"]
    if p["trrs"]:
        names += ["ctrl_trrs", "ctrl_ptc", "ctrl_res_serial"]
    if p["status_led"]:
        names += ["ctrl_led", "ctrl_led_res"]
    if p["encoder"]:
        names += ["ctrl_encoder"]
    heights = top_heights(p)
    boxes = [power_body(board) if n == "ctrl_power" else board.parts[n] for n in names]
    zone = unary_union([b.buffer(p["bump_gap"], join_style="mitre") for b in boxes])
    zone = zone.buffer(3.0, join_style="mitre").buffer(-3.0, join_style="mitre").intersection(geo["cavity"])
    return zone, max(heights[n] for n in names)


def cylinder(x, y, r, z0, z1):
    return m3d.Manifold.cylinder(z1 - z0, r, r, 48).translate((x, y, z0))


def fit_test(p, piece):
    """Slice of one piece around the controller / USB / power-switch edge plus a two-key strip."""
    wins = p["fit_window"]
    if isinstance(wins[0], (int, float)):
        wins = [wins]
    window = prism(flip(unary_union([box(*w) for w in wins])), -50, 50)
    return piece ^ window  # ^ is intersection in manifold3d


def flip(geom):
    """KiCad frame (y down) to model frame (y up)."""
    return affinity.scale(geom, 1, -1, origin=(0, 0))


def levels(p, board):
    """All z levels and 2D shapes shared by the parts."""
    if p["battery"] is None:
        p["battery"] = p["controller"] == "nice_nano"
    if p["status_led"] is None:
        p["status_led"] = not p["trrs"]
    if p["switch"] != "choc":
        raise SystemExit("only switch=choc is implemented (MX case is phase 7)")
    if p["controller"] not in USB:
        raise SystemExit(f"controller must be one of {sorted(USB)}")
    if p["fastener"] not in ("boss", "insert"):
        raise SystemExit("fastener must be boss or insert")
    if p["tent"] != "none":
        raise SystemExit("tent: tenting is external (magnets + pins on the bottom plate, mount=magnet); only 'none'")
    if p["jst"] not in ("right_angle", "direct") or p["mount"] not in ("magnet", "none"):
        raise SystemExit("jst must be right_angle|direct, mount magnet|none")
    if p["mount"] == "magnet" and p["bottom_t"] - max(p["magnet_h"], p["pin_depth"]) < p["mount_min_skin"]:
        raise SystemExit(f"bottom_t {p['bottom_t']} leaves under {p['mount_min_skin']} mm over the magnet pockets: thicker plate, thinner magnet, or mount none")
    geo = {"pcb_top": PCB_T}
    fh = floor_heights(p)
    floor_parts = [fh["socket_choc"][0], fh["diode"][0], fh["tails"][0]]
    if p["underglow"]:
        floor_parts.append(fh["underglow"][0])
    if p["encoder"]:
        floor_parts.append(fh["encoder_tails"][0])
    if p["battery"]:
        floor_parts.append(fh["jst"][0])
    if p["strip_header"]:
        floor_parts.append(fh["strip_header"][0])
    under_battery = max(fh[k][0] for k in ("socket_choc", "diode", "tails")) + p["battery_dims"][2] + p["battery_swell"]
    deepest = max(floor_parts + ([under_battery] if p["battery"] else []))
    geo["floor_parts"] = deepest
    geo["floor_depth"] = deepest + p["floor_clear"] + p["foam"] - p["floor_trim"]
    geo["cavity"] = board.outline.buffer(p["gap"], quad_segs=8)
    # convex hull: smooths the stepped north edge and the south edge by the thumb keys, and fills the south-west notch (SW corner to
    # the thumb keys) and the east notch (power switch to the encoder extension) in one go (user 2026-12-29)
    geo["outer"] = board.outline.buffer(p["gap"] + p["wall"], quad_segs=8).convex_hull
    geo["plate_top"] = PCB_T + p["plate_seat"]
    geo["plate_bottom"] = geo["plate_top"] - p["plate_t"]
    # inner wall: the PCB outline closed up with a large radius (steps and notches in the outline filled), but never thinner than wall_min
    geo["cavity_s"] = unary_union([geo["cavity"], geo["cavity"].buffer(p["wall_smooth"], quad_segs=16).buffer(-p["wall_smooth"], quad_segs=16)
                                   .intersection(geo["outer"].buffer(-p["wall_min"], quad_segs=16))])
    # cover top opening (keys poke through); then the inner wall is pushed out to lip_w + 0.2 beyond it, so the wall edge seen next to the
    # opening is as smooth as the opening itself and the skin is a constant-width ring wherever the PCB outline is narrower
    geo["opening"] = skin_opening(p, board, geo)
    geo["cavity_s"] = unary_union([geo["cavity_s"], geo["opening"].buffer(p["lip_w"] + 0.2, quad_segs=16, join_style=JOIN[p["skin_style"]]).intersection(
        geo["outer"].buffer(-p["wall_min"], quad_segs=16))])
    geo["plate_outline"] = geo["cavity_s"].buffer(-p["plate_tol"], quad_segs=8)
    zone, tallest = bump_zone(p, board, geo)
    geo["bump_geom"] = zone
    geo["window"] = controller_window(p, board, geo, zone)
    geo["partition"] = geo["window"].buffer(p["skirt"], join_style="mitre").intersection(geo["cavity_s"]).difference(geo["window"])
    if p["trrs"] or p["encoder"] or p["status_led"]:      # wired variants: irregular zone, keep the old keycap trimming
        geo["partition"] = geo["partition"].difference(cap_zone(p, board))
    geo["diode_relief"] = diode_relief(p, board)
    geo["tabs"] = cover_tabs(p, board, geo)
    # the skin: everything inside the walls except the opening, the controller window and its partition. "lip" is that skin; the plate edge is under it.
    geo["lip"] = geo["cavity_s"].difference(geo["opening"]).difference(geo["window"])
    # skin islands not joined to the wall or the controller partition would print as loose pieces: they become part of the opening
    parts = list(getattr(geo["lip"], "geoms", [geo["lip"]]))
    anchor = unary_union([geo["cavity_s"].exterior.buffer(0.05), geo["window"].buffer(0.05)] + [t.buffer(0.05) for t in geo["tabs"].values()])
    loose = [q for q in parts if not q.intersects(anchor)]
    if loose:
        geo["opening"] = unary_union([geo["opening"]] + loose)
        geo["lip"] = geo["lip"].difference(unary_union(loose))
    geo["skin_loose"] = sum(q.area for q in loose)
    # the plate only needs to reach lip_w + 0.2 under the skin edge: its outline follows the smooth opening, not the PCB outline steps
    under = geo["opening"].convex_hull if p["skin_style"] in ("cutouts", "waffle") else geo["opening"]   # separate holes: one plate under both
    geo["plate_outline"] = unary_union([under.buffer(p["lip_w"] + 0.2, quad_segs=16, join_style=JOIN[p["skin_style"]]), geo["window"]]).intersection(geo["cavity_s"]).buffer(-p["plate_tol"], quad_segs=8)
    geo["bump_tallest"] = tallest
    geo["bump_top"] = PCB_T + tallest + p["top_clear"] + p["roof_t"]
    return geo


def main(argv):
    p = parse_args(argv)
    out = p.pop("out")
    pcb = p.pop("pcb")
    board = boardmod.load(pcb)
    os.makedirs(out, exist_ok=True)
    meshes, info = build(p, board)
    geo = info["geo"]
    mirrored = {k: v.mirror((1, 0, 0)) for k, v in meshes.items()}
    for side, parts in (("left", meshes), ("right", mirrored)):
        for name in ("tray", "plate", "cover"):
            write_stl(parts[name].to_mesh(), os.path.join(out, f"{side}-{name}.stl"))
    for name in ("tray", "plate", "cover"):
        fit = fit_test(p, meshes[name])
        write_stl(fit.to_mesh(), os.path.join(out, f"fit-test-left-{name}.stl"))
        write_stl(fit.mirror((1, 0, 0)).to_mesh(), os.path.join(out, f"fit-test-right-{name}.stl"))
    x0, y0, x1, y1 = geo["outer"].bounds
    top_z = geo["plate_top"] if not geo["bump_geom"].area else geo["bump_top"]
    print(f"outer {x1 - x0:.1f} x {y1 - y0:.1f} mm; floor depth {geo['floor_depth']:.2f}; "
          f"height at keys {geo['floor_depth'] + geo['plate_top'] + p['bottom_t']:.1f}, at bump {geo['floor_depth'] + top_z + p['bottom_t']:.1f}")
    print(f"tray {meshes['tray'].volume():.0f} mm3, plate {meshes['plate'].volume():.0f} mm3, cover {meshes['cover'].volume():.0f} mm3")
    print(f"M2 screw length about {screw_length(p, geo):.1f} mm")


def opening(name, cx, cy, cz, sx, sy, sz, kind="box", r=None):
    """Named opening in the model frame (centre + size of its bounding box; kind box or stadium, corner radius r, default full round)."""
    o = {"name": name, "centre": (cx, cy, cz), "size": (sx, sy, sz), "kind": kind}
    if r is not None:
        o["r"] = r
    return o


def openings(p, board, geo):
    """Wall and roof openings (model frame). Returns [opening dict]; the checker compares them with the board."""
    zt = geo["pcb_top"]
    out = []
    mx, my = board.points["ctrl_mcu"]
    north = -board.bounds()[1]  # model y of the PCB north edge
    wall_out = north + p["gap"] + p["wall"]
    usb_w, usb_h, plug_w, plug_h = USB[p["controller"]]
    header = mcu_header(p)
    usb_z = zt + header - usb_h / 2 + p["usb_z_shift"]
    if p["controller"] == "nice_nano" and p["usb_port_h"] is not None:
        usb_z = zt + p["usb_port_h"] + usb_h / 2 + p["usb_z_shift"]  # module is turned over: receptacle hangs below the module underside; shift measured on a print
    depth = wall_out + 1.0 - (north - 2.0)
    out.append(opening("usb", mx, (north - 2.0 + wall_out + 1.0) / 2, usb_z, usb_w + p["usb_tol"], depth, usb_h + p["usb_tol"], "stadium", None if p["controller"] == "nice_nano" else 0.4))
    out.append(opening("usb_plug", mx, wall_out - p["plug_recess"] / 2 + 0.5, usb_z, plug_w, p["plug_recess"] + 1.0, plug_h, "stadium", None if p["controller"] == "nice_nano" else 1.5))
    if p["trrs"]:
        tx, _ = board.points["ctrl_trrs"]
        tn = -board.footprints["TRRS1"][1]
        w, h = p["trrs_open"]
        out.append(opening("trrs", tx, (tn - 1.0 + wall_out + 1.0) / 2, zt + TRRS_CENTRE_Z, w, wall_out + 1.0 - (tn - 1.0), h))
    rx, ry = board.points["ctrl_reset"]
    r0, r1 = zt + TOP_HEIGHTS["ctrl_reset"][0], geo["bump_top"] + 1.0  # from the button top through the bump roof
    out.append(opening("reset", rx, -ry, (r0 + r1) / 2, p["reset_hole_d"], p["reset_hole_d"], r1 - r0, "cyl"))
    px, py = board.points["ctrl_power"]
    east = board.outline.intersection(box(px - 50, py - 0.01, px + 50, py + 0.01)).bounds[2]
    east_out = geo["outer"].intersection(box(px - 50, py - 0.01, px + 250, py + 0.01)).bounds[2]   # outer wall face at the lever (hull edge)
    lz0 = zt + LEVER_Z - LEVER_H / 2 - p["power_margin"]
    lz1 = zt + LEVER_Z + LEVER_H / 2 + p["power_margin"]
    slot_w = LEVER_W + LEVER_TRAVEL + 2 * p["power_margin"]
    tip = east - 1.0 + LEVER_LEN                       # body front 1 mm inside the PCB edge (decision 19), lever 4 mm
    xf = east                                            # plain rectangular slot up to the PCB edge, then it flares out to the outer wall (4.4 mm long bevel)
    flare = p["power_bevel_max"]                         # growth on each side and on top, reached at the outer face
    # rectangular opening for the lever, open at the bottom for the cover and plate (lowered onto the PCB)
    out.append(opening("power", (px + xf) / 2, -py, (lz0 + lz1) / 2, xf - px, slot_w, lz1 - lz0))
    # beveled, smoothed access: hull of the slot section at xf and a section grown by `flare` on both sides and on top at the outer face
    k = (east_out + 1.0 - xf) / max(east_out - xf, 1e-6)        # extend the flare 1 mm past the outer face so the cut leaves a clean edge
    z_out = min(lz1 + flare * k, geo["bump_top"] - p["roof_t"] - 0.4)   # the top of the flare stays under the flat roof level
    bev = opening("power_bevel", (xf + east_out + 1.0) / 2, -py, (lz0 + z_out) / 2, east_out + 1.0 - xf, slot_w + 2 * flare * k, z_out - lz0)
    bev.update(x0=xf, x1=east_out + 1.0, w0=slot_w, w1=slot_w + 2 * flare * k, z0=lz0, z1=lz1, z1_out=z_out,
               z0_out=max(0.0, lz0 - flare * k))   # floor ramps down at the same slope as the sides, but not below the tray wall top (z = 0)
    out.append(bev)
    if p["encoder"]:
        ex, ey = board.points["ctrl_encoder"]
        out.append(opening("encoder", ex, -ey, geo["bump_top"] - p["roof_t"] / 2, p["encoder_bore_d"], p["encoder_bore_d"], p["roof_t"] + 2.0))
    return out


def parse_args(argv):
    p = dict(PARAMS)
    p["out"] = os.path.join(HERE, "..", "build", "case")
    p["pcb"] = boardmod.DEFAULT_PCB
    i = 0
    while i < len(argv):
        name = argv[i].lstrip("-").replace("-", "_")
        if not argv[i].startswith("--") or name not in p or i + 1 >= len(argv):
            raise SystemExit(f"bad argument {argv[i]!r}; parameters: {', '.join(sorted(p))}")
        raw = argv[i + 1]
        old = p[name]
        try:
            if isinstance(old, bool):
                p[name] = raw.lower() in ("1", "true", "yes")
            elif old is None:
                p[name] = raw.lower() in ("1", "true", "yes")
            elif isinstance(old, tuple):
                p[name] = tuple(float(v) for v in raw.split(","))
            elif isinstance(old, (int, float)):
                p[name] = float(raw)
            else:
                p[name] = raw
        except ValueError:
            raise SystemExit(f"bad value {raw!r} for {name}")
        i += 2
    return p


def power_body(board):
    """Power switch body in the board frame: rotated -90, so 4.4 mm along x and 8.7 mm along y."""
    x, y = board.points["ctrl_power"]
    return box(x - 2.2, y - 4.35, x + 2.2, y + 4.35)


def prism(geom, z0, z1):
    """Extrude a shapely geometry (already in the model frame) between z0 and z1."""
    if geom.is_empty:
        return m3d.Manifold()
    return m3d.Manifold.extrude(cross_section(geom), z1 - z0).translate((0, 0, z0))


def screw_length(p, geo):
    """Head seat to thread end for a plate boss: plate below the counterbore + floor depth + PCB + pilot depth."""
    pilot = min(p["insert_depth"], geo["plate_top"] - geo["pcb_top"] - p["boss_skin"])
    return p["bottom_t"] - p["head_h"] + geo["floor_depth"] + PCB_T + pilot


def tent_hook(p, top, bottom, geo):
    """OPEN (decision 10): no tenting mechanism chosen. Hook point for the chosen mechanism; flat feet for now.

    Options and geometry consequences are in case/README.md. A mechanism that attaches to the bottom plate (magnets,
    tripod insert, puck) would add features to `bottom` here; one that changes the angle of the whole case would
    rotate both parts about the tenting axis and need the floor depth recomputed.
    """
    return top, bottom


def top_heights(p):
    """Top-face part heights above the PCB top face, per ctrl_* name."""
    header = mcu_header(p)
    heights = {k: v[0] for k, v in TOP_HEIGHTS.items() if v}
    heights["ctrl_mcu"] = header + MODULE_T + MODULE_TIPS
    return heights


def diode_relief(p, board):
    """Plan area (board frame) over the through-pin diodes: hull of each diode's two pads plus a margin. Leads stick up through the
    PCB, so the plate underside is pocketed here and carries no ribs."""
    by_fp = {}
    for pad in board.pads:
        if pad["fp"].startswith("D") and pad["fp"][1:].isdigit():
            by_fp.setdefault(pad["fp"], []).append(Point(pad["x"], pad["y"]).buffer(max(pad["radius"], 0.45), quad_segs=8))
    return unary_union([unary_union(v).convex_hull.buffer(p["diode_relief_margin"], quad_segs=8) for v in by_fp.values()])


JOIN = {"smooth": "round", "keys": "round", "blocky": "mitre", "cutouts": "mitre", "waffle": "mitre"}   # corner style of the offsets that follow the opening
THUMB_PREFIX = "S"
THUMB_FROM = 27           # keys S27..S31 are the thumb cluster


def only_polygons(g, min_area=0.01):
    """Drop the line and point leftovers of 2D boolean operations."""
    parts = [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > min_area]
    return unary_union(parts)


def skin_opening(p, board, geo):
    """Plan shape (board frame) of the cover top opening, which the keycaps poke through.
    keys: keycap footprints closed up (follows the keys).
    smooth: hull of the main key block and hull of the thumb cluster, joined by large fillets, so the north and south edges run straight and
    the corners are rounded; the north edge is the outside north edge offset in by the tightest key distance (equal skin thickness until
    the controller window); everything stays at least lip_w inside the cavity so the plate edge is still held."""
    caps = cap_zone(p, board)
    limit = geo["outer"].buffer(-p["skin_min"], quad_segs=16)
    if p["skin_style"] == "keys":
        return caps.buffer(p["skin_close"], quad_segs=16).buffer(-p["skin_close"], quad_segs=16)
    thumb_refs = [r for r in board.keys if r.startswith(THUMB_PREFIX) and r[1:].isdigit() and int(r[1:]) >= THUMB_FROM]
    def zone(refs):
        w, h = p["cap"][0] + 2 * p["cap_margin"], p["cap"][1] + 2 * p["cap_margin"]
        return unary_union([affinity.translate(affinity.rotate(box(-w / 2, -h / 2, w / 2, h / 2), -board.keys[r][2], origin=(0, 0)),
                                               board.keys[r][0], board.keys[r][1]) for r in refs])
    if p["skin_style"] == "cutouts":
        # two holes. Main: the snug convex hull of all rows and columns taken as one piece. Thumb cluster: the rotated keys, joined to their
        # neighbours by the full hull where both have the same angle and only by the narrow neck (gap within skin_neck of both keys) where
        # the angle steps (15 degrees), so the pointy wedge of cover between such keys stays. skin_web of cover is kept between the holes.
        m = p["skin_margin"]
        # main: trace the perimeter of all rows and columns with horizontal and vertical edges only (one rectangle per key column, merged),
        # every corner rounded with skin_r; the margin keeps the key corners inside the rounded corners
        cols = {}
        for r, (x, y, a) in board.keys.items():
            if r not in thumb_refs:
                cols.setdefault(round(x / 5.0), []).append(r)
        mm = max(m, p["skin_r"] * (math.sqrt(2) - 1) + 0.1)
        rects = []
        for refs in cols.values():
            bb = zone(refs).bounds
            rects.append(box(bb[0] - mm, bb[1] - mm, bb[2] + mm, bb[3] + mm))
        main = unary_union(rects)
        r2 = p["skin_r"]
        main = main.buffer(-r2).buffer(r2)                                     # convex corners of the hole
        main = main.buffer(r2).buffer(-r2)                                     # reflex corners of the hole
        # thumb cluster: every key as its own rotated rectangle (edges at the key angles, 0 / 15 / 30 degrees, and 90 degrees to them), keys
        # at the same angle joined into one oriented rectangle; all corners rounded with skin_r like the main hole, which also closes the
        # narrow slivers of cover between neighbouring keys. (Wedges between keys that step by 15 degrees stay open where they are wider.)
        tz = {r: zone([r]).buffer(mm, join_style="mitre") for r in thumb_refs}
        order = sorted(thumb_refs)
        links = []
        for i, r in enumerate(order):
            for q in order[i + 1:]:
                (x0, y0, a0), (x1, y1, a1) = board.keys[r], board.keys[q]
                if math.hypot(x1 - x0, y1 - y0) < 24.0 and abs(a0 - a1) < 1.0:
                    links.append(unary_union([tz[r], tz[q]]).minimum_rotated_rectangle)
        thumb = unary_union(list(tz.values()) + links) if tz else None
        if thumb is not None:
            thumb = thumb.buffer(-r2).buffer(r2).buffer(r2).buffer(-r2)
        parts = [main] + ([thumb] if thumb is not None else [])
        if thumb is not None:
            # one hole: the piece of cover between the two is removed by a vertical line going up from the west edge of the west-most thumb
            # key and a vertical line going down from the east edge of the row/column section (until it meets the thumb section)
            xw, xe = thumb.bounds[0], main.bounds[2]
            def edge(g, hi):       # per sample x across the strip: south edge of g (hi) or its north edge (not hi)
                ys = []
                for k in range(61):
                    x = xw + (xe - xw) * k / 60.0
                    hit = g.intersection(LineString([(x, -500.0), (x, 500.0)]))
                    if not hit.is_empty:
                        ys.append(hit.bounds[3] if hi else hit.bounds[1])
                return ys
            ys_main, ys_thumb = edge(main, True), edge(thumb, False)
            if ys_main and ys_thumb:
                parts.append(box(xw, min(ys_main) - 0.5, xe, max(ys_thumb) + 0.5))
        o = unary_union(parts)
        o = o.buffer(-r2).buffer(r2).buffer(r2).buffer(-r2)
        return o.intersection(limit).union(caps.intersection(limit))
    if p["skin_style"] == "waffle":
        # the cover fills everything except a square hole per key (axis-aligned bounding box of the keycap envelope + skin_margin)
        m = p["skin_margin"]
        rects = [box(zone([r]).bounds[0] - m, zone([r]).bounds[1] - m, zone([r]).bounds[2] + m, zone([r]).bounds[3] + m) for r in board.keys]
        return unary_union(rects).intersection(limit).union(caps.intersection(limit))
    if p["skin_style"] == "blocky":
        # one rectangle per key column (keys whose x is within 5 mm), one for the whole thumb cluster; square corners, no fillets, no taper
        pad = p["skin_pad"]
        cols = {}
        for r, (x, y, a) in board.keys.items():
            if r not in thumb_refs:
                cols.setdefault(round(x / 5.0), []).append(r)
        rects = []
        for refs in cols.values():
            b = zone(refs).bounds
            rects.append(box(b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad))
        if thumb_refs:
            b = zone(thumb_refs).bounds
            rects.append(box(b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad))
        o = unary_union(rects)
        o = o.buffer(4.0, join_style="mitre").buffer(-4.0, join_style="mitre")      # close slivers of skin narrower than 8 mm between the rectangles
        return o.intersection(limit).union(caps.intersection(limit))
    main = zone([r for r in board.keys if r not in thumb_refs]).buffer(p["skin_pad"], quad_segs=16)
    thumb = zone(thumb_refs).buffer(p["skin_pad"], quad_segs=16) if thumb_refs else None
    wx0 = board.parts["ctrl_mcu"].bounds[0] - p["bump_gap"]     # west edge of the controller window
    # north: outside north edge, offset in so that the tightest key just touches
    ob = geo["outer"].bounds
    north_edge = geo["outer"].exterior.intersection(box(main.bounds[0], ob[1] - 1, wx0, main.bounds[1] + 0.5))
    t = main.intersection(box(main.bounds[0], ob[1] - 1, wx0, main.bounds[1] + 12)).distance(north_edge) if not north_edge.is_empty else None
    parts = [main]
    if t is not None and t > 0:
        strip = geo["outer"].buffer(-t, quad_segs=16).intersection(box(main.bounds[0], ob[1] - 1, wx0, main.bounds[1] + 12))
        parts.append(strip)
    block = unary_union(parts).convex_hull
    block = block.union(main.convex_hull)
    shapes = [block] + ([thumb.convex_hull] if thumb is not None else [])
    o = unary_union(shapes)
    f = p["skin_fillet"]
    o = o.buffer(f, quad_segs=24).buffer(-f, quad_segs=24).intersection(limit).union(caps.intersection(limit))
    # taper: from skin_taper before the window west edge, the north edge runs diagonally down to the northmost keycap corner next to the
    # window, so the skin thickens gradually towards the controller instead of meeting the partition at a right angle
    xt = wx0 - p["skin_taper"]
    if p["skin_taper"] > 0:
        def north_y(x):
            hit = o.intersection(LineString([(x, ob[1] - 50), (x, ob[3] + 50)]))
            return hit.bounds[1] if not hit.is_empty else None
        y0 = north_y(xt)
        near = caps.intersection(box(xt, ob[1] - 50, wx0 + 0.01, ob[3] + 50))
        if y0 is not None and not near.is_empty:
            y1 = near.bounds[1]
            if y1 > y0 + 0.2:
                slope = (y1 - y0) / (wx0 - xt)
                cut = Polygon([(xt, y0), (wx0 + 1.0, y0 + slope * (wx0 + 1.0 - xt)), (wx0 + 1.0, y0 - 20), (xt, y0 - 20)])
                o = o.difference(cut).union(caps.intersection(limit))
    return o


def cap_zone(p, board):
    """Keycap envelopes (board frame) plus margin; nothing of the bump wall may enter them."""
    w, h = p["cap"][0] + 2 * p["cap_margin"], p["cap"][1] + 2 * p["cap_margin"]
    return unary_union([affinity.translate(affinity.rotate(box(-w / 2, -h / 2, w / 2, h / 2), -a, origin=(0, 0)), x, y)
                        for ref, (x, y, a) in board.keys.items()])


def controller_window(p, board, geo, zone):
    """Plate window / cover roof footprint. Wireless: a clean L of two rectangles (module block from its west edge to the east wall,
    plus the power-switch lobe south of it); the NE corner is in it because the USB notch and the lever slot would cut it off from the
    plate. Variants with more tall parts (TRRS, encoder, LED) keep the rounded zone plus the corner."""
    cav = geo["cavity_s"]
    mx0, my0, mx1, my1 = board.parts["ctrl_mcu"].bounds
    g = p["bump_gap"]
    cb = cav.bounds
    if not (p["trrs"] or p["encoder"] or p["status_led"]):
        pw = power_body(board).bounds
        a = box(mx0 - g, cb[1] - 1, cb[2] + 1, my1 + g)
        b = box(pw[0] - g, my1 + g - 0.1, cb[2] + 1, pw[3] + g)
        return unary_union([a, b]).intersection(cav)
    x1 = mx1 + g
    lobe = zone.intersection(box(x1 + 0.01, -1e3, 1e3, 1e3))
    if lobe.is_empty:
        return zone
    px0, py0, px1, py1 = geo["plate_outline"].bounds
    island = box(x1, py0 - 1, px1 + 1, lobe.bounds[1]).intersection(geo["plate_outline"])
    return unary_union([zone, island]).buffer(0.01).buffer(-0.01)


def rounded_section(x, cy, w, zb, ztop, r, rb=0.0):
    """Thin slab at x: rectangle (y centre cy, width w, from zb to ztop), top corners rounded with radius r, bottom corners with rb."""
    parts = []
    for yy in (cy - w / 2 + r, cy + w / 2 - r):
        parts.append(m3d.Manifold.cylinder(0.01, r, r, 32).rotate((0, 90, 0)).translate((x, yy, ztop - r)))
    if rb > 0:
        for yy in (cy - w / 2 + rb, cy + w / 2 - rb):
            parts.append(m3d.Manifold.cylinder(0.01, rb, rb, 32).rotate((0, 90, 0)).translate((x, yy, zb + rb)))
    else:
        parts.append(m3d.Manifold.cube((0.01, w, 0.01), False).translate((x, cy - w / 2, zb)))
    return m3d.Manifold.batch_hull(parts)


def opening_shape(o, z_floor=None, g=0.0):
    """Manifold of one opening. z_floor lowers the bottom to that z (open-bottom slot: the cover and plate are lowered onto the PCB);
    None gives the closed shape. g grows (negative: shrinks) the width. Kinds: box; stadium (USB-C: width x height, ends round, axis y);
    the power bevel (hull of two sections: the slot at the PCB edge and a larger rounded one at the outer face)."""
    (cx, cy, cz), (sx, sy, sz) = o["centre"], o["size"]
    z0, z1 = cz - sz / 2, cz + sz / 2
    kind = o.get("kind", "box")
    if kind == "cyl":
        zb = z0 if z_floor is None else min(z0, z_floor)
        return m3d.Manifold.cylinder(z1 - zb, sx / 2, sx / 2, 32).translate((cx, cy, zb))
    if kind == "stadium":
        r, w = min(o.get("r", sz / 2), sz / 2), sx + 2 * g
        cyl = lambda x, z: m3d.Manifold.cylinder(sy, r, r, 48).rotate((-90, 0, 0)).translate((x, cy - sy / 2, z))
        xs = (cx - (w / 2 - r), cx + (w / 2 - r))
        body = m3d.Manifold.batch_hull([cyl(x, z) for x in xs for z in (z0 + r, z1 - r)])
        if z_floor is not None and z_floor < z0 + r:
            body = body + m3d.Manifold.cube((w, sy, z0 + r - z_floor), False).translate((cx - w / 2, cy - sy / 2, z_floor))
        return body
    if o["name"] == "power_bevel":
        if z_floor is None:     # closed: the bevel is symmetric, the floor ramps down to the tray wall top at the outer face
            a = rounded_section(o["x0"], cy, o["w0"] + 2 * g, o["z0"], o["z1"], 0.8, 0.8)
            b = rounded_section(o["x1"], cy, o["w1"] + 2 * g, o["z0_out"], o["z1_out"], 2.0, 2.0)
        else:
            zb = min(o["z0"], z_floor)
            a = rounded_section(o["x0"], cy, o["w0"] + 2 * g, zb, o["z1"], 0.8)
            b = rounded_section(o["x1"], cy, o["w1"] + 2 * g, zb, o["z1_out"], 2.0)
        return m3d.Manifold.batch_hull([a, b])
    if z_floor is not None:
        z0 = min(z0, z_floor)
    w = sy + 2 * g if o["name"] == "power" else sy
    return m3d.Manifold.cube((sx, w, z1 - z0), False).translate((cx - sx / 2, cy - w / 2, z0))


def open_boxes(ops, names, z_floor=None):
    """Opening shapes as manifolds (see opening_shape)."""
    return [opening_shape(o, z_floor) for o in ops if o["name"] in names]


FILLED = ("usb", "usb_plug", "trrs", "power", "power_bevel")


def tray_fillers(p, geo, ops):
    """Where the cover has an open-bottom slot for a side opening, the tray wall is brought up to the bottom of the opening (the slot
    shape from z = 0 minus the closed opening), so that the opening outline is complete once the cover is on. Wall region only."""
    wall = prism(flip(geo["outer"].difference(geo["cavity_s"])), -0.1, 40.0)
    sel = [o for o in ops if o["name"] in FILLED]
    # all slots together minus all closed openings together: the cable recess does not get the receptacle filler stacked inside it
    slots = union([opening_shape(o, 0.0, -p["fill_tol"]) for o in sel])
    closed = union([opening_shape(o, None, 0.0) for o in sel])
    return [(slots - closed) ^ wall]


SIDE_OPENINGS = ("usb", "usb_plug", "trrs", "power", "power_bevel")


def cover_tabs(p, board, geo):
    """{hole ref: tab polygon (board frame)} for the holes near the PCB edge. A tab is a boss plus a corridor that runs straight out to the
    first point where its whole width is outside the cavity, plus 1 mm, so it is fully embedded in the cover wall (never ends on a
    corner of the PCB outline). The plate gets a matching cut-out. Direction: shortest of 72 candidates that stays clear of the key
    cutouts, the controller parts and the partition walls."""
    half = (p["cut"] + p["cut_comp"]) / 2
    keys = unary_union([boardmod.rotate_square(x, y, a, half) for ref, (x, y, a) in board.keys.items()
                        if not (p["encoder"] and ref == boardmod.T5_REF)]).buffer(p["tab_margin"] + p["plate_tol"])
    tall = unary_union([board.parts[n] for n in ("ctrl_mcu", "ctrl_reset") if n in board.parts] + [power_body(board)]).buffer(0.1)
    obstacles = unary_union([keys, tall])
    inside = geo["cavity_s"].buffer(-0.01)
    out = {}
    for ref, (x, y, _d) in sorted(board.holes.items()):
        if geo["cavity"].exterior.distance(Point(x, y)) > p["tab_reach"]:
            continue
        best = None
        for w, deg in [(w, deg) for w in (p["tab_w"], min(2.8, p["tab_w"]), min(2.4, p["tab_w"])) for deg in range(0, 360, 5)]:
            if best is not None and w < best[2]:
                break
            dx, dy = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            nx, ny = -dy, dx
            t = 0.5
            while t < 16.0:
                cx, cy = x + dx * t, y + dy * t
                seg = LineString([(cx - nx * w / 2, cy - ny * w / 2), (cx + nx * w / 2, cy + ny * w / 2)])
                if not seg.intersects(inside):
                    break
                t += 0.25
            else:
                continue
            reach = t + 1.0
            tab = unary_union([Point(x, y).buffer(p["tab_r"], quad_segs=16),
                               LineString([(x, y), (x + dx * reach, y + dy * reach)]).buffer(w / 2, cap_style="flat")])
            if tab.intersects(obstacles):
                continue
            if best is None or w > best[2] or (w == best[2] and reach < best[0]):
                best = (reach, tab, w)
        if best is None:
            raise SystemExit(f"no cover tab direction for {ref}")
        out[ref] = best[1]
    return out


def plate(p, board, geo, ops):
    """Flat switch plate, edge in the cover rabbet. Key cutouts, controller window, cut-outs for the cover tabs, bosses for the holes far
    from the edge, ribs on the underside. Printed top face down."""
    z0, z1 = geo["plate_bottom"], geo["plate_top"]
    body = prism(flip(geo["plate_outline"]), z0, z1)
    body = body - prism(flip(unary_union([geo["window"], geo["partition"]]).buffer(p["plate_tol"], join_style="mitre")), z0 - 0.1, z1 + 0.1)
    tabs = unary_union([t.buffer(p["plate_tol"]) for t in geo["tabs"].values()]) if geo["tabs"] else None
    if p["plate_ribs"]:
        body = body + plate_ribs(p, board, geo)
    bosses, pilot = boss_solid(p, board, geo)
    body = (body + bosses) - pilot
    if tabs is not None:
        body = body - prism(flip(tabs), z0 - 0.1, z1 + 0.1)
    cutouts = []
    half = (p["cut"] + p["cut_comp"]) / 2
    for ref, (x, y, a) in sorted(board.keys.items()):
        if p["encoder"] and ref == boardmod.T5_REF:
            continue
        cutouts.append(boardmod.rotate_square(x, y, a, half))
    body = body - prism(flip(unary_union(cutouts)), z0 - 0.1, z1 + 0.1)
    if p["diode_relief_h"] > 0:
        body = body - prism(flip(geo["diode_relief"]), z0 - 0.1, z0 + p["diode_relief_h"])
    for b in open_boxes(ops, SIDE_OPENINGS, z0 - 0.1):
        body = body - b
    parts = sorted(body.decompose(), key=lambda q: -q.volume())
    geo["plate_chips"] = [q.volume() for q in parts[1:]]
    return parts[0]   # the window and notches leave a few loose chips at the edge (mm3 in geo["plate_chips"]): dropped


def slope_trim(p, solid, geo):
    """Cover top surface: flat at bump_top from the north down to the south edge of the controller window, then a straight drop to
    pcb_top + front_h at the south end of the outline."""
    ys = -geo["window"].bounds[3]               # model y where the slope starts
    y_end = -geo["outer"].bounds[3]
    zt = geo["bump_top"]
    zf = geo["pcb_top"] + p["front_h"]
    k = (zt - zf) / (ys - y_end)
    n = math.hypot(k, 1.0)
    return solid.trim_by_plane((0.0, k / n, -1.0 / n), (k * ys - zt) / n)


def cover(p, board, geo, ops):
    """Cover: perimeter frame (outer outline minus cavity) from the tray top up to a sloped top, a lip over the plate edge (the plate is
    sandwiched between it, the PCB switches and the tray), tabs holding the screw material of the edge holes, and the controller roof
    with its partition walls. Printed bottom down."""
    top = geo["bump_top"]
    cav, win = geo["cavity_s"], geo["window"]
    body = prism(flip(geo["outer"].difference(cav)), 0.0, top) + prism(flip(geo["partition"]), geo["pcb_top"], top)
    body = body + prism(flip(win.intersection(cav)), top - p["roof_t"], top)
    lip_z0 = geo["plate_top"] + p["lip_gap"]
    body = body + prism(flip(geo["lip"]), lip_z0, top)
    tab_top = geo["plate_top"] + p["tab_over"]
    bore = p["boss_hole_d"] if p["fastener"] == "boss" else p["insert_hole_d"]
    depth = min(p["insert_depth"], tab_top - geo["pcb_top"] - p["boss_skin"])
    for ref, tab in geo["tabs"].items():
        x, y, _d = board.holes[ref]
        body = body + prism(flip(tab), geo["pcb_top"], tab_top)
        body = body - cylinder(x, -y, bore / 2, geo["pcb_top"] - 0.1, geo["pcb_top"] + depth)
    for o in ops:
        if o["name"] == "reset":      # guide tube from the roof down to just above the button, so a paper clip cannot wander about in there
            (rx, ry, _rz) = o["centre"]
            z_end = geo["pcb_top"] + TOP_HEIGHTS["ctrl_reset"][0] + p["reset_tube_gap"]
            body = body + cylinder(rx, ry, p["reset_hole_d"] / 2 + p["reset_tube_wall"], z_end, top - p["roof_t"] + 0.2)
    body = slope_trim(p, body, geo)
    for b in open_boxes(ops, [o["name"] for o in ops], -0.1):
        body = body - b
    return body


def plate_ribs(p, board, geo):
    """Ribs on the plate underside in the webs between the key cutouts; no thickness cost, stop rib_gap above the PCB.
    Kept out of the raised bump (tall parts) and rib_clear away from every cutout (switch body)."""
    cut = unary_union([boardmod.rotate_square(x, y, a, (p["cut"] + p["cut_comp"]) / 2 + p["rib_clear"]) for ref, (x, y, a) in board.keys.items()
                       if not (p["encoder"] and ref == boardmod.T5_REF)])
    tabs = unary_union([t.buffer(p["plate_tol"] + 0.6) for t in geo["tabs"].values()]) if geo["tabs"] else None
    area = geo["plate_outline"].buffer(-0.6).difference(cut).difference(unary_union([geo["window"], geo["partition"]]).buffer(1.0)).difference(geo["diode_relief"])
    if tabs is not None:
        area = area.difference(tabs)
    area = area.buffer(-0.6, join_style="mitre").buffer(0.6, join_style="mitre")  # drop slivers under 1.2 mm
    z0 = geo["pcb_top"] + p["rib_gap"]
    return prism(flip(area), z0, geo["plate_bottom"] + 0.01)


def mount_spots(p, board, geo):
    """(x, y) KiCad frame of the magnet centres: nearest valid grid point to four spread targets, clear of the screw counterbores."""
    n = int(p["mount_count"])
    x0, y0, x1, y1 = board.outline.bounds
    targets = [(x0 + fx * (x1 - x0), y0 + fy * (y1 - y0)) for fx, fy in ((0.2, 0.25), (0.8, 0.25), (0.2, 0.8), (0.8, 0.8), (0.5, 0.5), (0.5, 0.15))][:n]
    holes = [Point(x, y).buffer(p["head_d"] / 2 + 1.5) for x, y, _ in board.holes.values()]
    r = p["magnet_d"] / 2 + p["magnet_tol"]
    inner = geo["cavity"].buffer(-(r + 3.0))
    spots = []
    for tx, ty in targets:
        best = None
        for i in range(-12, 13):
            for j in range(-12, 13):
                c = (tx + i * 2.0, ty + j * 2.0)
                cluster = unary_union([Point(*c).buffer(r), Point(c[0] + p["pin_offset"], c[1]).buffer(p["pin_d"] / 2 + 0.1)])
                if not inner.contains(Point(*c)) or not inner.buffer(-p["pin_d"]).contains(Point(c[0] + p["pin_offset"], c[1])):
                    continue
                if any(h.intersects(cluster) for h in holes) or any(Point(*c).distance(Point(*s)) < 14 for s in spots):
                    continue
                d = math.hypot(c[0] - tx, c[1] - ty)
                if best is None or d < best[0]:
                    best = (d, c)
        if best:
            spots.append(best[1])
    return spots


def union(parts):
    parts = [x for x in parts if x is not None]
    if not parts:
        return m3d.Manifold()
    return m3d.Manifold.batch_boolean(parts, m3d.OpType.Add)


if __name__ == "__main__":
    main(sys.argv[1:])
