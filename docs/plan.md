# Plan

Phases; each ends with something to check before moving on.

1. **Universal footprint.** `ergogen/footprints/local/switch_mx_choc_reversible.js`: reversible MX (upright) + Choc v1 (turned 180°) hotswap, from ceoloide geometry.
   - Done: Ergogen test board (`ergogen/test-footprint`, 4 keys + 1 key at −30°) passes `tools/pcb_clearance_check.py`: min hole/copper 0.273 mm, min hole/hole 0.391 mm, 10 accepted MX figure-8 hole overlaps (0.16 mm, same as ceoloide reversible MX). Image: `docs/img/universal-footprint-test.png`.
   - Choc v2: only with clipped corner post (`choc_v2_post_holes: false`); see decisions 1b.
   - KiCad 9.0.8 DRC (`kicad-cli pcb drc`, 2026-12-07): 0 copper clearance/short/hole-clearance errors. Remaining: 16 edge clearance (1U test outline; pads pass the cell edge), 10 hole_to_hole (the accepted MX figure-8 overlaps), 5 `local` library warnings, 30 unconnected (unrouted).
   - Socket bodies: footprint has MX + Choc socket courtyards on both faces (`include_courtyards`, from perigoso/keyswitch-kicad-library). KiCad DRC flags `courtyards_overlap` between keys: clean at 19.05 mm, flagged at 15 mm (verified). MX and Choc outlines of one key overlap by design (one type populated).
   - Fit test: `tools/footprint_print_stl.py` → `build/print/footprint-fit-test.stl` (2 keys, 1.6 mm, holes +0.15 mm, pads engraved 0.3 mm on both faces, arrow on front points to MX pins). Preview `docs/img/footprint-fit-test.png`. **Open:** user prints it and checks MX + Choc v1 switches and sockets on both faces.
   - Front/back via stitching of the from/to nets (do in phase 3/4).
   - Watch in phase 3: outer Choc pads reach ±9.575 mm, past the 19.05 mm cell edge; neighbours on the same layer must be re-checked on the full layout.
2. **Ergogen points.** `ergogen/config.yaml` with the 31 keys (grid-snapped) from `layout/keys_left.csv`. Verify: points preview overlays `original.svg`.
   - Done (2026-12-07): 31 points. `tools/check_points.py` vs measured layout: only the decided snaps move (C7 0.110 mm; T4/T5 0.10°, T5 0.039 mm). Image: `docs/img/points-overlay.png`.
   - Keycap overlap check (same tool; caps are checked here, not as PCB courtyards, because courtyards have no height and would flag caps against neighbouring sockets). Min gap: Choc v1 17.5 × 16.5 and MBK 17.5 × 17.5: 1.55 mm; MX 18 × 18: 1.05 mm (19.05 grid). Thumbs are not the limit. Warn < 0.5 mm, fail on overlap.
3. **Outline + PCB.** Tight outline, controller area, mounting holes, reversible nice!nano / Pro Micro, diodes, power switch, reset, JST battery (LiPo under the PCB) behind a solder jumper, RGB status LED, underglow, optional TRRS jack for wired QMK split (connect before USB). Pin map uses only the 18 Pro Micro pins (matrix 12 + status 3 + underglow 1 + split serial 1 = 17); serial on D0–D3.
   - Placement approved (2026-12-07): `docs/img/placement.png` from `tools/render_placement.py` (ctrl_* points in `ergogen/config.yaml`). Outline 142 × 119 mm; 7 M2 holes found automatically (2 mm keep-out from switches, sockets, diodes, parts).
   - Parts, through-hole first (decision 9):

     | Part | Package | Face | Notes |
     |---|---|---|---|
     | Diode ×31 | 1N4148 DO-35, 7.62 mm pitch | back | in the row gap north of each switch; silkscreen cathode on both faces |
     | nice!nano v2 / Pro Micro | 2 × 12 header | top | above C7, USB north; reversible via solder jumpers (ceoloide `mcu_nice_nano`) |
     | TRRS jack | PJ-320A | top | north edge, east of controller; VCC on tip, GND on sleeve |
     | PTC fuse ~200 mA | radial THT | top | TRRS VCC |
     | Resistor 220 Ω | axial THT, standing | top | TRRS serial |
     | Reset | PTS636 THT tact | top | |
     | Power switch | SK12D07VG4 THT right-angle slide, 4 mm lever | top | east edge (decision 19); footprint `local/power_switch_sk12d07` (on test board + fit-test print) |
     | Status LED | 3 mm RGB, 4-pin THT | top | above C6; turned 180° on the right half, so no jumpers needed |
     | LED resistors ×3 | axial THT, standing | top | |
     | Battery connector | JST-PH S2B-PH-K THT | back | under controller; LiPo under the keys (C4–C7) |
     | Battery jumper | solder jumper | back | bridge for nice!nano only (decision 3b) |
     | Underglow | SK6812MINI-E | back | SMD only (no THT equivalent at this size); J-leads, easy |

   - Encoder (decision 18): optional EC11 at `ctrl_encoder`, 9 mm east of T5; T5 diode at key-local (−2.0, +8.75) instead of (0, +8.7). Mounting holes pinned as `ctrl_hole_*` points; `tools/render_placement.py` checks them (all clear, min +0.00 mm beyond the 2 mm keep-out).
   - Pins: approved map in `layout/pin_map.yaml` (decision 20); image `docs/img/pin-map.png`, table `docs/pin-map.md` (`tools/render_pin_map.py`).
   - Stage A done (2026-12-07), `ergogen/config.yaml` pcbs.main: outline, 31 switches (nets COLn / `<key>_A`), 31 diodes (`<key>_A` to ROWn; `local/diode_tht_do35_reversible`: plated 0.9 mm holes, 7.62 mm pitch, body + cathode band on both silk layers; key-local (0, +8.7), T5 (−2.0, +8.75)), 7 NPTH M2 holes. Outline: Ergogen/makerjs cannot build it from operations (unions of touching shapes, inward offset fail), so `tools/gen_outline.py` writes it as a polygon from `render_placement.py`; `tools/check_outline.py` measures 0.023 mm Hausdorff. Images `docs/img/pcb-front.png`, `pcb-back.png` (`tools/render_pcb.sh`). Finding: Choc outer pads (±9.575 mm) were not in the hole keep-out; `ctrl_hole_6` (48.0, 38.7) overlaps the C3-top pad → moved to (49.0, 36.2) (decision 21), pads now in the keep-out. Stage B: controller, TRRS, LED, power, reset, JST, encoder, underglow.
4. **Route.** KiCad 8 manual routing, DRC, gerbers. Order bare PCBs (JLCPCB).
5. **Case (Choc).** OpenSCAD + BOSL2 from Ergogen DXF: integrated plate top, bottom with foam space and battery pocket, deployable tenting. Flag `controller = nice_nano | pro_micro` (USB-C vs micro-USB opening, TRRS opening, battery pocket only for nice!nano). Test-print a plate section first.
6. **Firmware.** New zmk-config repo, shield for the reversible board (left/right overlays), physical layout from CSV, keymap ported from `docs/keymap/keymap.yaml` (QMK `handwired/dowhiletrue`), status-LED module.
7. **MX case** later.
