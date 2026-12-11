# Bring-up: minimal soldering test, wired variant, one board

First article = `fab/main-routed.kicad_pcb` (decision 42, version 1). Goal: prove the board with the fewest parts and joints. Nets and refs below were read from that file (`tools/check_nets.py` parser); items marked **unverified** could not be confirmed from the repo.

**Side and faces.** Build the LEFT half: Pro Micro on the **F (top) face**, USB north, RAW pin west (`docs/plan.md` polarity table). Everything below is soldered/fitted from the F face unless stated. Diodes are THT: any face works, silk band is on both; plan puts them on the back, so solder them from B (pads are plated through). Hotswap socket face: **unverified** (follow the `MX`/`CHOC` silk on the face; sockets normally go on the face opposite the switch). Use MX *or* Choc sockets, not both.

Tools: multimeter (continuity + diode mode), tweezers, fine solder, micro-USB cable. No TRRS partner, battery, or encoder needed.

## 0. Bare board, no soldering

Probe pad names (ref pad = net):

| Net | Probe points |
|---|---|
| GND | RST1 pad 2, TRRS1 pad 2, JUG1 pad 3 (south), MCU1 pads 103/104 |
| VCC | F1 pad 1, JUG1 pad 1 (north, square), MCU1 pad 121 |
| RAW | PWR1 pad 1, MCU1 pad 124 |
| RST | RST1 pad 1, MCU1 pad 122 |
| SERIAL | R1 pad 1, MCU1 pad 102 (D2) |
| TRRS_SERIAL / TRRS_VCC | R1 pad 2 = TRRS1 pad 3 / F1 pad 2 = TRRS1 pad 4 |

Pads 101-104 / 121-124 are the jumper pads under the module (silk `MCU HERE: BRIDGE 1-4`); JUG1 is the easy VCC/GND test header.

| # | Check | Expect |
|---|---|---|
| 0.1 | GND (RST1 p2) to JUG1 p3 and TRRS1 p2 | beep |
| 0.2 | VCC (JUG1 p1) to F1 p1 | beep |
| 0.3 | JUG1 p1 (VCC) to p3 (GND); RAW (PWR1 p1) to GND; RAW to VCC; RST1 p1 to RST1 p2 | all open (no short) |
| 0.4 | R1 p2 to TRRS1 p3; F1 p2 to TRRS1 p4 | beep (routed copper, parts not yet fitted) |
| 0.5 | RST to GND, SERIAL to GND/VCC | open |
| 0.6 | Spot matrix: COL1 (S1 p1) to MCU1 pad 9; ROW1 (diode D4 pad 1) to MCU1 pad 20 | beep |
| 0.7 | Each ROW/COL net to a neighbour, e.g. MCU1 pads 9-20 pairwise | open |

Any beep where "open" is expected: stop, inspect (fab fault). To list pads per net: `.venv/bin/python -c "import sys; sys.path.insert(0,'tools'); from check_nets import read_board; print(read_board('fab/main-routed.kicad_pcb')[1]['ROW1'])"`.

## Stage A: controller + Pro Micro only

Solder: 2 x 1x12 round female sockets at MCU1 (24 joints) and the 8 jumper bridges, **before** fitting the module. Rows 1-4 jumpers, F face, "straight" (left half): bridge the eight pads on the F face, not the B face (bridging both faces shorts RAW to D3, GND to D2 etc.). Male round pins go on the Pro Micro. Check that the clone's VCC is 5 V (some are 3.3 V).

Before inserting: repeat 0.3 (RAW/VCC/GND still no short, RST-GND open) with jumpers bridged.

Power: USB only.

| Check | Pass |
|---|---|
| JUG1 p1 to p3 (VCC to GND) | about 5 V (3.3 V on a 3.3 V clone: note it, underglow would need 5 V) |
| `lsusb` / `dmesg -w` | new device enumerates (bootloader or Pro Micro) |
| RAW to GND at PWR1 p1 | about 5 V (USB RAW, minus Schottky drop if the clone has one) |
| Short RST1 p1 to GND once with tweezers | device re-enumerates / bootloader appears |

## Stage B: matrix subset

Seven keys cover all 5 rows and all 7 columns:

| Key | Switch / diode | Col (MCU1 pad) | Row | Pro Micro pins (left) |
|---|---|---|---|---|
| c1 num | S4 / D4 | COL1 (9) | ROW1 | D7 / F4 |
| c2 top | S7 / D7 | COL2 (10) | ROW2 | E6 / F5 |
| c3 home | S10 / D10 | COL3 (11) | ROW3 | B4 / F6 |
| c4 bottom | S13 / D13 | COL4 (12) | ROW4 | B5 / F7 |
| t3 thumb | S29 / D29 | COL5 (13) | ROW5 | B6 / B1 |
| c6 bottom | S21 / D21 | COL6 (14) | ROW4 | B2 / F7 |
| c7 home | S26 / D26 | COL7 (15) | ROW3 | B3 / F6 |

