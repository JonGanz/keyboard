# Inventory

Purchase tracker for both halves. Status: owned / to buy / ordered / n/a. Qty total = 2 halves + spares. Update status as parts arrive; keep in step with `docs/plan.md` parts table and `docs/decisions.md`.

Builds: all, wireless (nice!nano, ZMK), wired (Pro Micro, QMK), MX, Choc, optional. See Build variants at the end.

| Part | Spec / package | Qty per board | Qty total | Builds | Status | Source / notes |
|---|---|---|---|---|---|---|
| **Core** | | | | | | |
| PCB (reversible) | 145 x 119 mm (edge box 145.01 x 118.82), 2 layers, 1.6 mm | 1 | 2 (order 5 min, fab MOQ) | all | to buy | JLCPCB/PCBWay; routed, gerber + drill zip `fab/main-routed-fab.zip` ready (phase 4), not ordered yet |
| Diode | 1N4148 DO-35, 7.62 mm pitch | 31 | 68 | all | owned: plenty (found 2026-12-09, exact count not taken) | decision 9 (THT); +10%; both builds need 124 (+10% = 140) |
| Switch | MX or Choc v1 (PG1350) | 31 (30 with encoder) | 62 | MX / Choc | Choc: owned (70, linear red); MX: owned (2026-12-09, count to confirm) | Choc v1 for this build (decision 1); Choc switches linear red, 70 owned (2026-12-09); MX model TBD |
| Hotswap socket, Choc | Kailh CPG135001S30 | 31 | 68 | Choc | owned: 50, 50 in transit (2026-12-09) | +10%; only if Choc; 100 covers the wireless build |
| Hotswap socket, MX | Kailh CPG151101S11 | 31 | 68 | MX | owned 39; short 22 (candidate: 110 pcs, $11.97 CAD, link 1005007232040760, confirm MX type) | +10%; only if MX; later build (phase 7) |
| Keycaps | Choc v1 set, 31 per half | 31 | 62 | Choc / MX | Choc: owned (custom set, special thumb caps; fit to confirm); MX: owned (2026-12-09, count to confirm) | profile/set TBD; MX caps for MX build |
| Pin header, 1x12 male (round) | 2.54 mm, straight, round pins matching the owned round female sockets; nice!nano factory pins are flat and do not fit | 2 | 8 (4 controllers, 2 strips each) | all | to buy | socket wired (and maybe wireless); solder-direct wireless would need none |
| Reset switch | PTS636 THT tact (6.5 mm pad pitch) | 1 | 3 | all | to buy | `ceoloide/reset_switch_tht_top`, turned 90° |
| Power switch | SK12D07VG4, THT right-angle slide, 4 mm lever, 8.7 x 4.4 mm | 1 | 3 | all | to buy | decision 19; https://www.aliexpress.com/item/1005010652835713.html |
| **Controller variant** | | | | | | |
| nice!nano v2 | nRF52840, 2 x 12 | 1 | 2 | wireless | owned | decision 2 |
| Pro Micro (clone) | ATmega32U4, 2 x 12, USB-C or micro-USB | 1 | 2 | wired | to buy | decision 2a; model TBD |
| Header, 1x12 female socket | 2.54 mm, low profile, 4.5 mm tall (measured 2026-12-25), round pins, on the PCB | 2 | 8 | all | to buy | socket the controller (decision 2026-12-09, pending confirm); controller uses its own male pins |
| USB cable | USB-C (nice!nano) / per Pro Micro | 1 | 2 | all | owned (2026-12-09); confirm connector type | data cable; match Pro Micro connector |
| **Wireless options** | | | | | | |
| LiPo battery | 303759, 3.7 V 700 mAh, 65.5 x 37.4 x 3.4 mm measured (spec 3.0 x 37 x 59) | 1 | 2 | wireless | owned | decision 3 |
| JST-PH connector | S2B-PH-K THT, 2 pin, right-angle chosen (2026-12-09; footprint change pending); body height 4.8 mm measured (2026-12-25) | 1 | 3 | wireless | to buy (candidate: 10-pack socket+plug, $3.28 CAD) | `ceoloide/battery_connector_jst_ph_2` (reversible, 2 jumper pairs); seen from the body: -1 mm GND, +1 mm BAT_P; check polarity vs LiPo lead |
| Battery solder jumper | PCB pads, no part (`local/solder_jumper`, JP1) | 1 | n/a | wireless | n/a | decision 3b; bridge for nice!nano only; leave open on Pro Micro |
| RGB status LED (skipped 2026-12-10; optional) | 3 mm RGB, 4-pin THT, **common cathode**, leads R / common (longest) / G / B | 1 | 3 | optional (wireless) | to buy | decision 4a; footprint `local/led_rgb_3mm_tht`, lead pitch 1.7 mm (parameter, check the part; leads bend); turn 180° on the right half |
| LED resistors | axial THT, standing (DIN0204/0207, body up to 2.0 mm), value TBD | 3 | 8 | optional (wireless) | to buy | `local/passive_tht_2pin`, 2.54 mm pitch; R/G/B differ; see open questions |
| **Wired options** | | | | | | |
| TRRS jack | PJ-320A | 1 | 3 | optional (wired) | to buy | decision 2b; `ceoloide/trrs_pj320a`, symmetric (tip and ring 1 shorted by the footprint) |
| TRRS cable | 4-pole 3.5 mm, 1 cable | 0 (1 per pair) | 1 | optional (wired) | to buy | decision 2b; connect before USB |
| PTC fuse | ~200 mA, radial THT, 5.08 mm lead pitch, body about 5 x 3 mm | 1 | 3 | optional (wired) | to buy | decision 2c; footprint `local/passive_tht_2pin`; exact part TBD |
| Series resistor | 220 ohm axial THT, standing, 2.54 mm pitch | 1 | 3 | optional (wired) | to buy | decision 2c; TRRS serial; footprint `local/passive_tht_2pin` |
| EC11 encoder | stock EC11, with push switch | 1 | 2 | optional (wired) | owned (several; 2026-12-09) | decisions 16, 18; `ceoloide/rotary_encoder_ec11_ec12`, body square to the board, pins east; replaces T5 (sockets unsoldered); shaft/knob TBD |
| Encoder knob | fits EC11 shaft (6 mm D or knurled), height <= 30 mm | 1 | 2 | optional (wired) | owned or 3D print (2026-12-09) | decision 17 study |
| OLED | I2C on D0/D1, left half, Pro Micro only | 1 | 1 | optional (wired) | TBD | pin map shared pins; no footprint decided |
| **Optional** | | | | | | |
| Disc magnet (case mount) | 5 x 1.5 mm neodymium, glued in the bottom plate | 4 | 8 + spares | wireless Choc case | to buy | case 2026-12-10; external stand needs the matching magnets (polarity marked) and 2 mm alignment pins |
| Underglow LED | SK6812MINI-E (reverse mount, 3.6 x 3.1 mm PCB cutout each), SMD, key-side face, lens down | 6 | 12 + 2 spares | optional, wired Pro Micro build only (5 V; not nice!nano, 3.3 V, decision 30) | to buy | decision 25; positions approved (decision 29): `docs/img/underglow.png`, count adjustable in `ergogen/config.yaml` (ctrl_ug_N) |
| Underglow strip header | 1x3 pin header 2.54 mm male, THT (plastic on the case-floor face) + 3-pole Dupont / JST-PH pigtail to an addressable 5 V strip (WS2812B / SK6812, typically 60 LED/m, length TBD per case) | 1 | 2 | optional, wired build only | to buy | decision 25; `local/pin_header_1x3`, pin order north to south `5V` `DAT` `GND`, DAT = D3 in parallel with UG1 DIN (board LEDs and strip show the same pattern on the first LEDs if both are fitted) |
| Underglow cap | none | 0 | 0 | optional | n/a | the footprint has no decoupling pads |
| **Mechanical / case** | | | | | | |
| M2 screw | length about 12 mm (case: 11.3 wireless, 14.0 wired strip header) | 7 | 16 | all | to buy | 7 pinned holes per half |
| M2 heat-set insert | M2, short | 7 | 16 | all | to buy | case bosses; or standoffs, undecided |
| M2 standoff | length TBD | 7 | 16 | all | TBD | only if used instead of printed bosses |
| Case filament | PETG or ASA (research: PETG/ASA) | n/a | 1 spool | all | to buy | decision 10; not verified |
| Foam | 1-2 mm, under PCB | n/a | 1 sheet | all | to buy | research note; relief for sockets |
| Rubber feet / bumpers | silicone, adhesive | 4 | 10 | all | to buy | count and size TBD |
| Tenting hardware | magnets / 1/4"-20 insert / legs | TBD | TBD | optional | TBD | decision 10, open (phase 5) |

