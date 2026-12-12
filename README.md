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
- `docs/bringup.md`: minimal soldering test plan for the first-article board (wired, one side)
- `docs/shopping-list.md`: electronics order list for one left + one right board (wireless Choc assumed)
- `docs/inventory.md`: purchase/inventory tracker for both halves
- `firmware/qmk/`: QMK bring-up firmware for the wired test; `firmware/zmk-config/`: ZMK (wireless). Both builds are local in Docker (`build.sh` in each) and generated pieces come from `tools/gen_firmware.py`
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
.venv/bin/python tools/check_nets.py build/main/pcbs/main.kicad_pcb   # nets vs layout/pin_map.yaml, both halves, polarity
.venv/bin/python tools/underglow_positions.py build/main/points/points.yaml build/main/pcbs/main.kicad_pcb docs/img/underglow.svg --count 6   # underglow proposal (wired build) (then SVG to PNG)
.venv/bin/python tools/gen_firmware.py   # ZMK overlays + layout, QMK bring-up keyboard, pin check
kicad-cli pcb drc --severity-all -o build/main/drc.rpt build/main/pcbs/main.kicad_pcb
tools/render_pcb.sh build/main/pcbs/main.kicad_pcb   # docs/img/pcb-front|back.svg/.png
/usr/bin/python3 tools/check_fab_rules.py build/route/main-routed.kicad_pcb fab/main-routed-fab.zip   # slots, rings, silk minimums, drill counts, zip freshness
tools/export_fab.sh                                  # gerbers + Excellon drills (oval slots as G85) of the routed board -> fab/main-routed-fab.zip (bare PCB order, no BOM/CPL: hand-soldered)
tools/route.sh                                       # Freerouting draft -> build/route/main-routed.kicad_pcb + drc.rpt (~10 min; needs the CLI in ~/.local/share/freerouting, see docs/research.md)
tools/render_pcb.sh build/route/main-routed.kicad_pcb docs/img routed   # docs/img/routed-front|back.png
npx ergogen ergogen/test-footprint -o build/test-footprint --clean
.venv/bin/python tools/pcb_clearance_check.py build/test-footprint/pcbs/test.kicad_pcb
kicad-cli pcb drc --severity-all -o build/test-footprint/drc.rpt build/test-footprint/pcbs/test.kicad_pcb
.venv/bin/python tools/footprint_print_stl.py build/test-footprint/pcbs/test.kicad_pcb build/print/footprint-fit-test.stl --svg docs/img/footprint-fit-test.svg
.venv/bin/python tools/footprint_print_stl.py build/main/pcbs/main.kicad_pcb build/print/encoder-fit-test.stl --refs S31,RE1,D31,JUG1,MH1 --svg docs/img/encoder-fit-test.svg   # encoder-region print (then SVG to PNG)
.venv/bin/python tools/render_pin_map.py layout/pin_map.yaml build/main/points/points.yaml docs/img/pin-map.svg --markdown docs/pin-map.md
```

## Status (2026-12-07)

- Phase 1 done: universal footprint (`ergogen/footprints/local/switch_mx_choc_reversible.js`, Choc v1 turned 180° + MX upright, socket courtyards) passes clearance check + KiCad DRC. Open: user prints `build/print/footprint-fit-test.stl` to check switch/socket fit on both faces and the SK12D07 power switch pins/legs (tab below the keys).
- Phase 2 done: 31 key points in `ergogen/config.yaml`, keycap check passes (`docs/img/points-overlay.png`).
- Phase 3 in progress: placement approved (`docs/img/placement.png`, decisions 15–18): nice!nano v2 / Pro Micro above C7, TRRS (serial, D2) + PTC + resistor + reset + power on the east edge, optional RGB status LED (wireless) above C6, LiPo 303759 under C4–C7, optional EC11 encoder 9 mm east of T5 (wired), 7 pinned M2 holes. Through-hole parts preferred. Part anchors = `ctrl_*` points.
- Pin map approved (decision 20, `docs/img/pin-map.png`).
- PCB stage A (2026-12-07): `build/main/pcbs/main.kicad_pcb` = outline (generated polygon from `tools/gen_outline.py`, 0.02 mm from the approved one) + 31 reversible switches + 31 reversible THT DO-35 diodes (`local/diode_tht_do35_reversible`) + 7 NPTH M2 holes, matrix nets per `layout/pin_map.yaml`; images `docs/img/pcb-front.png`, `pcb-back.png`. Hole 6 moved to (49.0, 36.2) (decision 21); DRC clean apart from accepted categories (62 MX pad↔Choc post NPTH 0.377 mm, 62 MX figure-8, lib warnings, unrouted).
- PCB stage B (2026-12-07): all parts placed with real footprints and pin-map nets in `pcbs.main` (MCU1, TRRS1, PTC, serial resistor, reset, JST + battery jumper, power switch, RGB LED + 3 resistors, EC11, 6 underglow LEDs (wired build only, 5 V), 3-pin external strip header JUG1 (VCC / D3 / GND, wired only)); table, moves, checks and the per-half polarity/assembly table are in `docs/plan.md` phase 3. DRC: only the accepted categories (62 + 62, library warnings, unrouted); `tools/check_nets.py` 0 failures; outline 144.9 x 118.7 mm (EC11 pins +2.05 mm east). Images `docs/img/pcb-front|back.png`, `underglow.png` (proposal), `placement.png`.
- Earlier status, paused at the time. Next: (1) SK6812MINI-E verified reverse-mount: cutout restored, LED on key-side face; open: 3.3 V is below its 3.7 V minimum; 3 mm RGB LED pitch (1.7 mm assumed) needs the real part. (2) User approves underglow positions (6 per half, wired only; decision 25), LED common cathode, part moves (reset +1.55, serial R +1.64, PTC +0.70, JST +2.4 mm north; encoder turned 90°; outline +2.05 mm), controller jumpers bridged before fitting the module. (3) Phase 4 (routing). Power switch SK12D07VG4 footprint on the test board, passes clearance check + DRC.
- Phase 4 draft (2026-12-07, decision 26): `tools/route.sh` autorouted the whole board with Freerouting v2.6.0: 0 unconnected, DRC only the accepted categories (62 + 62, library warnings); images `docs/img/routed-front|back.png`. Not reviewed by the user yet; details in `docs/plan.md` phase 4.
- Fab export (2026-12-08): `fab/main-routed-fab.zip` from `tools/export_fab.sh` (committed with the routed board `fab/main-routed.kicad_pcb`; pre-order fixes of decision 41 applied): 7 gerbers, PTH + NPTH drills, job file. Not yet uploaded to a fab; check it in the fab's online viewer / DFM first.
- Decisions 28-37 (2026-12-08): routing approved if checks pass; underglow positions approved, wired Pro Micro only (5 V); part moves and outline approved after fit tests (MX, Choc and encoder plates all fit; `build/print/*.stl` are committed); keymap decided (thumbs, numpad, system, mouse layers, vim RAISE; `firmware/zmk-config/`, scaffold unbuilt). EC11 terminal slots lengthened 1.0 → 1.25 mm (2.5x, fab slot rule; `local/rotary_encoder_ec11_ec12`), board re-checked and re-routed (0 unconnected). Decision 38: plated pads enlarged for bigger annular rings (ring table in `docs/plan.md`). The committed `encoder-fit-test.stl` has the longer slots.
- Current QMK keymap extracted: `docs/keymap/`.
- Open with user: confirm thumb mapping (`docs/keymap/img/keynames.png`); describe the lost numpad layer (left `c1_home` toggle); tenting mechanism (phase 5).
- Sourcing (2026-12-10): builds are one wireless Choc (low profile) and one wired MX + encoder. Owned: Choc switches (70), Choc sockets (50 + 50 in transit), Choc keycaps, diodes, nice!nano v2 x2, LiPo, round female headers, EC11 encoders, knobs (print if needed), USB cables, TRRS cable, 220 ohm resistors, MX switches and keycaps, 39 MX sockets. Ordering (Dec 2026): reset 50-pack, power switch 20-pack, TRRS 10-pack, PTC 10-pack (verify spec), MX sockets 110-pack, underglow 20-pack, JST set 10-pack (bent-pin, pending footprint). Skipped: RGB status LED and its resistors. PCBs ordered (check the Gerbers match the design). Open: JST right-angle footprint, DuPont pigtail source, case design (screw length, inserts, foam, feet, filament).
