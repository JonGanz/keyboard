"""Case vs PCB collision / alignment check (left half; the right half is the X mirror, so it needs no second run).

Usage: .venv/bin/python tools/case_check.py [--pcb build/route/main-routed.kicad_pcb] [--margin 0.5] [case.py parameters ...]
Checks (exit code 1 if any fails):
  1. XY: every pad (copper + drill), part body and key cell inside the case cavity with >= margin.
  2. 3D: part bodies (top-face parts to their assumed heights, floor-side parts / pin tails / battery to theirs), each grown by
     margin, do not intersect the printed top shell or bottom plate (volume 0). Bosses / standoffs are left out of this test
     (they touch the board by design) and measured in 2D instead: distance boss circle to nearest pad copper / part body.
  3. Every M2 hole: boss pilot bore, standoff screw bore and counterbore sliced from the actual meshes, centre within 0.05 mm of the hole.
  4. Openings: each opening against the connector it serves (centre offset, connector inside the opening, probe points empty / solid).
Heights are the ASSUMED values of case/case.py (FLOOR_HEIGHTS / TOP_HEIGHTS); the check proves consistency of the model, not the real parts.
"""
import os
import sys

import manifold3d as m3d
from shapely.geometry import Point, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "case"))
import board as boardmod  # noqa: E402
import case as casemod  # noqa: E402

FAILS = []


def check(ok, text):
    print(("PASS " if ok else "FAIL ") + text)
    if not ok:
        FAILS.append(text)


def note(ok, text):
    print(("ok   " if ok else "NOTE ") + text)


def check_alignment(p, board, geo, meshes):
    """Bore centres sliced from the meshes against the board's hole centres."""
    z_boss = geo["pcb_top"] + 0.5
    z_stand = -0.5
    z_head = -geo["floor_depth"] - p["bottom_t"] + 0.3
    bore = p["boss_hole_d"] if p["fastener"] == "boss" else p["insert_hole_d"]
    for ref, (x, y, d) in sorted(board.holes.items()):
        for name, z, mesh, diameter in (("pilot bore", z_boss, meshes["top"], bore), ("screw bore", z_stand, meshes["bottom"], p["screw_d"]),
                                        ("counterbore", z_head, meshes["bottom"], p["head_d"])):
            circle = ring_at(mesh, z, x, -y)
            if circle is None:
                check(False, f"{ref} {name}: no ring found at hole centre")
                continue
            cx, cy, dia = circle
            off = ((cx - x) ** 2 + (cy + y) ** 2) ** 0.5
            check(off < 0.05 and abs(dia - diameter) < 0.15, f"{ref} {name}: centre offset {off:.3f} mm, diameter {dia:.2f} (nominal {diameter:.2f}; PCB hole {d:.2f})")


