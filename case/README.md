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

## Three pieces (2026-12-29, second layout)

Outline: convex hull of PCB + gap + wall (smooths the stepped north edge and the south edge by the thumb keys, fills the south-west notch up to the thumb keys and the east notch from the power switch to the encoder extension; diagonal edges, `tools/render_case_outline.py` -> `docs/img/case-outline.png`).

1. **Tray** (`*-tray.stl`): full footprint, floor with 7 standoffs and the LiPo ribs (wire gap at the north-east corner, leaving north). Walls end at the PCB underside (flat top, z = 0); a ledge under the PCB edge (1.0 mm, left out beside floor-side pads and parts) carries the PCB. Floor down, no supports.
2. **Plate** (`*-plate.stl`): flat 1.3 mm switch plate, 2.0 mm over the PCB top. Key cutouts, one boss (MH6, the only hole far from the edge), a window for the controller zone and the north-east corner, and a cut from the nearest edge to each of the other six holes for the cover tabs. The plate edge is 0.2 mm inside the cavity; a lip of the cover lies 0.2 mm above it, so the plate is held between the cover lip (above) and the switches and MH6 boss on the PCB (below). Top face down.
3. **Cover** (`*-cover.stl`): perimeter frame from the tray top (z = 0) up to a sloped top: 10.2 mm over the PCB top at the controller (roof and partition walls included), flat to the south end of the controller window, then a straight drop to 3.0 mm over the PCB top (`front_h`) at the south end. A top skin over everything inside the walls except the keycaps (opening = keycap footprints closed up with a 6 mm radius, so the gaps between the thumb keys and the main block stay open; the cover hugs the keys, not the PCB outline), from z 3.8 up to the sloped top; it is also the lip that holds the plate edge, six tabs (boss + corridor fully embedded in the wall, z 1.6-4.0; 2.4-3.2 mm wide) holding the screw material of the edge holes, USB-C shaped (stadium) notch open at the bottom, a rectangular lever slot (open at the bottom) that flares out through the east wall as a rounded bevel (to 3 mm larger per side and on top at the outer face), one reset pin hole in the otherwise flat roof. Printed bottom down.

Assembly: tray; PCB (module and lever fitted) onto the ledge and standoffs; the plate with its switches onto the PCB (pins into the hotswap sockets, the plate rests at the switch seat); cover lowered over everything (lip over the plate edge, tabs through the plate cut-outs onto the PCB top, USB and lever through the open-bottom notches); six M2 x 10 from below through standoff, PCB and into the tabs (pilot 1.5 mm, 2.1 mm deep); one M2 at MH6 into the plate boss (1.7 mm deep: M2 x 8, or M2 x 10 pokes 0.4 mm). PETG or ASA, 0.2 mm layers, 0.4 nozzle, 4 walls, 20 % infill.

Printing: tray and plate need no supports. The cover prints bottom down and **does need support**: under the controller roof (22 x 33 mm at 9-10 mm), under the partition walls (they start at the PCB top, 1.6 mm up) and under the six tabs (1.6 mm gap). Alternatives if that is too much: split the controller roof off as a lid, or flatten the controller part of the cover. `fit-test-*-{tray,plate,cover}.stl` slice the controller edge, the power lever, two keys (S24, S23) and the MH5 tab out of each piece.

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

The tray wall is raised under the USB, plug-recess and power openings (to the bottom of the opening, 0.15 mm side clearance to the cover slot), so the cover slots are filled and each opening shows as one complete outline once the cover is on.

Print settings (Snapmaker U1, Orca) and a log of tweaks: `print-settings.md`.

Fit-test print 2 (2026-12-29): USB opening lowered 2.5 mm (`usb_z_shift`, measured); plate underside pocketed over the through-pin diode pads (`diode_relief_h` 0.7, margin 1.0) and ribs kept off them, because the leads lifted the plate (and with it the cover); the power-switch bevel is now symmetric, with the tray top ramping down to the wall top at the outer face.

