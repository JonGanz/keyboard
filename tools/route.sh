#!/bin/sh
# Autorouted DRAFT (decision 26): Ergogen board -> Freerouting -> build/route/main-routed.kicad_pcb.
# Usage: tools/route.sh [passes] [--pour]      (default 6 passes, ~10 min, no GND pour; 2nd arg --pour adds a GND zone on both layers)
# Needs: kicad pcbnew module in the SYSTEM python (/usr/bin/python3), Freerouting CLI (see docs/research.md, "Routing tools").
# Never touches build/main: works on a copy in build/route/.
set -eu
here=$(cd "$(dirname "$0")/.." && pwd)
passes=${1:-6}
pour=${2:-}
src=$here/build/main/pcbs/main.kicad_pcb
out=$here/build/route
fr=${FREEROUTING:-$HOME/.local/share/freerouting/cli/freerouting-cli}

mkdir -p "$out"
cp "$src" "$out/main.kicad_pcb"
python3 "$here/tools/pcb_setup.py" "$out/main.kicad_pcb"          # net classes + design rules -> main.kicad_pro
cd /tmp                                                           # untrusted binary: run from a neutral cwd
/usr/bin/python3 "$here/tools/route_pcb.py" dsn "$out/main.kicad_pcb" "$out/main.dsn"
start=$(date +%s)
"$fr" -de "$out/main.dsn" -do "$out/main.ses" -mp "$passes" >"$out/freerouting.log" 2>&1
echo "freerouting: $(( $(date +%s) - start )) s, log $out/freerouting.log"
grep -E "completed in .* \(" "$out/freerouting.log" | sed 's/.*Auto-routing pass/pass/' | tail -3
/usr/bin/python3 "$here/tools/route_pcb.py" ses "$out/main.kicad_pcb" "$out/main.ses" "$out/main-routed.kicad_pcb" $pour
cp "$out/main.kicad_pro" "$out/main-routed.kicad_pro"
kicad-cli pcb drc --severity-all -o "$out/drc.rpt" "$out/main-routed.kicad_pcb" | tail -3
