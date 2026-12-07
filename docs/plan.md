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
4. **Route.** KiCad 8 manual routing, DRC, gerbers. Order bare PCBs (JLCPCB).
5. **Case (Choc).** OpenSCAD + BOSL2 from Ergogen DXF: integrated plate top, bottom with foam space and battery pocket, deployable tenting. Flag `controller = nice_nano | pro_micro` (USB-C vs micro-USB opening, TRRS opening, battery pocket only for nice!nano). Test-print a plate section first.
6. **Firmware.** New zmk-config repo, shield for the reversible board (left/right overlays), physical layout from CSV, keymap ported from QMK branch, status-LED module.
7. **MX case** later.
