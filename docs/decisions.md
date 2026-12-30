# Decisions

Format: question → answer (date). Open items have no answer.

## Hardware

1. Switch type → Choc v1 for this build; PCB also supports Choc v2 and MX; 19.05 pitch; hotswap always (2026-12-07). Wider cap gaps accepted.
   - 1a. → Option B (2026-12-07): one universal reversible PCB; MX upright + Choc turned 180° in one custom footprint; no per-key LEDs; optional underglow. Choc v1 stem is symmetric, so turning it has no effect on keycaps.
   - 1b. Choc v2: full support impossible with MX upright; the corner post (1.6 mm, at ±5, −5.15 after turning) lands in the MX "to" pad. Footprint offers `choc_v2_support` + `choc_v2_post_holes: false` (5.0 mm centre hole, clip post off v2 switches). → Default v1 only, 4.1 mm centre hole (2026-12-07). v2 option stays in the footprint, off. Enabling costs MX centre post 0.5 mm play.

### Choc rotation × v2 check (phase 1)

`tools/pcb_clearance_check.py` on the test board, MX upright:

| Choc rotation | v1 | v2 with post holes | v2, post clipped |
|---|---|---|---|
| 0° | fails (pin holes overlap MX pins/pads) | fails | – |
| 90° | fails (posts + pads collide) | fails | – |
| 180° | **passes** (0.273 mm min) | fails (post in MX pad) | **passes** (0.273 mm min) |
| 270° | fails | fails | – |
2. Controller → nice!nano v2 × 2, owned (order of 2022-11-13; confirmed 2026-12-07).
   - 2a. → PCB also takes Pro Micro clones for wired QMK; case gets an optional controller flag (2026-12-07). Wired split uses the 18 Pro Micro pins only.
   - 2b. Wired split link → TRRS jack, optional part (2026-12-07). Cables easy to find. Considered USB-C 6-pin (GCT USB4125-GF-A: serial on tied CC pins fails with e-marked cables) and 16-pin (0.5 mm pitch, too fine to hand-solder). Hot-plug shorts accepted; user connects the link before USB.
   - 2c. TRRS protection → resettable fuse (~200 mA) on VCC + series resistor (~220 Ω) on serial; optional parts with the jack (2026-12-07).
3. Battery → 303759 LiPo, 3.7 V 700 mAh × 2, owned (order of 2022-11-13): 3.0 × 37 × 59 mm (2026-12-07).
   - 3a. Placement → under the PCB in the case floor, below the key area; case about 3.5 mm thicker; JST jack near the controller (2026-12-07).
   - 3b. Pro Micro safety → solder jumper on the battery line, bridged only for nice!nano; Pro Micro RAW gets ~4.8 V from USB and would overcharge a connected LiPo (2026-12-07).
4. Extras → power switch + reset (2026-12-07). Dongle: open to it; firmware-only, no PCB impact, defer.
   - 4a. → RGB status LED per half, 3 GPIO (2026-12-07). Optional, wireless only (decision 16).
   - 4b. → Optional underglow (reversible SK6812MINI-E, populate on bottom face), 1 GPIO (2026-12-07).

## Layout

5. → Snap C7 to grid and T4/T5 to 30° (2026-12-07). See `docs/img/layout-annotated.png`.
6–7. Outline and holes → new outline sized to keys + controller/battery bay; holes re-placed (2026-12-07).

## Build

