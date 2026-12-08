# Plan

Phases; each ends with something to check before moving on.

1. **Universal footprint.** `ergogen/footprints/local/switch_mx_choc_reversible.js`: reversible MX (upright) + Choc v1 (turned 180°) hotswap, from ceoloide geometry.
   - Done: Ergogen test board (`ergogen/test-footprint`, 4 keys + 1 key at −30°) passes `tools/pcb_clearance_check.py`: min hole/copper 0.273 mm, min hole/hole 0.391 mm, 10 accepted MX figure-8 hole overlaps (0.16 mm, same as ceoloide reversible MX). Image: `docs/img/universal-footprint-test.png`.
   - Choc v2: only with clipped corner post (`choc_v2_post_holes: false`); see decisions 1b.
   - KiCad 9.0.8 DRC (`kicad-cli pcb drc`, 2026-12-07): 0 copper clearance/short/hole-clearance errors. Remaining: 16 edge clearance (1U test outline; pads pass the cell edge), 10 hole_to_hole (the accepted MX figure-8 overlaps), 5 `local` library warnings, 30 unconnected (unrouted).
   - Socket bodies: footprint has MX + Choc socket courtyards on both faces (`include_courtyards`, from perigoso/keyswitch-kicad-library). KiCad DRC flags `courtyards_overlap` between keys: clean at 19.05 mm, flagged at 15 mm (verified). MX and Choc outlines of one key overlap by design (one type populated).
   - Fit test: `tools/footprint_print_stl.py` → `build/print/footprint-fit-test.stl` (2 keys, 1.6 mm, holes +0.15 mm, pads engraved 0.3 mm on both faces, arrow on front points to MX pins). Preview `docs/img/footprint-fit-test.png`. **Open:** user prints it and checks MX + Choc v1 switches and sockets on both faces.
   - Encoder-region fit test: `.venv/bin/python tools/footprint_print_stl.py build/main/pcbs/main.kicad_pcb build/print/encoder-fit-test.stl --refs S31,RE1,D31,JUG1,MH1 --svg docs/img/encoder-fit-test.svg` (T5 key S31, EC11 RE1, its diode, strip header JUG1, hole MH1; 31 x 37 mm plate, same settings as the footprint test; preview `docs/img/encoder-fit-test.png`, annotated `docs/img/encoder-fit-diagram.png` from `tools/encoder_fit_diagram.py`). **Open:** user prints it to validate the moved parts.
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
     | Status LED | 3 mm RGB, 4-pin THT, common cathode (resistors on the GPIO side) | top | above C6; turned 180° on the right half, so no jumpers needed |
     | LED resistors ×3 | axial THT, standing | top | |
     | Battery connector | JST-PH S2B-PH-K THT | back | under controller; LiPo under the keys (C4–C7) |
     | Battery jumper | solder jumper | back | bridge for nice!nano only (decision 3b) |
     | Underglow | SK6812MINI-E | top (key-side face) | SMD only; reverse mount, lens down through a 3.6 x 3.1 mm PCB cutout (leads sit halfway up the body, datasheet rev 04 p.4); J-leads, easy |
     | Underglow strip header | 1x3 pin header 2.54 mm, THT, column along Y | case-floor face (body), soldered from the key-side face | strip option, wired builds only (decision 25) |

   - Encoder (decision 18): optional EC11 at `ctrl_encoder`, 9 mm east of T5; T5 diode at key-local (−2.0, +8.75) instead of (0, +8.7). Mounting holes pinned as `ctrl_hole_*` points; `tools/render_placement.py` checks them (all clear, min +0.00 mm beyond the 2 mm keep-out).
   - Pins: approved map in `layout/pin_map.yaml` (decision 20); image `docs/img/pin-map.png`, table `docs/pin-map.md` (`tools/render_pin_map.py`).
   - Stage A done (2026-12-07), `ergogen/config.yaml` pcbs.main: outline, 31 switches (nets COLn / `<key>_A`), 31 diodes (`<key>_A` to ROWn; `local/diode_tht_do35_reversible`: plated 0.9 mm holes, 7.62 mm pitch, body + cathode band on both silk layers; key-local (0, +8.7), T5 (−2.0, +8.75)), 7 NPTH M2 holes. Outline: Ergogen/makerjs cannot build it from operations (unions of touching shapes, inward offset fail), so `tools/gen_outline.py` writes it as a polygon from `render_placement.py`; `tools/check_outline.py` measures 0.023 mm Hausdorff. Images `docs/img/pcb-front.png`, `pcb-back.png` (`tools/render_pcb.sh`). Finding: Choc outer pads (±9.575 mm) were not in the hole keep-out; `ctrl_hole_6` (48.0, 38.7) overlaps the C3-top pad → moved to (49.0, 36.2) (decision 21), pads now in the keep-out. Stage B: controller, TRRS, LED, power, reset, JST, encoder, underglow.
   - Stage B done (2026-12-07), `ergogen/config.yaml` pcbs.main, nets from `layout/pin_map.yaml`:

     | Ref | Footprint | Nets / notes |
     |---|---|---|
     | MCU1 | `ceoloide/mcu_nice_nano`, reversible, `reverse_mount: false`, `only_required_jumpers`, labels = pin names (F4, D3 ...) | west = RAW column on the left half; ceoloide instruction silk off |
     | TRRS1 | `ceoloide/trrs_pj320a`, reversible + symmetric | tip (and ring 1, shorted by the footprint) `TRRS_VCC`, ring 2 `TRRS_SERIAL`, sleeve GND; origin shifted to the body's north edge, barrel sticks out of the north edge |
     | F1, R1 | `local/passive_tht_2pin` | PTC 5.08 mm radial `VCC`-`TRRS_VCC`; 220 ohm standing `SERIAL`-`TRRS_SERIAL` |
     | RST1 | `ceoloide/reset_switch_tht_top`, turned 90° | GND-RST |
     | JST1 | `ceoloide/battery_connector_jst_ph_2`, reversible | `BAT_P`, GND; body on the case-floor face, bridge the jumper pair on the other face |
     | JP1 | `local/solder_jumper` | `BAT_P` - `BAT_SW`, open: bridge for nice!nano only (decision 3b) |
     | PWR1 | `local/power_switch_sk12d07` | common `BAT_SW`, ON throw `RAW` |
     | LED1 + RLR1/RLG1/RLB1 | `local/led_rgb_3mm_tht` (common cathode), `local/passive_tht_2pin` | GPIO `LED_x` - resistor - `LED_x_K` - LED; common on GND; lead pitch 1.7 mm (parameter, check the part) |
     | RE1 | `local/rotary_encoder_ec11_ec12` (ceoloide copy: param `terminal_drill_length`, config 1.25 so the A/B/C/S1/S2 slots are 1.25 x 0.5 mm = 2.5x, JLCPCB slot rule; pad 1.6 x 1.1 unchanged, ring 0.175 mm at the ends), reversible | A `LED_R`, C `LED_G`, common B `GND`, push S1 `COL7`, S2 `t5_thumb_A` |
     | UG1-6 | `local/led_sk6812mini_e_underglow` (ceoloide copy: cutout kept, F.CrtYd fix, pads 0.3 mm further out to clear the cutout by 0.5 mm), reversible, `reverse_mount: true`, key-side face, lens through the cutout | VCC, GND, chain `UNDERGLOW` > `UG_1` ... `UG_6` (wired build only, 5 V); count/positions: proposal `docs/img/underglow.png` (`tools/underglow_positions.py`), 6 LEDs: south strip and east side, no room elsewhere; LiPo constraint dropped |
     | JUG1 | `local/pin_header_1x3` (new): 3 plated holes 1.0 mm / 1.7 mm pad, 2.54 mm pitch in a column along Y, silk and courtyard on both faces, labels `5V` `DAT` `GND` + `UG STRIP` / `WIRED ONLY` | pin 1 (north, square) `VCC`, pin 2 `UNDERGLOW` (D3, parallel with UG1 DIN), pin 3 `GND`; point `ctrl_strip_header` (121.1, 1.2): below C7, beside UG1, reachable from the case interior |

   - Plated-hole pad rings (2026-12-08, enlarged copper only, drills unchanged; `ergogen/config.yaml` params, local copies of the ceoloide mcu / trrs / reset / jst footprints gained `pad_size` / `pad_extra`, EC11 `terminal_pad` / `mounting_pad_extra`, LED `flat_marker`). Limits: board edge 0.5 mm, hole clearance 0.25 mm (KiCad project rule, `tools/pcb_setup.py`), courtyards, copper gaps 0.2 mm.

     | Part | Pad before | Pad now | Ring now (before) |
     |---|---|---|---|
     | Diodes D1-D31 (0.9) | 1.8 | 2.0 | 0.55 (0.45) |
     | MCU1 sockets (1.0) | 1.7 | 1.8 | 0.40 (0.35); jumper vias stay 0.8 / 0.4 (ring 0.2): footprint tracks need 0.2 mm |
     | TRRS1 slots (0.9 x 1.5 / 2.6) | 1.6 x 2.2 / 1.6 x 3.3 | 1.7 x 2.3 / 1.7 x 3.4 | 0.40 (0.35) |
     | RST1 (1.0) | 1.7 | 1.8 | 0.40 (0.35) |
     | JST1 (0.75) | 1.2 x 1.75 | 1.5 x 1.9 | 0.375 sides / 0.575 ends (0.225 / 0.5) |
     | PWR1 pins (0.9) / leg slots (0.8 x 1.6) | 1.6 / 1.4 x 2.2 | 1.7 / 1.4 x 2.4 | 0.40 / 0.30 sides, 0.40 ends (0.35 / 0.30, 0.30) |
     | LED1 (0.9) | 1.4 | 1.49 | 0.295 (0.25); pitch 1.7 mm limits it, silkscreen flat marker as two stubs |
     | RLR/RLG/RLB (0.9) | 1.6 | 1.65 | 0.375 (0.35); courtyard vs D24 limits it |
     | F1 PTC, R1 (0.9) | 1.6 | 1.6 | 0.35; east pad 0.5 mm from the board edge, R1 silkscreen |
     | JUG1 (1.0) | 1.7 | 1.8 | 0.40 (0.35); 0.74 mm between pads |
     | RE1 terminal slots (0.5 x 1.25) | 1.6 x 1.1 | 1.8 x 1.3 | 0.275 ends / 0.40 sides (0.175 / 0.30); 1.85 left 0.2504 mm to the S31 NPTH hole (limit 0.25), 1.8 gives 0.269 mm |
     | RE1 mounting slots (2.3 x 1.5) | 2.6 x 1.8 | 3.1 x 2.3 | 0.40 (0.15) |
     | UG1-6 vias (0.4) | 0.8 | 0.9 | 0.25 (0.20); 1.0 breaks the 0.2 mm clearance to the footprint tracks |

     Checks: clearance minima hole/hole 0.391, hole/copper 0.250 (was 0.273), copper/copper 0.153; DRC unchanged categories; test board identical. Re-routed (799 s): 0 unconnected, DRC 62 + 62 + 89 only, check_nets 0 failures.

   - Moves from the approved placement (real pads are bigger than the part rectangles): reset +1.55 mm, serial resistor +1.64 mm, PTC +0.70 mm (all north, east strip: reset pads sit 6.5 mm apart and met the power switch leg); JST +2.4 mm north (mating plug zone met the C7-home diode); LED resistors +1.3 mm east (decision 27), spaced 3.0 mm, standing along Y. `ctrl_encoder` rotation 30 → 120 in T5's frame (EC11 square to the board, pins east; 30 left the pads on T5's holes). Outline 142.81 → 144.86 mm wide (+2.05 mm east: EC11 pins), height unchanged; `render_placement.PARTS` sizes now cover real pad extents (PTC 5.7 wide, LED resistors 7.6 × 3.4, encoder 13 × 16.1). No keys or holes moved.
   - Checks (2026-12-07): `tools/pcb_clearance_check.py` 781 pads, min hole/hole 0.391, hole/copper 0.273, copper/copper 0.153 (deliberate 0.15 mm gap of the ceoloide JST jumper pads, pad-local clearance); `kicad-cli pcb drc`: 62 copper_edge_clearance + 62 hole_to_hole (accepted), 87 lib_footprint_issues (`local`/`ceoloide` library not configured), 326 unconnected (unrouted), nothing else; `tools/check_nets.py` 0 failures (matrix counts, controller pins both halves, parts, RAW/BAT path, polarity). Test board output byte-identical.
   - Polarity per half (`tools/check_nets.py` checks the nets; the assembly rule makes the right half correct):

     | Part | Left half | Right half (board flipped) | Assembly rule |
     |---|---|---|---|
     | nice!nano / Pro Micro | module on F, components toward the PCB, USB north, RAW pin west; rows 1-4: bridge the F jumper pads (straight) | module on B (top after flipping), RAW pin east in board frame; rows 1-4: bridge the B jumper pads (crossed); rows 5-12 swap columns, firmware pin list per half (`docs/pin-map.md`) | bridge the 8 jumper pads on the module's own face before fitting the module (ceoloide intends the opposite face; the approved top-face, components-down layout puts them under the module); silk labels on each face are the pin names of a module fitted on that face |
     | TRRS PJ-320A | symmetric footprint: tip/ring 1 VCC, ring 2 SERIAL, sleeve GND | identical | none; fit from the top face, cable out north |
     | PTC, resistors, reset, solder jumper | not polarized | same | none |
     | JST-PH S2B-PH-K | body on B (floor side), bridge the F jumper pair; seen from the body: -1 mm GND, +1 mm BAT_P | body on F (floor side), bridge the B jumper pair; same view | bridge before fitting the controller (F pair lies under it); match the LiPo lead polarity to the connector once; the other pair gives reversed polarity |
     | Power switch SK12D07VG4 | pin 1 (ON throw) in the RAW hole, ON at the north end | part turned so the lever still faces the edge: physical pin 3 lands in the RAW hole, lever toward the north end is ON again | none; silk "ON" valid on both faces |
     | RGB LED 3 mm | insert from F, flat edge west (silk), common cathode square pad | insert from B, turned 180° (flat edge east as seen from B) | turn 180° on the right half (decision 15); silk on both faces |
     | EC11 encoder | A = LED_R, C = LED_G | A and C swap sides (common B stays centre); push switch symmetric | firmware: swap the two encoder pins on the right half; no hardware change |
     | SK6812MINI-E | top face (F), lens down through the cutout | top face of the flipped board (B), lens down through the cutout | footprint reversible (vias join both pad sets); pin-1 marker on both faces; body 0.92 mm above the PCB, plate (Choc ~2.2 mm) needs no pocket |
     | Underglow strip header JUG1 | column along Y, pin 1 (north) `VCC` (5V), pin 2 `UNDERGLOW` (DAT), pin 3 `GND`; body on B (floor side) | identical net order north to south; body on F (floor side) | none: flipping the board mirrors X only, so a Y column keeps its order and the nets never swap (the LED / MCU swaps are all X-direction). Plug from the floor side, pin 1 (square pad, `5V`) north; wired builds only |
