# Case (phase 5, first draft, Choc v1, left half)

OpenSCAD is not installed (no sudo), so the model is Python: `case.py` (manifold3d + shapely, like `tools/footprint_print_stl.py`), board data in `board.py` from `build/route/main-routed.kicad_pcb`. Right half = X mirror (case is not reversible). No tenting mechanism yet (decision 10 open): `tent_hook()` in `case.py` is the marked hook, parameter `tent` accepts only `none`.

## Render and check

```sh
tools/render_case.sh          # build/case/{left,right}-{tray,plate,cover}.stl, fit-test-{left,right}-{tray,plate,cover}.stl, wired/ variant, checks, docs/img/case-*.png
.venv/bin/python case/case.py --fastener insert --foam 1      # any PARAMS key as --name value
.venv/bin/python tools/case_check.py [same parameters]        # PCB collision / alignment report, exit 1 on failure
```

## Parameters (top of `case.py`, `PARAMS`)

`controller` nice_nano | pro_micro, `mcu_socketed` (default on) + `mcu_socket_h` 4.5, `trrs`, `encoder`, `underglow`, `strip_header`, `battery`, `status_led` (variant); `wall` 2.5, `gap` 0.6 (PCB edge to cavity), `plate_t` 1.3, `plate_gap` 2.2, `cut` 13.8 + `cut_comp` (tune with the fit test); `fastener` boss | insert; `bottom_t`, lip, battery pocket, opening sizes, `fit_window`. Heights of parts are in `TOP_HEIGHTS` / `FLOOR_HEIGHTS` with their source or "assumed".

## Result (defaults: wireless nice!nano, left)

Outer 151.1 x 124.8 mm. Height 11.3 mm over the keys now (bottom plate 2.0 + floor depth 5.7 (6.5 less `floor_trim` 0.8) + PCB 1.6 + plate seat 2.0; was 14.0 before the 2026-12-29 fit-test fix), 18.5 mm over the raised controller bump (superseded by the low-profile numbers below); Choc stem and keycap come on top. Wired Pro Micro (TRRS, encoder, underglow, strip header): floor depth 9.0 (strip header), 16.5 / 23.0 mm. Floor depth = tallest floor-side part (LiPo stack 2.5 diode + 3.0 cell + 0.5 swell = 6.0, JST 6.0) + 0.5.

## Three pieces (2026-12-29)

Two pieces needed supports under the plate (plate and controller bump at different heights). Now:

1. **Tray** (`*-tray.stl`): floor, walls to a ledge that carries the plate, rim round it, 7 standoffs, LiPo ribs (wire gap at the north-east corner, leaving north), USB / power notches open at the top. Print floor down.
2. **Plate** (`*-plate.stl`): flat, 1.3 mm, key cutouts, a window over the controller zone and the north-east corner (the USB notch and lever slot would otherwise leave that corner a loose chip), 7 boss on the underside. Print top face down. It sits on the tray ledge inside the rim; its top face is 2.0 mm over the PCB top (`plate_seat`, measured on the fit-test print).
3. **Cover** (`*-cover.stl`): roof and walls over the window, wall cut out of the Choc keycap outlines (17.5 x 16.5 + 0.2), USB / lever notches open at the bottom, reset pin hole in the roof. Print roof down. It sits on the plate top and the tray rim; **it has no fastener and no pins yet**: glue or double-sided tape along the plate seam (pins into the plate were dropped: the plate there is too narrow for a hole, `cover_pins` is off) (open decision, screw lugs on the tray are the alternative).

Assembly: switches into the plate cutouts, PCB (module and lever fitted) onto the switches, drop into the tray, M2 screws from below through the tray standoffs into the plate bosses, cover on top. PETG or ASA, 0.2 mm layers, 0.4 nozzle, 4 walls, 20-30 % infill (plate 100 %), no supports. Screws: M2 self-tapping, about 9.6 mm (M2 x 10 pokes 0.4 mm into the 0.3 mm top skin; the pilot is blind, 1.5 mm, 1.7 mm deep: the plate top is the switch seat, 2.0 mm over the PCB, so that is all the grip a plate boss can have). `fit-test-*-{tray,plate,cover}.stl` slice the controller edge, the power lever and two keys (S24 over S23) out of each piece: print them first.