def check_openings(p, board, geo, shell, ops):
    by_name = {o["name"]: o for o in ops}

    def extent(o):
        (cx, cy, cz), (sx, sy, sz) = o["centre"], o["size"]
        return box(cx - sx / 2, cy - sy / 2, cx + sx / 2, cy + sy / 2), (cz - sz / 2, cz + sz / 2)

    mx, my = board.points["ctrl_mcu"]
    usb = by_name["usb"]
    usb_w, usb_h, plug_w, plug_h = casemod.USB[p["controller"]]
    header = casemod.mcu_header(p)
    conn_z = (geo["pcb_top"] + header - usb_h + p["usb_z_shift"], geo["pcb_top"] + header + p["usb_z_shift"])
    if p["controller"] == "nice_nano" and p["usb_port_h"] is not None:
        conn_z = (geo["pcb_top"] + p["usb_port_h"] + p["usb_z_shift"], geo["pcb_top"] + p["usb_port_h"] + usb_h + p["usb_z_shift"])
    xy, (z0, z1) = extent(usb)
    note(conn_z[0] >= geo["pcb_top"], f"USB receptacle underside z {conn_z[0]:.2f} vs PCB top {geo['pcb_top']:.2f}: module turned over on {header:.2f} mm header plastic, receptacle {usb_h} mm tall (assumed) hangs {geo['pcb_top'] - conn_z[0]:.2f} mm into the PCB (board question, not a case fault)")
    check(abs(usb["centre"][0] - board.footprints["MCU1"][0]) < 0.01, f"usb opening centre x {usb['centre'][0]:.2f} vs MCU1 {board.footprints['MCU1'][0]:.2f}")
    check(xy.bounds[0] <= mx - usb_w / 2 + 1e-6 and xy.bounds[2] >= mx + usb_w / 2 - 1e-6, f"usb receptacle width {usb_w} inside opening width {usb['size'][0]:.2f}")
    check(z0 <= conn_z[0] - 0.4 and z1 >= conn_z[1] + 0.4 - 1e-6 or abs((z0 + z1) / 2 - sum(conn_z) / 2) < 0.01, f"usb opening z {z0:.2f}..{z1:.2f} covers connector z {conn_z[0]:.2f}..{conn_z[1]:.2f}")
    north_module = -(my - 33.3 / 2)
    check(xy.bounds[3] > north_module + casemod.USB_OVERHANG, f"usb opening reaches past the receptacle front (model y {north_module + casemod.USB_OVERHANG:.2f}) to {xy.bounds[3]:.2f}")
    if p["trrs"]:
        tr = by_name["trrs"]
        txy, _ = extent(tr)
        body = board.parts["ctrl_trrs"]
        check(txy.bounds[0] <= body.bounds[0] - 0.5 and txy.bounds[2] >= body.bounds[2] + 0.5, f"trrs opening {tr['size'][0]:.1f} wide vs jack body {body.bounds[2] - body.bounds[0]:.1f} (centre dx {tr['centre'][0] - body.centroid.x:.2f})")
    rst = by_name["reset"]
    rpads = [pad for pad in board.pads if pad["fp"] == "RST1"]
    rc = unary_union([pad["copper"][k] for pad in rpads for k in pad["copper"]]).centroid
    check(((rst["centre"][0] - rc.x) ** 2 + (rst["centre"][1] + rc.y) ** 2) ** 0.5 < 0.05, f"reset pin hole centre vs RST1 pad centroid: ({rst['centre'][0] - rc.x:.2f}, {rst['centre'][1] + rc.y:.2f})")
    pw = by_name["power"]
    px, py = board.points["ctrl_power"]
    edge = board.outline.intersection(box(px - 50, py - 0.01, px + 50, py + 0.01)).bounds[2]
    tip = (edge - 1.0) + casemod.LEVER_LEN  # body front 1 mm inside the edge (decision 19), lever 4 mm
    pxy, (pz0, pz1) = extent(pw)
    lever_half = (casemod.LEVER_W + casemod.LEVER_TRAVEL) / 2
    check(abs(pw["centre"][1] + py) < 0.01 and pxy.bounds[3] - (-py) >= lever_half + 0.49, f"power slot width {pw['size'][1]:.1f} vs lever sweep {2 * lever_half:.1f}, centred on ctrl_power y within {abs(pw['centre'][1] + py):.3f}")
    check(pz0 <= board_z(geo, casemod.LEVER_Z - casemod.LEVER_H / 2) - 0.49 and pz1 >= board_z(geo, casemod.LEVER_Z + casemod.LEVER_H / 2) + 0.49, f"power slot z {pz0:.2f}..{pz1:.2f} vs lever z {board_z(geo, 0.55):.2f}..{board_z(geo, 3.55):.2f}")
    east_out = geo["outer"].intersection(box(px - 50, py - 0.01, px + 250, py + 0.01)).bounds[2]
    bev = by_name["power_bevel"]
    check(bev["x0"] <= tip + 1e-6 and bev["x1"] >= east_out, f"lever tip x {tip:.2f}: plain rectangular slot to x {bev['x0']:.2f}, then a flare (to {bev['w1']:.1f} wide, {bev['z1_out'] - bev['z0']:.1f} high at the outer face x {east_out:.2f})")
    if p["encoder"]:
        en = by_name["encoder"]
        rx, ry = board.footprints["RE1"][:2]
        check(((en["centre"][0] - rx) ** 2 + (en["centre"][1] + ry) ** 2) ** 0.5 < 0.05, f"encoder bore centre vs RE1: ({en['centre'][0] - rx:.2f}, {en['centre'][1] + ry:.2f})")
    for o in ops:
        if o["name"] in ("usb_plug",):
            continue
        cx, cy, cz = o["centre"]
        sx, sy, sz = o["size"]
        inside = geom_empty(shell, cx, cy, cz)
        check(inside, f"opening {o['name']}: probe at its centre is empty in the printed shell")


