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

## Run

```sh
npm install                       # ergogen 4.3.0
python3 -m venv .venv && .venv/bin/pip install shapely
npx ergogen ergogen/test-footprint -o build/test-footprint --clean
.venv/bin/python tools/pcb_clearance_check.py build/test-footprint/pcbs/test.kicad_pcb
kicad-cli pcb drc --severity-all -o build/test-footprint/drc.rpt build/test-footprint/pcbs/test.kicad_pcb
```

## Status (2026-12-07)

- Done: research, layout extraction, interview, phase 1 footprint (`ergogen/footprints/local/switch_mx_choc_reversible.js`, default Choc v1 turned 180° + MX upright) passing `tools/pcb_clearance_check.py`.
- Phase 1 KiCad DRC passes (`docs/plan.md`). Next: 3D/socket-body check (open), then phase 2.
- Open with user: battery size, tenting mechanism, QMK branch location (`docs/decisions.md`, marked **open**).