4. **Route.** Autorouted draft done (decision 26), user review next, then manual fixes in KiCad, final DRC, gerbers, order bare PCBs (JLCPCB).
   - Pipeline `tools/route.sh [passes] [--pour]`: copy of `build/main` board -> `tools/pcb_setup.py` (writes `main.kicad_pro`: net classes + design rules; KiCad 9 keeps them there, not in the pcb, and Ergogen cannot emit it) -> `tools/route_pcb.py dsn` (pcbnew in `/usr/bin/python3`; existing footprint tracks/vias locked = fixed; temporary keepouts for 0.5 mm clearance to outline, SK6812 cutouts and every NPTH hole, since the DSN export knows neither) -> Freerouting v2.6.0 CLI -> `route_pcb.py ses` (import, unlock, refill) -> `build/route/main-routed.kicad_pcb` + `drc.rpt`. `build/main` is never touched. Re-run it after every Ergogen regeneration; manual edits in the routed file are lost on re-route.
   - Rules: Default 0.2 mm track / 0.15 clearance, via 0.6/0.3; Power class (GND, VCC, RAW, BAT_P, BAT_SW, TRRS_VCC) 0.5 mm / 0.2 clearance; fab minimums 0.127 / 0.127, edge 0.5, hole clearance 0.25 (all in `tools/pcb_setup.py`).
   - Result (6 passes + optimizer, 631 s): 0 unconnected, 0 clearance / short / track-width errors; DRC = 62 copper_edge_clearance + 62 hole_to_hole (both accepted, MX pad / figure-8) + 89 lib_footprint_issues warnings. `check_nets.py` 0 failures, `pcb_clearance_check.py` passes on the routed board.
   - Optional `--pour`: GND zones on F.Cu and B.Cu; DRC adds 1 starved thermal (LED1 pin 2); off by default, user decision.
   - Fab export (2026-12-08): `tools/export_fab.sh` → `fab/main-routed-fab.zip`: F/B Cu, mask, silk, Edge.Cuts gerbers, PTH and NPTH Excellon (metric, absolute origin, oval holes as routed slots), job file, drill maps; no paste, BOM or CPL (hand-soldered). Drill counts match the board (PTH 118 round + 15 slots + 202 vias, NPTH 257 round + 62 slots). Smallest drill 0.3 mm (vias), plated slots 0.5 mm wide. Fab concerns to confirm in the fab's DFM: 1.25 x 0.5 mm plated EC11 slots, 0.377 mm MX pad to Choc-post NPTH (the 62 accepted edge-clearance items).
   - Manual left: review the draft (diagonal tracks, long detours, wide power run along the west edge on B), check track-to-hotswap-socket-body room, silk/refs, tune power width, optionally add the pour, final DRC + gerbers.
5. **Case (Choc).** OpenSCAD + BOSL2 from Ergogen DXF: integrated plate top, bottom with foam space and battery pocket, deployable tenting. Flag `controller = nice_nano | pro_micro` (USB-C vs micro-USB opening, TRRS opening, battery pocket only for nice!nano). Test-print a plate section first.
6. **Firmware.** New zmk-config repo, shield for the reversible board (left/right overlays), physical layout from CSV, keymap ported from `docs/keymap/keymap.yaml` (QMK `handwired/dowhiletrue`), status-LED module.
7. **MX case** later.