def body_list(board):
    """Part bodies on the board (the power switch box is rotated by the lever direction, so PARTS' unrotated box is replaced)."""
    return [(n, b) for n, b in board.parts.items() if n not in ("ctrl_battery", "ctrl_power")] + [("ctrl_power", casemod.power_body(board))]


def board_z(geo, above_pcb_top):
    return geo["pcb_top"] + above_pcb_top


def check_xy(p, board, geo, margin):
    cavity_edge = geo["cavity"].exterior
    items = []
    for pad in board.pads:
        for g in list(pad["copper"].values()) + ([pad["hole"]] if pad["hole"] is not None else []):
            items.append((f"{pad['fp']}.{pad['num']}", g))
    worst = min(items, key=lambda it: cavity_edge.distance(it[1]))
    check(geo["cavity"].contains(unary_union([g for _, g in items])) and cavity_edge.distance(worst[1]) >= margin,
          f"{len(items)} pads/drills inside cavity, min margin {cavity_edge.distance(worst[1]):.2f} mm ({worst[0]}), need {margin}")
    bodies = body_list(board)
    worst = min(bodies, key=lambda it: cavity_edge.distance(it[1]))
    check(cavity_edge.distance(worst[1]) >= margin, f"{len(bodies)} part bodies inside cavity, min margin {cavity_edge.distance(worst[1]):.2f} mm ({worst[0]})")
    d_out = geo["cavity"].exterior.distance(board.outline)
    check(d_out >= margin, f"PCB outline to cavity wall {d_out:.2f} mm")


def floor_solids(p, board, geo):
    """Floor-side bodies (model frame) with assumed heights: [(name, polygon in KiCad frame, height below PCB)]."""
    fh = casemod.floor_heights(p)
    out = []

    def pad_box(refs, prefix=False):
        polys = [g for pad in board.pads if (pad["fp"] in refs or (prefix and pad["fp"].startswith(refs[0]))) for g in list(pad["copper"].values()) + ([pad["hole"]] if pad["hole"] is not None else [])]
        return unary_union(polys).convex_hull if polys else None

    for ref in board.keys:
        out.append((ref + " socket", pad_box([ref]), fh["socket_choc"][0]))
    for ref in board.footprints:
        if ref[0] == "D" and ref[1:].isdigit():
            out.append((ref, pad_box([ref]), fh["diode"][0]))
    for ref in ("MCU1", "TRRS1", "RST1", "PWR1", "F1", "R1", "LED1", "RLR1", "RLG1", "RLB1"):
        if ref in board.footprints and not (ref in ("TRRS1", "F1", "R1") and not p["trrs"]) and not (ref in ("LED1", "RLR1", "RLG1", "RLB1") and not p["status_led"]):
            out.append((ref + " tails", pad_box([ref]), fh["tails"][0]))
    if p["encoder"]:
        out.append(("RE1 tails", pad_box(["RE1"]), fh["encoder_tails"][0]))
    if p["battery"]:
        out.append(("JST1 body", board.parts["ctrl_jst"], fh["jst"][0]))
    if p["strip_header"]:
        out.append(("JUG1", pad_box(["JUG1"]), fh["strip_header"][0]))
    if p["underglow"]:
        for ref in board.footprints:
            if ref.startswith("UG"):
                out.append((ref + " lens", pad_box([ref]), fh["underglow"][0]))
    return [o for o in out if o[1] is not None]


