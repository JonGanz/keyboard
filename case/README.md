# Case (phase 5, first draft, Choc v1, left half)

OpenSCAD is not installed (no sudo), so the model is Python: `case.py` (manifold3d + shapely, like `tools/footprint_print_stl.py`), board data in `board.py` from `build/route/main-routed.kicad_pcb`. Right half = X mirror (case is not reversible). No tenting mechanism yet (decision 10 open): `tent_hook()` in `case.py` is the marked hook, parameter `tent` accepts only `none`.

## Render and check

```sh
tools/render_case.sh          # build/case/{left,right}-{top,bottom}.stl, fit-test-{left,right}.stl, wired/ variant, checks, docs/img/case-*.png
.venv/bin/python case/case.py --fastener insert --foam 1      # any PARAMS key as --name value
.venv/bin/python tools/case_check.py [same parameters]        # PCB collision / alignment report, exit 1 on failure
```

## Parameters (top of `case.py`, `PARAMS`)

`controller` nice_nano | pro_micro, `mcu_socketed`, `trrs`, `encoder`, `underglow`, `strip_header`, `battery`, `status_led` (variant); `wall` 2.5, `gap` 0.6 (PCB edge to cavity), `plate_t` 1.3, `plate_gap` 2.2, `cut` 13.8 + `cut_comp` (tune with the fit test); `fastener` boss | insert; `bottom_t`, lip, battery pocket, opening sizes, `fit_window`. Heights of parts are in `TOP_HEIGHTS` / `FLOOR_HEIGHTS` with their source or "assumed".

## Result (defaults: wireless nice!nano, left)

Outer 151.1 x 124.8 mm. Height 14.0 mm over the keys (bottom plate 2.4 + floor depth 6.5 + PCB 1.6 + plate 3.5), 18.5 mm over the raised controller bump; Choc stem and keycap come on top. Wired Pro Micro (TRRS, encoder, underglow, strip header): floor depth 9.0 (strip header), 16.5 / 23.0 mm. Floor depth = tallest floor-side part (LiPo stack 2.5 diode + 3.0 cell + 0.5 swell = 6.0, JST 6.0) + 0.5.

## Print

Top shell upside down (plate face on the bed), bottom plate flat. PETG or ASA, 0.2 mm layers, 0.4 nozzle, 4 walls, 20-30 % infill (plate area 100 % if it flexes), no supports needed except the roof of the USB / TRRS openings (bridging). Boss mode: M2 self-tapping x about 12 mm (computed 12.1; 14.6 wired). Print `fit-test-*.stl` first: it checks the USB, power-switch lever slot, reset pin hole, plug recess; the plate cutout size needs a print of a key area (`footprint-fit-test.stl` plate is not this case's plate).

## Assumed (not measured), all in `case.py`

Plate thickness 1.3 (research: 1.2-1.5), PCB-to-plate 2.2, USB receptacle / plug overmold sizes, TRRS opening 8 x 7 and bore height, heights of PTC (8), resistors, LED, reset, EC11, Choc socket (2.0), JST (6.0), header stack, module thickness; LiPo lead side east (`battery_lead_side`); M2 insert bore 3.0. Verified by `tools/case_check.py`: pads / drills / bodies inside the cavity with at least 0.5 mm, part bodies grown by 0.5 mm clear of both printed parts (volume 0), hole alignment sliced from the meshes (0.000 mm), opening centres against the connectors. The check proves the model is consistent with the board; it does not prove the assumed heights.

## Low-profile wireless case (2026-12-10 scope)

Scope: wireless Choc left/right only, as thin and flat as possible, no encoder, no built-in tenting, printed M2 bosses, no inserts. Defaults are the thin set: `bottom_t` 2.0, `floor_clear` / `top_clear` 0.3, `roof_t` 1.2, `battery_swell` 0.3, status LED off. Result: 13.4 mm over the keys (floor depth 6.3), 16.5 mm over the controller bump; `--jst direct` 13.2 / 16.3. The LiPo stack (diode 2.5 + cell 3.0 + 0.3 swell) is the floor; the JST (6.0) is only 0.2 mm above it, so wiring direct saves little. A thinner case needs a thinner cell.

Space and stiffness options (all `--name value`): `jst right_angle|direct`, `mcu_header_h` (module height over the PCB; below about 3.3 mm the USB receptacle needs a PCB cutout, so 2.54 stays), `mcu_socketed`, `plate_t`, `plate_gap`, `bottom_t`, `wall`, `plate_ribs` (ribs under the plate in the webs between key cutouts, rib_gap 0.2 over the PCB: stiffer plate at zero thickness), `foam`.

External mounting, no screws: `mount magnet` puts `mount_count` (4) pockets for 5 x 1.5 mm disc magnets (glued in, open to the outer face, 0.5 mm skin) and a 2 mm alignment-pin hole 5.5 mm beside each, placed clear of the screw counterbores. The stand carries the matching magnets and pins. `mount none` removes them.

Checks: `tools/case_check.py` 0 failures (vertical margin follows `floor_clear` / `top_clear`). Environment: manifold3d must be below 4 (`pip install "manifold3d<3.1"`); previews use `--no-sandbox` for headless Chromium.

## Tenting options (superseded: tenting is external, see above)

1. Magnets + wedges: magnet pockets in the bottom plate (6 x 2 mm needs a locally thicker plate, 2.4 -> about 3.5), wedge angle free; case stays flat, no cavity change; wedge height at 151 mm width = 26 mm per 10 degrees.
2. 1/4"-20 insert for a tripod: one boss of 8-10 mm depth under the centre (below the battery frame or south thumb area), floor depth unchanged but the boss must avoid the LiPo rib frame and diodes; local outer pad on the bottom plate.
3. Flip-out legs: hinge pockets in the bottom plate edge (3 mm deep) and leg slots; cheap, 5-15 degrees; legs add width; pockets thicken the plate locally or cut into the wall.
4. (built-in fixed tent for wired builds, decision 25) wedge-shaped bottom: floor depth grows on the high side; screw lengths per standoff differ.