8. → Reversible (each PCB usable as left or right) (2026-12-07).
9. PCB assembly → self-solder everything (2026-12-07). Prefer through-hole parts wherever possible (2026-12-07).
10. Case → start with Choc case; plate printed into case top; MX case later. Deployable tenting (not fixed) (2026-12-07). Tenting mechanism **open** (magnets + wedges, 1/4"-20 tripod insert, splitkb puck, flip-out legs).
11. CAD → OpenSCAD (user has some experience) unless it falls short (2026-12-07). User also considering SolidCraft (open-source Rust parametric CAD, early development, has an MCP server for Claude Code).
12. Firmware → new zmk-config repo; port keymap from user's QMK branch (2026-12-07). QMK branch: https://github.com/JonGanz/qmk_firmware/tree/keyboard/jong (2026-12-07). Extracted to `docs/keymap/` (board `handwired/<orig>`, commit 7ba194f). Thumb mapping (QMK L50–L53 = T1–T4, L40 = T5) inferred from geometry: **open**, user to confirm. User remembers a numpad layer toggled from left `c1_home`; not found on GitHub (53 branches, 18 repos, gist) or under ~ / C:\Users: likely unpushed and lost; to be re-described by user.
13. Socket body check → courtyards in the footprint (DRC) + printed fit-test plate; no 3D models (2026-12-07).
14. Keycap collision → separate keycap overlap check on Ergogen points in phase 2, not in the courtyard (2026-12-07).
15. Phase 3 placement (`docs/img/placement.png`: controller above C7, east strip TRRS/PTC/R/reset/power, LED above C6, LiPo under C4–C7, 7 M2 holes) → approved (2026-12-07).
16. Optional features via solder jumpers (2026-12-07): RGB status LED is for wireless only; on wired builds its pins go to the encoder (A/B). Wired = desk setup, where an encoder is most useful; encoder bulk/height runs against the portable wireless build.
17. TRRS link protocol → serial, 1 pin on D2; keep D0/D1 (I2C) off the matrix for a possible OLED (2026-12-07). Encoder location options: see `docs/img/encoder-options.png` (`tools/render_encoder_options.py`): dedicated spot 1U east of C7 (stock EC11, outline 142 → 154 mm wide) / shared T5 / shared C7 bottom (both need bent legs). Offset study (`docs/img/encoder-t5-offset.png`, `tools/encoder_study/`): stock EC11 at T5 works offset 9 mm east (board frame) if T5's diode moves 2 mm west (min gap 0.37 mm, outline +2.5 mm, knob ≤ 30 mm) or 13.2 mm off with the diode in place (outline +4.4 mm); T5 sockets left unsoldered when the encoder is fitted.
18. Encoder → optional EC11 sharing T5, offset A: shaft 9 mm due east of T5 (7.75 E / 4.5 N in T5's frame), body square to the board; T5's diode moves 2 mm west (key-local (−2.0, +8.75)); T5 sockets unsoldered when the encoder is fitted; case plate gets an encoder cutout (2026-12-07). Point `ctrl_encoder` in `ergogen/config.yaml`.
19. Power switch → SK12D07VG4: generic SK12D07 SPDT slide switch, through-hole, right-angle, 4 mm lever, 8.7 × 4.4 mm body, 300 mA / 50 V DC (Shou Han datasheet; listings say 500 mA). PCB pattern: 3 pins at 2.0 mm pitch plus 2 frame legs at ±4.15 mm, all on one line, 2.2 mm behind the body front face; lever centre 2.55 mm above the PCB, ±1 mm from body centre (drawing `docs/ref/sk12d07vg-drawing.png`, from https://www.aliexpress.com/item/1005009279486655.html; datasheet https://datasheet.lcsc.com/datasheet/pdf/a6c7058a1128e5bef978d377dd232af8.pdf?productCode=C431547). Stays at `ctrl_power` (body front 1 mm inside the PCB edge). Case wall gets 0.5 mm thicker there, plus a smooth, shallow notch around the lever (2026-12-07). Source: https://www.aliexpress.com/item/1005010652835713.html.
20. Pin map (`layout/pin_map.yaml`, `docs/img/pin-map.png`, `docs/pin-map.md`) → approved (2026-12-07): controller components facing the PCB, USB north; solder jumpers on rows 1–4 only (ceoloide `only_required_jumpers`), so rows 5–12 swap columns on the right half and firmware gets a pin list per half. Matrix col2row 5 × 7 (ROW1–5 west, COL5–7 west, COL1–4 east); thumbs ROW5 × COL3–7, encoder push = T5. D2 serial, D3 underglow, D4/C6/D1 status LED R/G/B (R/G = encoder A/B on wired builds), D0 spare (D0/D1 = OLED I2C on wired Pro Micro builds, left half only).
21. Hole 6 clashed with the C3-top Choc pad (placement keep-out ignored pads; now included) → move to option A (49.0, 36.2), 2.69 mm, full 2 mm head keep-out (`docs/img/hole-6-options.png`) (2026-12-07).
22. Status RGB LED → common cathode (2026-12-07). Lead pitch open until a part is chosen (footprint `pitch`, 1.7 mm placeholder).
23. Stage B part moves → approved (2026-12-07): reset +1.55 mm, serial resistor +1.64 mm, PTC +0.70 mm, JST +2.4 mm north; encoder turned 90° (knob position unchanged); outline 145 × 119 mm (+2.05 mm east).
24. Controller and JST solder jumpers under the module → assembly rule: bridge them before fitting the controller or its sockets (2026-12-07).
25. Underglow → optional for the wired build only (bulkier case, built-in tent), 5 V from Pro Micro VCC; 6 × SK6812MINI-E per half (reverse-mount, lens through cutout), spread around the board like Corne/Kyria/Aurora (research); on-board LEDs fit only along the south edge and thumbs (`docs/img/underglow.png`), so add a 3-pin THT strip header (5V, data, GND in a north–south column, so the flip keeps the order) on D3, east of the thumbs (controller area full) for an addressable strip inside the wired case; fit board LEDs or strip (2026-12-07).
26. Phase 4 routing → Freerouting autorouted draft first, user reviews; manual fixes in KiCad as needed (2026-12-07).
27. Status LED resistors (RLR1/RLG1/RLB1) → moved 1.0 mm east (2026-12-08): RLR1 pad 1 now 1.9 mm from MH3 hole edge (was 1.15), room for an M2 head/washer. LED1 stays: +1.0 mm put its pad 4 on the MCU1 silk (4 silk_over_copper warnings).
28. Routing draft → approved if all checks pass (user does not review electrically; 2026-12-08). Checks: `check_nets.py`, `pcb_clearance_check.py`, KiCad DRC accepted categories only, 0 unconnected.
29. Underglow positions (6 per half, `docs/img/underglow.png`) → approved, no alternatives (2026-12-08).
30. Underglow supply → wired Pro Micro (5 V VCC) only; nice!nano VCC is 3.3 V, below the SK6812MINI-E 3.7 V minimum, so no underglow there. Document in README / build guide (2026-12-08).
31. Stage B part moves (decision 23 list) and outline +2.05 mm → approval pending the user's print of `build/print/encoder-fit-test.stl` (2026-12-08).
32. Underglow → wired only, final; no 3.3 V alternative pursued (2026-12-08). Footprint fit test with MX switches: passed (user print); Choc pending.
33. Keymap (2026-12-08): thumb order confirmed (T1 Ctrl, T2 Alt, T3 LOWER, T4 RAISE left; T4 Ctrl, T3 Space, T2 Enter right). Numpad layer = toggle from left c1_home, keypad 1-9 centred on K (U I O / J K L / M , .), 0 on right T2, right T3 (Space) also toggles it off; stays a toggle for now. System layer (LOWER+RAISE): BT select/clear, output toggle, `&bootloader` / `&sys_reset` per half, ZMK-standard. Encoder = volume up/down. Mouse control: open.
34. RAISE layer corrected by the user (2026-12-08): the QMK extract in `docs/keymap/` is outdated here. Vim arrows on H J K L (left, down, up, right), PgDn moved down to N, nothing on I (the old Up position), PgUp / Home / End stay on Y / U / O. Applied to the ZMK keymap; `docs/keymap/keymap.yaml` and `img/layer-raise.*` still show the old QMK layer (`proposal-raise.png` is the current one). Other QMK layers may be outdated too; user to check.
35. Mouse (2026-12-08): thumb-edge holds rejected as awkward; combination chosen: MOUSE layer (index 6) toggled with right T1; left hand ESDF moves (E up, S left, D down, F right); right hand J left click, K right click; U / M scroll up / down; encoder scrolls (push = middle click). Added by Claude, not requested: L = middle click (so encoder-less builds have one), both T5 keys = middle click (encoder push). Letters under mouse keys do not type while the layer is on. `CONFIG_ZMK_POINTING=y`; written from memory of ZMK v0.3, not built.
36. Mouse layer → keep L as middle click; simple toggle, no auto-exit timeout (2026-12-08).
37. Decision 31 approved (2026-12-08): stage B part moves and outline +2.05 mm. Footprint fit tests: MX and Choc fit the first plate; the encoder plate fits for both MX and Choc at the same encoder position (terminal slots snug, FDM print). EC11 terminal slots lengthened 1.0 → 1.25 mm (2.5x ratio, JLCPCB plated-slot rule: width >= 0.5 mm, length >= 2x, 2.5x recommended); all checks pass and the board is re-routed with 0 unconnected.
38. Annular rings (2026-12-08): all plated pads enlarged where limits allowed, drills unchanged (diodes 2.0, MCU / reset / JUG1 1.8, TRRS +0.1, JST 1.5 x 1.9, EC11 terminals 1.85 x 1.3 and tabs 3.1 x 2.3, switch pins 1.7, LED 1.49, LED resistors 1.65). Scaled back: PTC / R1 1.6 (board edge), MCU jumper vias 0.8, UG vias 0.9, RE1 terminal slots 1.85 (0.2504 mm to the S31 NPTH hole, limit 0.25). Local copies of the MCU, TRRS, reset and JST footprints; ring table in `docs/plan.md`. Board re-routed, 0 unconnected, same DRC categories.
39. EC11 terminal pads 1.85 → 1.8 x 1.3 mm (2026-12-08, user request): hole clearance to the S31 NPTH hole 0.2504 → 0.269 mm (limit 0.25), ring 0.275 mm at the slot ends. First re-route left 2 nets unrouted (COL1, LED_G; Freerouting is not deterministic); a 10-pass run (`tools/route.sh 10`) routed everything: 0 unconnected, DRC accepted categories only, `check_nets` 0 failures.
40. Case interview (2026-12-08): controllers socketed on female headers (module on the key-side face, components toward the PCB, USB north); M2 screws into printed self-tapping bosses (no heat-set inserts); first build = wireless nice!nano + battery (wired stays a parameter); 3 mm foam under the PCB (adds 3 mm to the floor depth); battery held by the rib frame + double-sided tape, pocket symmetric with cable notches at both short ends (leads leave the centre of a short end; the cell can be fitted either way round); tenting options A (magnets + wedges), C (flip-out legs) and D (fixed wedge) to be drawn for 10 degrees, mechanism not chosen yet (decision 10 stays open).
41. Pre-order fixes after the independent verification (2026-12-08): plated slots all >= 2x width (TRRS 0.9 x 2.25, EC11 tabs 1.5 x 3.1 = 2.07x, PWR1 legs 0.8 x 2.0); drill file uses alternate (G85) oval format per JLCPCB's KiCad guide (route format, chosen earlier from memory, was wrong); all silk >= 1.0 mm text / 0.15 mm lines; reference designators and jumper bridge marks added (RLG1 has no label, RLR1 / RLB1 a single letter); routed board and project file tracked in `fab/`; `tools/check_fab_rules.py` guards slots, rings, silk, drill counts and zip freshness. Verdict before the fixes: order with caveats. Remaining: no real JLCPCB DFM run yet, RE1 tab slots 2.07x, 8 MCU jumper vias with a 0.2 mm ring, crowded jumper marks near the controller.
42. PCBs ordered (2026-12-08, user): this is board version 1, the first order actually placed (the user's earlier "version 3" was a slip). Fab files: `fab/main-routed-fab.zip` as committed in e1471a8, unchanged since. Board changes after this point need a new order (version 2). Open: user to review `docs/sourcing-options.md` / `docs/shopping-list.md` later; case revision for decision 40 and tenting options not started.

## Notes

- BT device selection: keymap behaviors (`&bt BT_SEL 0`–`4`, `BT_NXT`, `BT_CLR`) on a layer. 5 profiles. No hardware switch needed.
- Power indication: nice!nano has an orange charge LED and a blue user LED. ZMK reports battery % to the host OS over BLE. Persistent LEDs drain battery. `caksoylar/zmk-rgbled-widget` blinks battery/BT status on boot or keypress; needs LED(s) on GPIO.

## Dual-socket PCB analysis (non-reversible; superseded by reversible requirement)

Diagram: `docs/img/dual-socket.png` (generated by `tools/dual_socket_diagram.py` from ceoloide footprint geometry).

- Flipping a board mirrors its layout. Two-sided placement therefore needs separate L and R designs. The same 2 boards serve both builds: Choc = both face 1 up, MX = both flipped. A non-reversible split needs L + R designs anyway.
- B. Two-sided, MX normal: 4 hole/pad collisions (worst 1.5 mm overlap). Not usable.
- C. Two-sided, MX turned 180°: no collisions.
- D. Same side, MX turned 180°: no collisions. Switches always on top, all components on the bottom, same case cavity for both builds.
- Turning MX 180° has no functional effect without per-key LEDs.
- Shared center hole 5.0 mm (Choc v2 size). MX and Choc v1 center posts sit loose; the plate aligns them. Side posts merge into short slots.
- Not yet checked: socket plastic bodies, diode placement, routing density. Next: one-key footprint in KiCad with 3D models.

## Reversible analysis

Check: `python3 tools/reversible_socket_check.py` (MX/Choc hotswap + SK6812MINI-E at LED window, all mirrored to both faces, 0.3 mm min clearance).

| Single footprint | Conflicts |
|---|---|
| MX upright + Choc upright + LED | 16 (holes overlap up to 1.5 mm) |
| MX upright + Choc turned 180° + LED | 10 (Choc pins land in LED cutout) |
| MX upright + Choc turned 180°, no per-key LED | 0 |
| MX upright + LED only | 0 |
| Choc upright + LED only | 0 |

Options:
- A. Two reversible designs from one Ergogen config (`switch: mx` / `choc`). Same outline, holes, controller, battery. Each has per-key LEDs.
- B. (chosen) One universal reversible board, MX upright + Choc turned 180°, no per-key LEDs (underglow instead).
- C. Custom footprint with merged slot holes. Pads get drilled; sockets lose location. Not recommended.

LED power: SK6812MINI-E draws current even when dark; underglow LEDs go on the nice!nano switched VCC (ZMK ext-power).

- Sourcing (2026-12-09): build 1 = wireless Choc (low profile), build 2 = wired MX + encoder, one of each. User sources Canadian retailers item by item; assistant tracks retailers, links, prices, then builds the cheapest order sets.
- Choc switches (2026-12-09): user already owns 70 Kailh Choc v1 linear red; no purchase for item 2 (switches). Wireless build: 62 needed, 8 spare.
- Choc hotswap sockets (2026-12-09): user has 50 Kailh CPG135001S30 owned, 50 more in transit (100 total); covers the 62 needed for the wireless build. No purchase.
- Choc keycaps (2026-12-09): user owns a custom Choc v1 set with special thumb-cluster caps; counted as owned, fit to be confirmed (31 per half, Choc v1 stem, thumb caps on T1-T5 positions).
- Diodes (2026-12-09): user owns ~200+ 1N4148 DO-35 (bought 300 from AliExpress, used a set for the current keyboard; count not verified). Needed for both builds: 124 (+10 percent = 140). Sufficient if the count holds; no purchase needed.
- nice!nano v2 (2026-12-09): user confirms both owned. No purchase.
- Diodes confirmed (2026-12-09): user found the diode stock, "lots" left; count still not exact. Treated as owned, enough for both builds (124, 140 with spares).
- Controller mounting (2026-12-09, proposed by user, confirm): female 1x12 sockets soldered to the PCB, controller plugs in on its own male pins. Replaces the "solder direct" option. 8 sockets for both builds (2 per half). Male pins: nano and Pro Micro come with or buy 1x12 male strips for each controller.
- Controller sockets (2026-12-09): use the user's existing round female headers for the wired build; wireless socket or solder-direct decided at case design. Male pins: straight round, 2.54 mm pitch, diameter to match the user's sockets (measure).
- Controller male pins (2026-12-09): use 1N4148 diode leg cutoffs as the male pins instead of buying round pins (Mill-Max too expensive). Check one leg in the owned sockets before cutting all; the leg is thinner than a standard pin, so the fit may be loose.
- Reset access (2026-12-09): user wants the reset button reachable from the bottom of the case, not the top. Proposed: move RST1 to the back (case-floor) face in placement. Not applied yet; re-run the clearance check and DRC when placement changes. Case needs a bottom opening over the button.
- Reset switch candidates (2026-12-09, AliExpress, CAD): A) 3x6x4.3 mm 2-pin DIP tact, 50 pcs, $3.04, delivery Dec 17-28, link 1005005467675501; B) same type, 100 pcs, $3.53, delivery Dec 18-28, link 4000546385618. Both have flexible pins. Pin pitch vs the 6.5 mm footprint not yet confirmed. Height same as PTS636 (user). Leaning A (cheapest per need, 4 needed).
- Reset switch (2026-12-09): choose candidate A (50 pcs, $3.04 CAD, delivery Dec 17-28, link 1005005467675501). Listing diagram shows 6.5 mm pitch, matching the footprint.
- JST candidate (2026-12-09, AliExpress, CAD): 10-pack JST PH 2-pin bent-pin socket + plug set, $3.28, delivery Dec 17-28, link 1005007441813591. Bent pins = right-angle; footprint is straight. Needs the listing to show straight pins, or a footprint change to right-angle (open).
- JST connector style (2026-12-09): user chooses right-angle for a thinner keyboard. Needs a right-angle footprint (current `ceoloide/battery_connector_jst_ph_2` is straight); placement and case to follow. Open: confirm footprint exists or make one.
- Crimping (2026-12-09, open): user may lack a JST crimper. Options: buy a crimper, or buy pre-crimped leads and solder them to the battery lead (heat shrink on hand). Investigate before the battery is cut.
- Power switch candidate (2026-12-09, AliExpress, CAD): SK12D07VG4 link 1005010652835713, 20 pcs, $4.67, delivery Dec 18-28. Covers the 3 needed.
- Pro Micro (2026-12-09): user has 3 Micro-USB Pro Micro clones (2 in the current keyboard); reuse to be decided after listings. Raspberry Pi Pico / Zero considered: not a drop-in (different pin layout, footprint, and 5 V pin; keep Pro Micro for the wired build).
- Pro Micro candidate (2026-12-09, AliExpress, CAD): link 32825006734, $6.40 each, delivery Dec 16-28. User says it matches; USB connector and pinout still to confirm from the listing. Need 2 for the wired build; user has 3 micro-USB spares, reuse decision open.
- TRRS jack candidate (2026-12-09, AliExpress, CAD): PJ-320A, 10 pcs, $2.42, delivery Dec 16-28, link 1005003111662179. Covers the 3 needed.
- TRRS cable (2026-12-09): user already owns one 4-pole 3.5 mm cable. No purchase.
- PTC candidate rejected (2026-12-09): listing shows 0.4 A hold (design is about 200 mA, decision 2c) and a 40 A trip rating, which is not credible for a PTC of this kind; the listing copy looks unreliable. Look for a 0.2 A hold part with a datasheet.
- PTC candidate (2026-12-09, AliExpress, CAD): link 1005004908702764, 10 pcs, $3.72, delivery Dec 17-28. Spec not yet verified (hold current about 0.2 A, 5.08 mm lead pitch, datasheet). User intends to buy; check before fitting.
- 220 ohm series resistors (2026-12-09): user owns some, marked red-red-black-black-brown (220 ohm, 1%); count to confirm (2 needed for the wired build, 1 per half). Series resistor on the TRRS serial line, not overcurrent protection.
- EC11 encoder (2026-12-09): user owns several; no purchase. Spec (EC11 with push switch) to confirm on the owned units.
- Encoder knob (2026-12-09): user will use an owned knob or 3D print one to size. No purchase. Print must fit the EC11 shaft and stay at or under 30 mm tall.
- USB cables (2026-12-09): user owns USB cables. No purchase. Connector type to match the chosen Pro Micro (micro-USB or USB-C) and the nice!nano (USB-C): confirm on the owned cables.
- MX switches and keycaps (2026-12-09): user owns them. No purchase. Count (61 switches, 61 keycaps for the wired build) and type to confirm.
- MX hotswap sockets (2026-12-09): user owns 39; needs 61 for the wired build, so short 22. Candidate: AliExpress link 1005007232040760, 110 pcs, $11.97 CAD, delivery Dec 17-28. Covers the shortfall with spares. Confirm it is the MX socket (Kailh CPG151101S11), not the Choc low-profile one.
- RGB LED candidate (2026-12-10, AliExpress, CAD): 5 mm common-cathode 10-pack, $1.99, delivery Dec 19-28, link 1005012188300715. Not a fit as-is: the footprint is 3 mm (decision 4a), and the case window is not designed. Hold until the footprint or the case is changed for 5 mm, or the user picks a 3 mm part.
- RGB status LED (2026-12-10): user chooses to skip the status LED on the wireless build for now (the 3 mm 25-pack, $15.99, delivery Jan 3-12, link 32765953525, not bought). The LED and its resistors are optional; the firmware pins D4/C6/D1 then stay unused. Revisit if a status light is wanted.
- RGB LED pitch (2026-12-10): the 3 mm candidate listing states 2.54 mm lead pitch (seller claim, not datasheet). Footprint currently 1.7 mm (placeholder, measured pads at +/-0.85 and +/-2.55). Pitch to change to 2.54 only if the LED is bought; LED currently skipped.
- Underglow LED candidate (2026-12-10, AliExpress, CAD): SK6812 Mini-E RGB, 20 pcs, $3.53, delivery Dec 17-28, link 1005005193716172. Covers 12 + 2 spares. Confirm the part is SK6812MINI-E (SMD, reverse mount), not a generic mini.
- Underglow strip header (2026-12-10, note): 1x3 straight male, 2.54 mm, THT, plastic housing on the case-floor face (plan table, JUG1). Standard breakaway strip is fine; it is the only header used on the wired build for the strip.
- Spare controller header pins (2026-12-10): user owns spare 1x12 pins from the controllers. Covers the strip header (1x3) if needed.
- Idea (2026-12-10, not decided): extra SK6812 underglow glued to case sides and wired by hand, off the PCB. Needs a 5 V and data chain, power budget (strip brightness cap, decision 25), and a case design. Not in the BOM yet.
- PCB order (2026-12-10): user has placed the PCB order. Check: the Gerbers must match the reset placement (RST1 on back face) and the JST footprint choice. If the order used the pre-change Gerbers, the reset cannot be pressed from the bottom on those boards.
- JST footprint (2026-12-10, open): straight vs right-angle matters for height and the battery plug entry; a footprint change also changes the PCB.
- Electronics to order (2026-12-10): reset 50-pack; power switch 20-pack; TRRS 10-pack; PTC 10-pack (spec unverified); MX sockets 110-pack (confirm MX); underglow 20-pack; JST set 10-pack (bent-pin, pending footprint decision); 3-pole DuPont pigtail (not yet found); optional Pro Micro x2 (user has 3 micro-USB).
- Reset on the back face (2026-12-10, corrected): RST1 pads are plated through-holes on all copper layers (*.Cu), so the switch can be soldered from the back of an existing board. No PCB change needed; the ordered boards work. Silkscreen and courtyard stay on F.Cu, so the mounting side is a build note only.
- Case scope (2026-12-10): the current case is the low-profile wireless Choc case only. As thin and flat as possible, strong enough for transport and no flex when typing. Tent only as far as needed to clear the battery and controller. No encoder. Tenting is external; include optional mounting spots. Printed bosses (not inserts). Right-angle JST for the battery; wiring the battery directly is allowed if it makes the case thinner.
- Case defaults (2026-12-10, best guess, user: "use your best guess"): thin set (bottom 2.0, clearances 0.3, roof 1.2); plate ribs on; right-angle JST kept (direct is `--jst direct`, saves 0.2 mm only because the LiPo stack sets the floor); controller stays on 2.54 mm header plastic; external mount = 4 glued 5 x 1.5 mm magnets + 2 mm alignment pin holes, no 1/4" insert, no screws.
- Case priority (2026-12-11): the low-profile wireless case continues ahead of the MX case. Case is flat, no built-in tenting (external stand via magnets + alignment pins), printed M2 bosses, no inserts.
- M2 screws (2026-12-10): computed length 11.5 mm for all 7 holes (plate 0.6 + floor 6.3 + PCB 1.6 + boss 3.0); M2 x 12 pan head recommended. User ordered several M2 sizes.
- Orders (2026-12-11): user ordered all the items sourced so far; the PCB is on its way. On arrival the wired variant is validated on a single side with a minimal soldering test (`docs/bringup.md`).
- Bring-up plan (2026-12-11): `docs/bringup.md`, left half wired variant, 7-key minimal matrix (S4, S7, S10, S13, S29, S21, S26), stages A-D. Unverified: hotswap socket face, Pro Micro clone silkscreen names, MCU1 jumper pad locations. Missing: QMK keyboard definition or matrix-scan sketch for the Pro Micro.
- QMK bring-up firmware (2026-12-12, user: bare test map is fine): `firmware/qmk/` userspace + `tools/gen_qmk_bringup.py`, generated from points.yaml and pin_map.yaml; keyboard `jong_bringup`, left half, COL2ROW, one character per key. Layout decided: ZMK and QMK stay in this repo (monorepo subfolders), generated from layout/pin_map/keymap; ZMK CI subfolder support unverified. Not compiled yet (no QMK toolchain here).
- Name references (2026-12-11/12): user asked to remove every mention of the original keyboard name from the repo; replaced by `<orig>` / `jong` in docs, tools, keymap, SVG layer label. Git history still contains it.
- Firmware generator and ZMK (2026-12-12): `tools/gen_firmware.py` is the one command for generated firmware files (ZMK matrix overlays, physical layout, QMK bring-up keyboard), then runs `check_firmware_pins.py`. Fixes found by building: ZMK v0.3 is Zephyr 3.5, board is `nice_nano_v2` (not `nice_nano//zmk`); zmk-rgbled-widget pinned to its v0.3 tag (main does not build); generated GPIO pin numbers must be decimal without leading zeros (dtc reads 02 as octal). QMK userspace cannot carry a keyboard, so `firmware/qmk/build.sh` copies it into a qmk_firmware checkout; removed `qmk.json`. CI: `.github/workflows/zmk.yml` (stock ZMK workflow, subfolder via config_path; root `zephyr/module.yml` points board_root at firmware/zmk-config), untested on GitHub. Built locally: jong_left (Studio), jong_right, LED variants, settings_reset; QMK jong_bringup compiles. Not flashed. Push blocked: local history was rewritten (no force push), so CI has not run.
- Measured part heights (2026-12-25): JST PH right-angle 4.8 mm (was 6.0 assumed), controller female headers 4.5 mm (was 8.5 assumed); user owns round female headers for nice!nano and Pro Micro.
- Controller mounting in the case (2026-12-25): socketed is the default for both variants (`mcu_socketed` true, `mcu_socket_h` 4.5); `mcu_header_h` 2.54 stays as the solder-direct option. Result: floor depth 6.5 (LiPo stack, cell measured 3.4 mm 2026-12-26, not the JST), 13.6 mm over the keys, 18.7 over the bump, M2 screw about 11.7 (wired: 8.8, 15.9 / 21.9, 14.0). case_check 0 failures.
- Battery thickness measured 3.4 mm (spec said 3.0) → `battery_dims` 3.4 (2026-12-26).
- Battery measured 65.5 x 37.4 x 3.4 mm → `battery_dims`; pocket shifted 2.6 mm west (`battery_offset`) to clear MH5 standoff; new case_check test (2026-12-26).
- Bring-up artifact + renders (`tools/render_bringup.py`, `docs/img/bringup-*.svg|png`): Choc sockets and diodes on B, switches and controller on F (derived from case floor parts and pad data; unconfirmed on hardware); board has no capacitors (2026-12-26).
- Bring-up artifact stage 0 now one render + checkbox per bare-board check (21; `tools/render_bringup_checks.py`) (2026-12-28).
- Silk labels differ per face (names of a module fitted on that face): pad 9 reads D7 on F, B1 on B; back-face diagrams use B silk (2026-12-28).

- Extend the fit test with one or two switches → added a two-key strip (S24 over S23) to `fit_window`, so switch fit is checked in the same print (2026-12-28)

- Fit-test print feedback (2026-12-29): (1) plate was too high, switch pins did not reach the PCB: measured about 2 mm from PCB to the plate (switch shoulder seat) → `plate_seat` 2.0 mm PCB top to plate top (was 2.2 to plate underside + 1.3 plate); height over the keys 13.6 → 12.1 mm. (2) controller bump wall hit the keycaps beside/below it → wall trimmed out of the 17.5 x 16.5 cap envelopes (+0.2), inner gap 0.5; thinnest wall about 0.75 mm (`docs/img/case-zones.png`, new check). (3) power lever slot was a closed window, impossible with a shell that lowers onto the PCB → slot open through the top. (4) too many supports (plate and bump at different heights) → split into 3 pieces: proposal pending (2026-12-29).
- Three-piece case → built (2026-12-29): tray + flat plate + controller cover, no supports; plate window also takes the north-east corner (it would be a loose chip); cover fastened by 2 locating pins + glue/tape for now (no screw: no room beside the keycaps; screw lugs on the tray are the option). Boss pilot 1.7 → 1.5 mm; floor depth −0.8 mm (`floor_trim`, wireless only; user says there is spare room under the PCB, the assumed part heights are the pessimistic side); LiPo wire gap moved to the north-east corner, leaving north.
- Cover pin holes → dropped (2026-12-29): the northern hole cut a strip off the plate (a loose piece when printed); the remaining plate under the cover wall is too narrow for any hole. `cover_pins` off; new check that the plate is one piece. Cover is glued or taped for now.
- Case layout v3 → (2026-12-29, user): tray = full footprint, walls up to the PCB underside with an inner ledge, standoffs; plate = flat, covers all switches, screw holes only for interior holes, cut-outs from the nearest side for the edge holes; cover = perimeter frame sitting flat on the tray with a rabbet for the plate edge and tabs carrying the edge-hole screw material, full height over the MCU at the north, sloping down to 3 mm over the PCB at the front. No magnets, no glue: the bottom screws clamp tray + PCB + cover, the plate is sandwiched by the rabbet and MH6. Outline: convex hull (smooths north and south edges, fills SW-to-thumb and power-to-encoder gaps). Built as proposed; the cover needs supports (controller roof, partitions, tabs).
- Case v3 review (2026-12-29, user): plate must be sandwiched, not sit on top of the cover → rabbet replaced by a cover lip over the plate edge (plate on the switches, cover lowered over it); tabs at MH4 (thumb cluster SW end) and MH3 (north) were cut off by outline corners → tab corridors now run until their full width is outside the cavity (+1 mm) and may narrow to 2.4 mm; cover top near the MCU flattened (one plane, rectangular notches and the outer lever notch removed, only the reset hole stays) and the east wall flattened with one rounded (arch r 4) access cutout to the power lever.
- Case v3 review 2 (2026-12-29, user): jagged inner wall east of the key south of the MCU → cover inner wall is smoothed (closing radius 2 mm), partition is a uniform 0.6 mm wall, controller window is a clean L of rectangles; power access should be a rectangular slot for the lever with a smoothed, beveled flare out to the (now distant) outer wall, not an arch → done (slot to the PCB edge, then a 4.4 mm bevel growing 3 mm per side and on top). Merge plate and cover? → not done: they are at different levels (plate z 2.3-3.6, cover frame 0-4.6..10.2 with a lip at 3.8-4.8); merged, the plate would need support underneath (upright) or the sloped top would be the overhang (inverted). Kept three pieces.
- Case v3 review 3 (2026-12-29, user): cover must cover, not follow the PCB outline → cover top is a skin over everything but the keycaps (opening hugs the key footprints; fills the gap south of the power switch and the encoder-extension notch); USB opening rounded to a USB-C stadium (wired Pro Micro: small corner radius); tray wall brought up to the bottom of the USB, plug and power openings (fillers, 0.15 mm side clearance) to close the gap under them.
- Case v3 review 4 (2026-12-29, user): skin must not fill between the thumbs and the other keys → skin opening closed with 6 mm radius (the open region follows the keys, thumb gap open); tray fillers were wrong → power flare now 5 mm per side (17 mm wide at the outer face, top limited under the flat roof), USB filler computed once for all side openings so the receptacle filler no longer stacks inside the cable recess.
- Fit test extent (2026-12-29, user): include the full column west of the MCU and the whole board east of it → fit_window x 85.6..142 over the full height, plus the SW thumb key (S29).
- Print settings (2026-12-29, user): store the Orca / U1 support settings so we can tweak them → case/print-settings.md (starting values, print log).
- Fit-test print 2 (2026-12-29, user): USB opening 2.5 mm too high → `usb_z_shift` -2.5 (opening only; the cable recess now dips below the tray wall top and notches it); plate measured 2 mm (ribs 0.5 under the 1.3 plate) and held the cover up because through-pin diode leads poke up onto the plate → pockets 0.7 deep over every diode pad hull + 1 mm, no ribs there; tray top at the power switch had no bevel → floor of the access ramps down to the wall top with the same slope as the sides and top.
- Cover interior smoothing, attempt 1 (2026-12-29, user): north and south edges (after column two to the thumb cluster) and the east wall (thumb to the half column) were bumpy → `skin_style smooth`: opening = hull of the main block ∪ hull of the thumb cluster with 10 mm concave fillets, north edge parallel to the outside (equal thickness until the MCU), inner wall and plate outline follow the opening instead of the PCB outline steps. Several tries planned; next is a very blocky interior.
