"""pcbnew steps of the routing pipeline (system python3 with the KiCad module; the .venv has no pcbnew).

Usage:
  /usr/bin/python3 tools/route_pcb.py dsn  board.kicad_pcb out.dsn
  /usr/bin/python3 tools/route_pcb.py ses  board.kicad_pcb in.ses out.kicad_pcb [--pour]
dsn  exports the Specctra design (net classes from board.kicad_pro, existing tracks and vias included).
ses  imports the Freerouting session into the board, optionally adds a GND pour on both copper layers, refills all
     zones and saves. Prints track / via counts and unconnected pads after import.
"""
import math
import sys

import pcbnew

EDGE_CLEARANCE_MM = 0.5      # copper to board edge / cutout / NPTH hole edge (KiCad DRC treats NPTH holes as edge)
GND_NET = "GND"
KEEP_ALIVE = []              # SWIG: zone.SetOutline keeps a reference to the polygon set; freeing it crashes the export
ROUTER_CLEARANCE_MM = 0.15   # Freerouting adds this itself next to a keepout (class clearance), so deflate by less


def add_gnd_pour(board):
    """Add a GND zone on F.Cu and B.Cu covering the board outline bounding box (clipped to the outline when filled)."""
    net = board.FindNet(GND_NET)
    box = board.GetBoardEdgesBoundingBox()
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        zone = pcbnew.ZONE(board)
        zone.SetLayer(layer)
        zone.SetNet(net)
        zone.SetMinThickness(pcbnew.FromMM(0.2))
        zone.SetLocalClearance(pcbnew.FromMM(0.2))
        zone.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        zone.SetThermalReliefGap(pcbnew.FromMM(0.25))
        zone.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.3))
        zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        outline = pcbnew.VECTOR_VECTOR2I()
        for corner in (box.GetOrigin(), pcbnew.VECTOR2I(box.GetRight(), box.GetTop()),
                       pcbnew.VECTOR2I(box.GetRight(), box.GetBottom()), pcbnew.VECTOR2I(box.GetLeft(), box.GetBottom())):
            outline.append(corner)
        zone.AddPolygon(pcbnew.VECTOR_VECTOR2I(outline))
        board.Add(zone)


def add_keepouts(board):
    """Temporary (in-memory only) copper keepouts so the router honours the edge clearance.

    The Specctra export knows neither cutouts nor NPTH holes; the board edge only gets the class clearance. Keepout =
    bounding box minus the outline shrunk by the edge clearance (cutouts grow), plus a ring around every NPTH hole.
    """
    margin = pcbnew.FromMM(EDGE_CLEARANCE_MM - ROUTER_CLEARANCE_MM + 0.01)
    outline = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(outline)
    box = board.GetBoardEdgesBoundingBox()
    box.Inflate(pcbnew.FromMM(2))
    keepout = pcbnew.SHAPE_POLY_SET()
    keepout.NewOutline()
    for corner in (box.GetOrigin(), pcbnew.VECTOR2I(box.GetRight(), box.GetTop()), pcbnew.VECTOR2I(box.GetRight(), box.GetBottom()),
                   pcbnew.VECTOR2I(box.GetLeft(), box.GetBottom())):
        keepout.Append(corner)
    outline.Deflate(margin, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, board.GetDesignSettings().m_MaxError)
    keepout.BooleanSubtract(outline)
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                size = pad.GetDrillSize()
                radius = max(size.x, size.y) // 2 + margin
                centre = pad.GetPosition()
                keepout.NewOutline()
                for step in range(24):
                    angle = 2 * math.pi * step / 24
                    keepout.Append(centre.x + int(radius * math.cos(angle) / math.cos(math.pi / 24)),
                                   centre.y + int(radius * math.sin(angle) / math.cos(math.pi / 24)))
    keepout.Simplify()
    keepout.Fracture()
    for index in range(keepout.OutlineCount()):
        single = pcbnew.SHAPE_POLY_SET()
        single.AddOutline(keepout.COutline(index))
        zone = pcbnew.ZONE(board)
        zone.SetIsRuleArea(True)
        zone.SetLayerSet(pcbnew.LSET.AllCuMask())
        zone.SetDoNotAllowTracks(True)
        zone.SetDoNotAllowVias(True)
        zone.SetDoNotAllowCopperPour(True)
        zone.SetDoNotAllowPads(False)
        zone.SetDoNotAllowFootprints(False)
        KEEP_ALIVE.append(single)
        zone.SetOutline(single)
        board.Add(zone)


def count(board):
    tracks = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    return len(tracks), len(vias)


def do_dsn(board_path, dsn_path):
    board = pcbnew.LoadBoard(board_path)
    lock_tracks(board, True)
    add_keepouts(board)
    if not pcbnew.ExportSpecctraDSN(board, dsn_path):
        sys.exit("DSN export failed")
    print(f"wrote {dsn_path}; tracks/vias before routing: {count(board)}")


def do_ses(board_path, ses_path, out_path, pour):
    board = pcbnew.LoadBoard(board_path)
    lock_tracks(board, True)
    if not pcbnew.ImportSpecctraSES(board, ses_path):
        sys.exit("SES import failed")
    print(f"tracks/vias after import: {count(board)}")
    lock_tracks(board, False)
    if pour:
        add_gnd_pour(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(out_path, board)
    print(f"wrote {out_path}")


def lock_tracks(board, locked):
    """Footprint-generated tracks (jumper bridges, switch vias) must stay: lock them while Freerouting / the import run."""
    for track in board.GetTracks():
        track.SetLocked(locked)


def main(argv):
    if len(argv) == 3 and argv[0] == "dsn":
        do_dsn(argv[1], argv[2])
    elif len(argv) in (4, 5) and argv[0] == "ses":
        do_ses(argv[1], argv[2], argv[3], "--pour" in argv[4:])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
