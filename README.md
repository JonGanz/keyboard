# Split keyboard: ZMK + Ergogen

Goal: wireless split keyboard matching the key layout of `original.svg` (31 keys/half), without the palm rest. One reversible PCB (left or right, MX or Choc hotswap). Deliverables: PCB gerbers for fab, 3D-printable case, ZMK firmware.

## Pipeline

1. `layout/keys_left.csv` (from SVG) → Ergogen `config.yaml` (points, outlines, pcb)
2. Ergogen → unrouted KiCad 8 PCB + DXF outlines
3. KiCad: route, DRC, export gerbers/BOM/CPL → JLCPCB/PCBWay
4. DXF outlines → OpenSCAD case → STL
5. zmk-config repo: shield + keymap + physical layout → GitHub Actions `.uf2`

## Docs

- `docs/layout-analysis.md`: existing layout measured
- `docs/research.md`: Ergogen, ZMK, hardware findings
- `docs/decisions.md`: open questions and answers
- `docs/plan.md`: phases
- `docs/pin-map.md`: controller pins per half (from `layout/pin_map.yaml`)
- `docs/inventory.md`: purchase/inventory tracker for both halves
- `docs/keymap/`: current QMK keymap (`keymap.yaml`, tool-neutral) + layer images; regenerate with `tools/qmk_keymap/render.sh`

## Run

```sh
git submodule update --init       # ergogen/footprints/ceoloide
npm install                       # ergogen 4.3.0
python3 -m venv .venv && .venv/bin/pip install shapely manifold3d pyyaml
npx ergogen ergogen -o build/main -d --clean
.venv/bin/python tools/check_points.py build/main/points/points.yaml layout/keys_left.csv --svg docs/img/points-overlay.svg
.venv/bin/python tools/gen_outline.py build/main/points/points.yaml ergogen/config.yaml   # only after changing points / part sizes
.venv/bin/python tools/check_outline.py build/main/points/points.yaml build/main/outlines/board.dxf
.venv/bin/python tools/pcb_clearance_check.py build/main/pcbs/main.kicad_pcb
kicad-cli pcb drc --severity-all -o build/main/drc.rpt build/main/pcbs/main.kicad_pcb
tools/render_pcb.sh build/main/pcbs/main.kicad_pcb   # docs/img/pcb-front|back.svg/.png
.venv/bin/python tools/render_hole_options.py build/main/points/points.yaml docs/img/hole-6-options.svg   # then SVG to PNG
npx ergogen ergogen/test-footprint -o build/test-footprint --clean
.venv/bin/python tools/pcb_clearance_check.py build/test-footprint/pcbs/test.kicad_pcb
kicad-cli pcb drc --severity-all -o build/test-footprint/drc.rpt build/test-footprint/pcbs/test.kicad_pcb
.venv/bin/python tools/footprint_print_stl.py build/test-footprint/pcbs/test.kicad_pcb build/print/footprint-fit-test.stl --svg docs/img/footprint-fit-test.svg
.venv/bin/python tools/render_pin_map.py layout/pin_map.yaml build/main/points/points.yaml docs/img/pin-map.svg --markdown docs/pin-map.md
```

## Status (2026-12-07)

- Phase 1 done: universal footprint (`ergogen/footprints/local/switch_mx_choc_reversible.js`, Choc v1 turned 180° + MX upright, socket courtyards) passes clearance check + KiCad DRC. Open: user prints `build/print/footprint-fit-test.stl` to check switch/socket fit on both faces and the SK12D07 power switch pins/legs (tab below the keys).
- Phase 2 done: 31 key points in `ergogen/config.yaml`, keycap check passes (`docs/img/points-overlay.png`).
- Phase 3 in progress: placement approved (`docs/img/placement.png`, decisions 15–18): nice!nano v2 / Pro Micro above C7, TRRS (serial, D2) + PTC + resistor + reset + power on the east edge, optional RGB status LED (wireless) above C6, LiPo 303759 under C4–C7, optional EC11 encoder 9 mm east of T5 (wired), 7 pinned M2 holes. Through-hole parts preferred. Part anchors = `ctrl_*` points.
- Pin map approved (decision 20, `docs/img/pin-map.png`).
- PCB stage A (2026-12-07): `build/main/pcbs/main.kicad_pcb` = outline (generated polygon from `tools/gen_outline.py`, 0.02 mm from the approved one) + 31 reversible switches + 31 reversible THT DO-35 diodes (`local/diode_tht_do35_reversible`) + 7 NPTH M2 holes, matrix nets per `layout/pin_map.yaml`; images `docs/img/pcb-front.png`, `pcb-back.png`. Open: `ctrl_hole_6` hits the Choc outer pad of C3 top (needs a new spot, see plan).
- Next: stage B (controller, TRRS, LED, power, ...) with real footprints (ceoloide submodule + local) and the pin map nets, then KiCad DRC; power switch picked (SK12D07VG4, decision 19); footprint `ergogen/footprints/local/power_switch_sk12d07.js` on the test board, passes clearance check + DRC; `ctrl_power` rotated -90 (lever east), real body + pins in `docs/img/placement.png`.
- Current QMK keymap extracted: `docs/keymap/`.
- Open with user: confirm thumb mapping (`docs/keymap/img/keynames.png`); describe the lost numpad layer (left `c1_home` toggle); tenting mechanism (phase 5).
