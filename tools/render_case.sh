#!/usr/bin/env bash
# Build the case STLs (left/right top + bottom + fit tests) into build/case/ (wireless nice!nano) and build/case/wired/
# (wired Pro Micro: TRRS, encoder, underglow, strip header), check both against the PCB, and write the preview PNGs.
# Usage: tools/render_case.sh [extra case.py parameters, e.g. --fastener insert]   (needs build/route/main-routed.kicad_pcb)
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
WIRED=(--floor_trim 0 --controller pro_micro --trrs true --encoder true --underglow true --strip_header true)
$PY case/case.py --out build/case "$@"
$PY case/case.py --out build/case/wired "${WIRED[@]}" "$@"
$PY tools/case_check.py "$@"
$PY tools/case_check.py "${WIRED[@]}" "$@"
$PY tools/case_preview.py build/case docs/img