## Tools & supplies

Not parts of the keyboard; reused across builds. Status: owned / to buy / check stock.

| Item | Spec | Qty | Needed for | Status | Notes |
|---|---|---|---|---|---|
| Soldering iron | temperature-controlled, fine conical + small chisel tip | 1 | all | check stock | all parts self-soldered (decision 9) |
| Solder | 0.5–0.8 mm rosin core, 63/37 leaded or SAC305 | 1 roll | all | check stock | |
| Flux | pen or no-clean paste | 1 | all | check stock | needed for SK6812MINI-E and solder jumpers |
| Desoldering braid | 2 mm | 1 | all | check stock | clearing jumpers, rework |
| Desoldering pump | | 1 | all | check stock | THT rework (controller headers) |
| Tweezers | fine, ESD-safe | 1 | all | check stock | SK6812MINI-E, small THT parts |
| Flush cutters | | 1 | all | check stock | trim THT leads (diodes, resistors, headers) |
| Multimeter | continuity + diode test | 1 | all | check stock | check LED/JST polarity, matrix, jumpers |
| Isopropyl alcohol + brush | ≥ 90 % | 1 | all | check stock | flux cleanup |
| PCB holder / helping hands | | 1 | all | check stock | |
| Kapton tape | | 1 roll | all | check stock | hold parts when flipping the board |
| Heat-set insert tip | M2, for the iron | 1 | case | to buy | only if inserts are used (phase 5) |
| 3D printer | | 1 | case | check stock | case, fit-test plate |
| Switch + keycap puller | | 1 | all | check stock | |