Cover interior, attempt 1 "smooth" (`skin_style smooth`, 2026-12-29): the top opening is the hull of the main key block and the hull of the thumb cluster (keycap envelopes + 1.5 mm), joined by 10 mm fillets; the north edge is the outside north edge offset in by the tightest key distance (equal skin thickness until the controller window); the inner wall is pushed out to follow the opening plus the lip (1.4 mm), so wall and skin edge are as smooth as the opening; the plate outline follows the opening too (no longer the PCB outline steps). `skin_style keys` gives the earlier keycap-following opening. Next try: a blocky interior.

Cover interior, attempt 3 "blocky" (`--skin_style blocky`, 2026-12-30): the opening is one axis-aligned rectangle per key column plus one for the thumb cluster (keys + 1.5 mm), no fillets or taper; the north and south edges step column by column; slivers under 8 mm between the rectangles are closed; wall and plate offsets use square (mitre) corners. Default stays `smooth` (attempt 2). Render: `docs/img/case-cover-blocky.png`; STLs when built with `--out build/case/blocky`.

Cover interior, attempt 4 "waffle" (`--skin_style waffle`, 2026-12-30; too far): one square hole per key, 0.8 / 1.7 mm webs between them.

Cover interior, attempt 5 "cutouts" (`--skin_style cutouts`, 2026-12-30): two snug holes. Main: the convex hull of all rows and columns taken as one piece (`skin_margin` 0 beyond the 0.2 mm cap margin). Thumb cluster: the keys at their real rotation; neighbours with the same angle are joined by their full hull, neighbours that step by 15 degrees only by the narrow neck of the gap (`skin_neck` 2 mm from both keys), so the pointy wedge of cover between them stays (its tip tapers to a hairline). `skin_web` 1.5 mm of cover is kept between the two holes; the top keeps the slope. Loose skin islands are folded into the holes and the checker requires one cover body. Render: `docs/img/case-cover-cutouts.png`; STLs with `--out build/case/cutouts`.

Cover interior, attempt 7 (2026-12-30): in `cutouts` the main (rows and columns) hole is now orthogonal: one rectangle per key column, merged, so the north and south edges step column by column with horizontal and vertical edges only; every corner (convex and reflex) is rounded with `skin_r` 2 mm, and the margin (about 0.9 mm) keeps the key corners inside the rounded corners. The thumb cluster is unchanged for now. The plate now runs under the hull of both holes so it stays one piece.

Cover interior, attempt 8 (2026-12-30): the `cutouts` thumb hole is built the same way as the main hole: every thumb key as a rotated rectangle (edges at 0, 15 and 30 degrees and 90 degrees to those), keys at the same angle merged into one oriented rectangle, all corners rounded 2 mm; the narrow slivers of cover between neighbouring keys close up, so there are no hairline wedges any more.

Cover interior, attempt 9 (2026-12-30): `cutouts` is one hole. The cover between the main hole and the thumb hole is removed by a vertical line going up from the west edge of the west-most thumb key (to the south edge of the row/column section) and a vertical line going down from the east edge of the row/column section (until it meets the thumb section); corners rounded 2 mm.

Default cover interior (2026-12-30): `skin_style cutouts` (attempt 9, the blocky winner). `smooth` (attempt 2), `blocky`, `waffle` and `keys` remain as options via `--skin_style`.

Bottom and reset (2026-12-30): no magnet or pin pockets on the bottom plate any more (`mount` default none; the magnet option is still in the code). Reset access is a round 1.9 mm paper-clip hole through the roof with a guide tube (1.2 mm wall) running down to 0.55 mm above the button top, so the clip cannot wander about inside; the hole is cut through the tube. The button height (4.3 mm) is assumed, as before.

USB height (2026-12-30): measured, the USB-C receptacle starts 3 mm above the PCB top (nice!nano build), so the opening is now 4.1..8.36 (receptacle + 1 mm tolerance) and the tray filler under it is taller. `usb_port_h` 3.0 replaces the earlier -2.5 shift, which went the wrong way (print 2 had the opening too low, not too high).