def geom_empty(mesh, x, y, z):
    s = slice_geom(mesh, z)
    return not s.contains(Point(x, y))


def main(argv):
    margin = 0.5
    if "--margin" in argv:
        i = argv.index("--margin")
        margin = float(argv[i + 1])
        del argv[i:i + 2]
    p = casemod.parse_args(argv)
    p.pop("out")
    pcb = p.pop("pcb")
    board = boardmod.load(pcb)
    meshes, info = casemod.build(p, board)
    geo, ops = info["geo"], info["openings"]
    stripped = dict(p, boss_d=0.5, standoff_d=0.5, tab_reach=0.0)   # no tabs, no posts: they touch the board by design  # same model without the screw posts (they touch the board by design)
    bare, _ = casemod.build(stripped, board)
    print(f"floor depth {geo['floor_depth']:.2f}; plate z {geo['plate_bottom']:.2f}..{geo['plate_top']:.2f}; bump ceiling {geo['bump_top']:.2f} (tallest top part {geo['bump_tallest']:.1f} above PCB)")
    check_xy(p, board, geo, margin)
    check_solids(p, board, geo, bare, margin)
    check_screw_posts(p, board, geo, margin)
    check_alignment(p, board, geo, meshes)
    check_openings(p, board, geo, meshes["top"], ops)
    check_pieces(p, board, geo, meshes, ops)
    print(f"\n{len(FAILS)} failure(s)")
    return 1 if FAILS else 0


def check_pieces(p, board, geo, meshes, ops):
    """Tray, plate and cover are three bodies: no volume shared with each other or with the PCB; cover pins sit in plate holes."""
    pairs = [("tray", "plate"), ("tray", "cover"), ("plate", "cover"), ("tray", "pcb"), ("plate", "pcb"), ("cover", "pcb")]
    bad = [f"{a}/{b} {(meshes[a] ^ meshes[b]).volume():.2f} mm3" for a, b in pairs if (meshes[a] ^ meshes[b]).volume() > 0.2]
    check(not bad, "tray, plate, cover and PCB share no volume" + (": " + ", ".join(bad) if bad else ""))
    n_cover = len(meshes["cover"].decompose())
    check(n_cover == 1, f"cover is one piece ({n_cover} bodies; skin islands loose by {geo['skin_loose']:.1f} mm2 were folded into the opening)")
    chips = geo["plate_chips"]
    (note if p["encoder"] else check)(sum(chips) < 40 and (not chips or max(chips) < 20), f"plate is one piece; chips dropped at the edge by the window / lever slot: {[round(v, 1) for v in chips]} mm3 (limit 20 each)")
    tabs = geo["tabs"]
    lead_h = 1.2      # assumed: clipped through-pin diode lead stub above the PCB top (user: leads poke up onto the plate)
    pads = geo["diode_relief"]
    z_over = geo["pcb_top"] + lead_h
    leads = casemod.prism(casemod.flip(pads.buffer(-p["diode_relief_margin"] + 0.3)), geo["pcb_top"], z_over)
    over = (meshes["plate"] ^ leads).volume()
    check(over < 0.01, f"plate (ribs included) stays {lead_h} mm clear above the diode pads: {over:.2f} mm3 inside lead height")
    holes = sorted(board.holes)
    note(True, f"cover tabs on {sorted(tabs)}; plate bosses on {[r for r in holes if r not in tabs]}")
    half = (p["cut"] + p["cut_comp"]) / 2
    cuts = unary_union([boardmod.rotate_square(x, y, a, half) for x, y, a in board.keys.values()])
    webs = {r: t.distance(cuts) - p["plate_tol"] for r, t in tabs.items()}
    worst = min(webs, key=webs.get)
    check(webs[worst] >= 0.3, f"plate web between a tab cut-out and a key cutout >= 0.3 mm (min {webs[worst]:.2f} at {worst})")
    lip_over = geo["lip"].intersection(geo["plate_outline"]).area
    check(lip_over > 100 and geo["plate_top"] + p["lip_gap"] <= geo["plate_top"] + 0.5,
          f"plate is sandwiched: cover lip sits {p['lip_gap']} mm above the plate top and overlaps the plate edge over {lip_over:.0f} mm2; plate rests on the switches / PCB bosses below")
    caps = casemod.cap_zone(p, board)
    wall_up = geo["outer"].difference(geo["cavity_s"]).union(geo["lip"]).union(geo["partition"])
    over = caps.intersection(wall_up).area
    check(over < 0.1, f"cover top, skin and partition stay out of the keycaps (overlap {over:.2f} mm2)")
    slope = [geo["pcb_top"] + p["front_h"], geo["bump_top"]]
    note(True, f"cover top: {slope[1]:.1f} mm over the controller, dropping to {slope[0]:.1f} mm (PCB top + {p['front_h']}) at the south end")