## Open questions

- Underglow: wired build only (decision 25), 5 V from Pro Micro VCC, in spec (SK6812MINI-E VDD 3.7-5.5 V, IC parameters at 4.5-5.5 V, data high 0.7xVDD; datasheet rev 04 s.8); not for the 3.3 V nice!nano build. Check that the Pro Micro clone has 5 V on VCC (some put 3.3 V). 6 per half, positions proposed (south strip and east side only: no 10.8 x 3.8 mm envelope fits between the keys elsewhere); user to confirm. Up to ~60 mA each at full white, 6 x 60 = 360 mA per half: limit brightness in firmware (USB budget). Strip LEDs on the header add ~60 mA each at full white: keep the total (board LEDs + strip + controller) under the USB 500 mA and cap brightness in firmware. Mounting: reverse mount, 3.6 x 3.1 mm cutout each, body ~0.92 mm above the PCB, no plate pocket needed. RGB LED 3 mm pitch: no real datasheet found; 1.7 mm is a compromise (2.54 mm on some, ~1.3 mm on 5 mm parts), set `pitch` once the part is chosen.
- LED resistor values: no values documented; common cathode chosen; need the RGB LED part (Vf per colour, 3.3 V rail, typically R about 2 V, G/B about 3 V, so G and B need much smaller resistors than R) and its lead pitch.
- PTC fuse exact part and hold current (~200 mA, decision 2c).
- Case hardware: M2 screw length, insert vs standoff, bumper size (phase 5, case not designed).
- Tenting mechanism (decision 10, open).
- Controller socketed or soldered (header vs socket).
- Switch model, keycap set, Pro Micro clone model, OLED yes/no.
- Is SK12D07VG4 already purchased? Decision 19 lists only a source URL; marked to buy.
- Qty are provisional until the PCB is ordered (the board is routed and exported; no BOM / CPL, hand-soldered).

## Build variants

Parts per half. x = fit, o = optional, - = leave out, bridge = solder-bridge the jumper pads. Footprints and refs: `docs/plan.md` (stage B).

| Part (ref) | Wireless Choc | Wired Choc | MX (wireless or wired) | + encoder | + RGB LED | + underglow (wired only) |
|---|---|---|---|---|---|---|
| PCB | x | x | x | | | |
| Switch (Choc v1) | x | x | - | | | |
| Switch (MX) | - | - | x | | | |
| Hotswap socket Choc | x | x | - | | | |
| Hotswap socket MX | - | - | x | | | |
| Diodes D1-D31 | x | x | x | T5 diode stays | | |
| nice!nano v2 (MCU1) | x | - | wireless only | | | |
| Pro Micro (MCU1) | - | x | wired only | | | |
| MCU jumper pads rows 1-4 | bridge | bridge | bridge | | | |
| Pin header / socket for MCU1 | x | x | x | | | |
| Reset PTS636 (RST1) | x | x | x | | | |
| Power switch SK12D07VG4 (PWR1) | x | - | wireless only | | | |
| JST-PH S2B-PH-K (JST1) | x | - | wireless only | | | |
| JST jumper pair | bridge | - | wireless only | | | |
| Battery jumper (JP1) | bridge (nice!nano) | leave open | bridge only with nice!nano | | | |
| LiPo 303759 | x | - | wireless only | | | |
| TRRS PJ-320A (TRRS1) | - | x | wired only | | | |
| PTC 200 mA (F1) | - | x | wired only | | | |
| 220 ohm serial resistor (R1) | - | x | wired only | | | |
| RGB LED 3 mm (LED1) | o | o (not with encoder) | o | | x | |
| LED resistors RLR1/RLG1/RLB1 | o | o | o | | x | |
| EC11 encoder (RE1) | - | o | wired | x | | |
| T5 hotswap sockets | x | x | x | leave out | | |
| SK6812MINI-E (UG1-6) | - | o | o (wired) | | | x |
| Underglow strip header (JUG1) | - | o | o (wired) | | | x |

Notes: the encoder A/B and the RGB LED share D4/C6 (populate one); wired builds use the encoder, wireless builds the LED. OLED on D0/D1 (Pro Micro, left half) is not on the board.