## Assumed (not measured), all in `case.py`

Plate thickness 1.3 (research: 1.2-1.5), USB receptacle / plug overmold sizes, TRRS opening 8 x 7 and bore height, heights of PTC (8), resistors, LED, reset, EC11, Choc socket (2.0), JST (4.8 measured), header stack, module thickness; LiPo lead side north-east (`battery_lead_side`, user choice 2026-12-29); M2 insert bore 3.0. Verified by `tools/case_check.py`: pads / drills / bodies inside the cavity with at least 0.5 mm, part bodies grown by 0.5 mm clear of both printed parts (volume 0), hole alignment sliced from the meshes (0.000 mm), opening centres against the connectors. The check proves the model is consistent with the board; it does not prove the assumed heights.

## Low-profile wireless case (2026-12-10 scope)

Scope: wireless Choc left/right only, as thin and flat as possible, no encoder, no built-in tenting, printed M2 bosses, no inserts. Defaults are the thin set: `bottom_t` 2.0, `floor_clear` / `top_clear` 0.3, `roof_t` 1.2, `battery_swell` 0.3, status LED off. Measured 2026-12-25: JST 4.8 mm, controller female headers (round) 4.5 mm, now the default (`mcu_socketed` true, `mcu_socket_h` 4.5; `mcu_header_h` 2.54 is the solder-direct option). Result: 13.6 mm over the keys (floor depth 6.5), 18.7 mm over the controller bump (module stack 4.5 + 1.6 + 1.0 = 7.1 over the PCB); M2 screw about 11.7 mm. Wired Pro Micro (strip header sets the floor): floor depth 8.8, 15.9 / 21.9 mm, screw 14.0. The LiPo stack (diode 2.5 + cell 3.4 measured + 0.3 swell = 6.2) now sets the floor; the JST (4.8) is 1.4 mm below it, so `--jst direct` no longer changes anything. The USB receptacle (3.26) clears the PCB (hangs to 1.24 above it). Battery measured 65.5 x 37.4 x 3.4 mm; the pocket is shifted 2.6 mm west (`battery_offset`) so the cell clears the MH5 standoff (1.85 mm). A thinner case needs a thinner cell.

Space and stiffness options (all `--name value`): `jst right_angle|direct`, `mcu_header_h` (solder-direct module height over the PCB; below about 3.3 mm the USB receptacle needs a PCB cutout), `mcu_socketed` / `mcu_socket_h`, `plate_t`, `plate_seat`, `floor_trim`, `bottom_t`, `wall`, `plate_ribs` (ribs under the plate in the webs between key cutouts, rib_gap 0.2 over the PCB: stiffer plate at zero thickness), `foam`.

External mounting, no screws: `mount magnet` puts `mount_count` (4) pockets for 5 x 1.5 mm disc magnets (glued in, open to the outer face, 0.5 mm skin) and a 2 mm alignment-pin hole 5.5 mm beside each, placed clear of the screw counterbores. The stand carries the matching magnets and pins. `mount none` removes them.

Checks: `tools/case_check.py` 0 failures (vertical margin follows `floor_clear` / `top_clear`). Environment: manifold3d must be below 4 (`pip install "manifold3d<3.1"`); previews use `--no-sandbox` for headless Chromium.

## Tenting options (superseded: tenting is external, see above)

1. Magnets + wedges: magnet pockets in the bottom plate (6 x 2 mm needs a locally thicker plate, 2.4 -> about 3.5), wedge angle free; case stays flat, no cavity change; wedge height at 151 mm width = 26 mm per 10 degrees.
2. 1/4"-20 insert for a tripod: one boss of 8-10 mm depth under the centre (below the battery frame or south thumb area), floor depth unchanged but the boss must avoid the LiPo rib frame and diodes; local outer pad on the bottom plate.
3. Flip-out legs: hinge pockets in the bottom plate edge (3 mm deep) and leg slots; cheap, 5-15 degrees; legs add width; pockets thicken the plate locally or cut into the wall.
4. (built-in fixed tent for wired builds, decision 25) wedge-shaped bottom: floor depth grows on the high side; screw lengths per standoff differ.