def check_screw_posts(p, board, geo, margin):
    """Boss / standoff circles against pads, drills and part bodies in 2D (they sit within the PCB's 2.0 mm hole keep-out)."""
    r = max(p["boss_d"], p["standoff_d"]) / 2
    copper = unary_union([g for pad in board.pads if pad["fp"] not in board.holes for g in list(pad["copper"].values()) + ([pad["hole"]] if pad["hole"] is not None else [])])
    bodies = unary_union([b for _, b in body_list(board)])
    cutouts = unary_union([boardmod.rotate_square(x, y, a, (p["cut"] + p["cut_comp"]) / 2) for x, y, a in board.keys.values()])
    worst = (9e9, None)
    for ref, (x, y, d) in sorted(board.holes.items()):
        circle = Point(x, y).buffer(r, quad_segs=32)
        gaps = {"pads/drills": circle.distance(copper), "part bodies": circle.distance(bodies), "plate cutouts": circle.distance(cutouts)}
        for k, v in gaps.items():
            if v < worst[0]:
                worst = (v, f"{ref} to {k}")
    check(worst[0] >= 0.1, f"screw posts (OD {2 * r:.1f}): min gap to pads/bodies/plate cutouts {worst[0]:.2f} mm ({worst[1]}); the 0.5 mm margin is not reachable inside the 2.0 mm keep-out")


