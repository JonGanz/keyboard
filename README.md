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
- `docs/keymap/`: current QMK keymap (`keymap.yaml`, tool-neutral) + layer images; regenerate with `tools/qmk_keymap/render.sh`

## Run

```sh
git submodule update --init       # ergogen/footprints/ceoloide
npm install                       # ergogen 4.3.0
python3 -m venv .venv && .venv/bin/pip install shapely manifold3d pyyaml
npx ergogen ergogen -o build/main -d --clean
.venv/bin/python tools/check_points.py build/main/points/points.yaml layout/keys_left.csv --svg docs/img/points-overlay.svg
npx ergogen ergogen/test-footprint -o build/test-footprint --clean
.venv/bin/python tools/pcb_clearance_check.py build/test-footprint/pcbs/test.kicad_pcb
kicad-cli pcb drc --severity-all -o build/test-footprint/drc.rpt build/test-footprint/pcbs/test.kicad_pcb
.venv/bin/python tools/footprint_print_stl.py build/test-footprint/pcbs/test.kicad_pcb build/print/footprint-fit-test.stl --svg docs/img/footprint-fit-test.svg
```

## Status (2026-12-07)

- Done: research, layout extraction, interview, phase 1 footprint (`ergogen/footprints/local/switch_mx_choc_reversible.js`, default Choc v1 turned 180° + MX upright) passing `tools/pcb_clearance_check.py`.
- Phase 1 KiCad DRC passes, incl. socket courtyards. Open: user prints `build/print/footprint-fit-test.stl` and checks switch/socket fit on both faces.
- Phase 2 done: `ergogen/config.yaml` points match the layout, keycap check passes (`docs/img/points-overlay.png`). Next: phase 3 (outline + PCB).
- Open with user: battery size, tenting mechanism, QMK branch location (`docs/decisions.md`, marked **open**).
