#!/bin/sh
# Export fab files (gerbers + Excellon drills + zip) for a routed KiCad board.
# Usage: tools/export_fab.sh [board.kicad_pcb] [out-dir]   (defaults: build/route/main-routed.kicad_pcb, fab)
# Bare PCB order: copper, mask, silk, edge, plated and non-plated drills with oval holes as routed slots.
# No paste layers and no BOM/CPL: all parts are hand-soldered (decision 9).
set -eu
pcb=${1:-build/route/main-routed.kicad_pcb}
out=${2:-fab}
name=$(basename "$pcb" .kicad_pcb)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts \
  --subtract-soldermask -o "$tmp/" "$pcb" >/dev/null
kicad-cli pcb export drill --format excellon --drill-origin absolute --excellon-units mm \
  --excellon-oval-format route --excellon-separate-th --generate-map --map-format gerberx2 -o "$tmp/" "$pcb" >/dev/null

mkdir -p "$out"
rm -f "$out/$name-fab.zip"
(cd "$tmp" && zip -q -j "$OLDPWD/$out/$name-fab.zip" ./*)
echo "$out/$name-fab.zip"
unzip -l "$out/$name-fab.zip" | tail -n +4