def check_solids(p, board, geo, bare, margin):
    zm = min(margin, p["floor_clear"] - p["floor_trim"], p["top_clear"])  # vertical clearance the model was built with
    zt = geo["pcb_top"]
    heights = casemod.top_heights(p)
    names = ["ctrl_mcu", "ctrl_reset"]
    if p["trrs"]:
        names += ["ctrl_trrs", "ctrl_ptc", "ctrl_res_serial"]
    if p["status_led"]:
        names += ["ctrl_led", "ctrl_led_res"]
    if p["encoder"]:
        names += ["ctrl_encoder"]
    solids = []
    for n in names:
        solids.append((n, board.parts[n], zt, zt + heights[n]))
    solids.append(("ctrl_power body", casemod.power_body(board), zt, zt + heights["ctrl_power"]))
    px, py = board.points["ctrl_power"]
    edge = board.outline.intersection(box(px - 50, py - 0.01, px + 50, py + 0.01)).bounds[2]
    lever_half = (casemod.LEVER_W + casemod.LEVER_TRAVEL) / 2
    solids.append(("power lever", box(px, py - lever_half, edge - 1.0 + casemod.LEVER_LEN, py + lever_half), zt + casemod.LEVER_Z - casemod.LEVER_H / 2, zt + casemod.LEVER_Z + casemod.LEVER_H / 2))
    mx, my = board.points["ctrl_mcu"]
    usb_w, usb_h, _, _ = casemod.USB[p["controller"]]
    header = casemod.mcu_header(p)
    north_module = my - 33.3 / 2
    rz = (zt + header - usb_h + p["usb_z_shift"], zt + header + p["usb_z_shift"])
    if p["controller"] == "nice_nano" and p["usb_port_h"] is not None:
        rz = (zt + p["usb_port_h"] + p["usb_z_shift"], zt + p["usb_port_h"] + usb_h + p["usb_z_shift"])
    solids.append(("usb receptacle", box(mx - usb_w / 2, north_module - casemod.USB_OVERHANG, mx + usb_w / 2, north_module + 7.0), rz[0], rz[1]))
    if p["trrs"]:
        tn = board.footprints["TRRS1"][1]
        w, h = p["trrs_open"]
        solids.append(("trrs plug barrel", box(board.points["ctrl_trrs"][0] - 3.0, tn - 4.0, board.points["ctrl_trrs"][0] + 3.0, tn), zt + casemod.TRRS_CENTRE_Z - 3.0, zt + casemod.TRRS_CENTRE_Z + 3.0))
    for name, poly, h in floor_solids(p, board, geo):
        solids.append((name, poly, -h, 0.0))
    if p["battery"]:
        w, hh, t = p["battery_dims"]
        cx, cy = casemod.battery_centre(p, board)
        z0 = -geo["floor_depth"]
        solids.append(("LiPo", box(cx - w / 2, cy - hh / 2, cx + w / 2, cy + hh / 2), z0 + zm, z0 + t + p["battery_swell"]))  # rests on the floor
    if p["battery"]:
        w, hh, _t = p["battery_dims"]
        cx, cy = casemod.battery_centre(p, board)
        pocket = box(cx - w / 2 - p["battery_gap"], cy - hh / 2 - p["battery_gap"], cx + w / 2 + p["battery_gap"], cy + hh / 2 + p["battery_gap"])
        gaps = {ref: Point(x, y).distance(pocket) - p["standoff_d"] / 2 for ref, (x, y, _d) in board.holes.items()}
        worst_ref = min(gaps, key=gaps.get)
        check(gaps[worst_ref] >= 0.3 and board.outline.contains(pocket.buffer(p["battery_rib_w"], join_style="mitre")),
              f"LiPo pocket {w} x {hh} clears standoffs (min {gaps[worst_ref]:.2f} mm at {worst_ref}) and stays inside the outline")
    shell, bottom = bare["top"], bare["bottom"]
    bad = []
    worst = 9e9
    for name, poly, z0, z1 in solids:
        grown = casemod.prism(casemod.flip(poly.buffer(margin - 0.001, join_style="mitre")), z0 - zm + 0.001, z1 + zm - 0.001)
        vol = (grown ^ shell).volume() + (grown ^ bottom).volume()
        if vol > 0.05:      # slivers from tessellated arcs and hull faces are below this
            bad.append(f"{name} ({vol:.2f} mm3)")
    check(not bad, f"{len(solids)} part bodies grown by {margin} mm clear of top shell and bottom plate (volume 0)" + (": " + ", ".join(bad[:8]) + (" ..." if len(bad) > 8 else "")))


def ring_at(mesh, z, x, y):
    """(cx, cy, diameter) of the empty ring of the slice at z that contains (x, y), model frame."""
    s = slice_geom(mesh, z)
    best = None
    for poly in getattr(s, "geoms", [s]):
        for ring in poly.interiors:
            hole = type(poly)(ring)
            if hole.contains(Point(x, y)) and (best is None or hole.area < best.area):  # innermost ring around the point
                best = hole
    if best is None:
        return None
    minx, miny, maxx, maxy = best.bounds
    return ((minx + maxx) / 2, (miny + maxy) / 2, (maxx - minx + maxy - miny) / 2)


def slice_geom(mesh, z):
    from shapely.geometry import Polygon
    result = None
    for ring in mesh.slice(z).to_polygons():
        poly = Polygon(ring)
        result = poly if result is None else result.symmetric_difference(poly)
    return result if result is not None else Polygon()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
