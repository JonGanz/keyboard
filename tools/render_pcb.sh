#!/bin/sh
# Render both faces of a KiCad PCB to docs/img/pcb-front|back.svg/.png (back view mirrored).
# Usage: tools/render_pcb.sh build/main/pcbs/main.kicad_pcb [docs/img]
# Needs kicad-cli and the headless Chromium from CLAUDE.md.
set -eu
pcb=${1:?usage: render_pcb.sh board.kicad_pcb [out-dir]}
out=${2:-docs/img}
chrome=$(ls ~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell | head -1)

render() { # name layers extra-args...
  name=$1 layers=$2
  shift 2
  kicad-cli pcb export svg --layers "$layers" --exclude-drawing-sheet --page-size-mode 2 \
    --mode-single --theme "KiCad Classic" "$@" -o "$out/pcb-$name.svg" "$pcb"
  python3 "$(dirname "$0")/mark_holes.py" "$pcb" "$out/pcb-$name.svg" "$@"
  size=$(sed -n 's/.*width="\([0-9.]*\)mm" height="\([0-9.]*\)mm".*/\1 \2/p' "$out/pcb-$name.svg" | head -1)
  w=$(echo "$size" | awk '{printf "%d", $1 * 3.7795 + 1}')
  h=$(echo "$size" | awk '{printf "%d", $2 * 3.7795 + 1}')
  "$chrome" --no-sandbox --hide-scrollbars --force-device-scale-factor=2 --default-background-color=FFFFFFFF \
    --screenshot="$out/pcb-$name.png" --window-size="$w,$h" "file://$(realpath "$out/pcb-$name.svg")" >/dev/null 2>&1
}

render front "Edge.Cuts,F.Cu,F.SilkS,F.CrtYd"
render back "Edge.Cuts,B.Cu,B.SilkS,B.CrtYd" --mirror