(Refs and nets from the board file; pin names from `layout/pin_map.yaml`, left half; MCU1 pad numbers are from the footprint and the net list. Pro Micro silk uses Arduino names: A3=F4, A2=F5, A1=F6, A0=F7, 15=B1, 14=B3, 16=B2, 10=B6, 6=D7, 7=E6, 8=B4, 9=B5; unverified per clone.)

Solder: 7 hotswap sockets (14 joints) and 7 diodes (14 joints). Diode: cathode (silk band, pad 1) to the ROW net, anode (pad 2) to the switch pad 2 (`<key>_A` net). `D<n>` is the diode of `S<n>`. Footprint is reversible, so the rule is the same on every face: the band on the silk of the face you look at goes toward pad 1 (ROW), and the plan's right-half rule is the identical orientation after flipping. 1N4148 band = cathode.

Checks per key (module out, or any time): multimeter in diode mode, red on the COL pad (S pin 1), black on the ROW pad (D pad 1), shorting the socket's two pads with tweezers: about 0.5-0.7 V; reversed: open. Without the short: open. This catches reversed diodes, bad socket joints and row/column swaps.
Then module in, plug switches in: see the next section.

## Seeing key presses

What exists: `firmware/zmk-config/` (ZMK, nice!nano nRF52840 shield, not buildable for a Pro Micro/AVR), `docs/keymap/keymap.yaml` (tool-neutral keymap), `docs/pin-map.md` (pin list). **Missing** (not in the repo, not created here): a QMK keyboard definition for this PCB (needs matrix pins: cols D7 E6 B4 B5 B6 B2 B3, rows F4 F5 F6 F7 B1, COL2ROW, from the table above), and a throwaway matrix-scan sketch. Fastest path: either a QMK `keyboard.json` for those pins plus a one-key-per-position keymap (view in `qmk console` / any key tester), or a 20-line Arduino sketch that drives each column low, reads the rows with INPUT_PULLUP, and prints `col,row` over serial. Without firmware, the diode-mode checks above are the proof. Pass: each of the 7 keys reports its own distinct row/col, none ghost.

## Stage C: reset + power switch

Solder RST1 (2 joints, 6.5 mm pitch, turned 90 deg per the plan). PWR1 (SK12D07VG4) sits between RAW and BAT_SW and is wireless-only: it has no function on USB power, so for the wired test fit it only to check the footprint (3 pins + legs), optional.

| Check | Pass |
|---|---|
| Press RST1 with USB connected | device resets / re-enumerates; also RST1 p1 to p2 beeps when pressed only |
| PWR1 (if fitted): p1 (RAW) to p2 (BAT_SW) in each lever position | beep in ON, open in OFF; USB behaviour unchanged |
| JP1 (BAT_P to BAT_SW) | leave open; never bridge for a Pro Micro. JST1 not fitted |

## Stage D: TRRS, PTC, serial resistor (continuity only)

Solder TRRS1 (cable out north), F1 (PTC), R1 (220 ohm, standing). Unplug USB first.

| Check | Pass |
|---|---|
| MCU1 pad 102 (D2) to TRRS1 p3 | about 220 ohm |
| VCC (JUG1 p1) to TRRS1 p4 (tip and ring 1 are shorted by the footprint) | a few ohm (PTC cold) |
| TRRS1 p2 to GND | beep |
| USB on, TRRS1 p4 to GND | about 5 V |
| USB on, TRRS1 p3 | about 0 V idle; no short to VCC |

Do not plug the TRRS cable with USB on: the free cable end would be live 5 V on tip/ring 1. A second board adds: serial link on D2 (`SERIAL`) and the second board's 5 V back-feed through the PTC (connect TRRS before USB); then split-half communication and half-detection can be tested.

## Stage E (optional, skip for first pass)

Encoder RE1: A=LED_R (D4 left), C=LED_G (C6 left), B=GND, push S1=COL7, S2=`t5_thumb_A`; it replaces T5 (S31), diode D31 required. Underglow UG1-6 (SMD, 5 V only) and JUG1 strip: only after A-D pass. Not covered here.

## Failure symptom to likely cause

| Symptom | Likely cause |
|---|---|
| Beep between VCC and GND after soldering | solder bridge at the module sockets or jumper pads; both-face jumper bridging |
| No USB enumeration, no LED | module reversed, 0.3 short, bad socket joint on RAW (pad 124) / GND, cable is charge-only |
| Enumerates, VCC 3.3 V | clone with 3.3 V regulator; check before underglow |
| Rows 1-4 dead on every key | jumper pads not bridged (or bridged on the wrong face) |
| One key dead | cold joint at its socket or diode; diode reversed; socket pad not seated |
| Key shows on the wrong row/col | wrong pin list in the test firmware (rows 5-12 swap on the right half only); diode in the wrong pair of holes |
| Ghost / multiple presses | diode reversed or missing for some key; solder bridge between adjacent diode holes |
| Whole column dead | column pin (MCU1 pad 9-15) joint, or firmware pin typo |
| Reset does nothing | RST1 joint, RST jumper pad (row 3) not bridged |
| TRRS D2 to p3 open | R1 not fitted / cold joint |
