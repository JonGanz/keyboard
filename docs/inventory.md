# Inventory

Purchase tracker for both halves. Status: owned / to buy / ordered / n/a. Qty total = 2 halves + spares. Update status as parts arrive; keep in step with `docs/plan.md` parts table and `docs/decisions.md`.

Builds: all, wireless (nice!nano, ZMK), wired (Pro Micro, QMK), MX, Choc, optional.

| Part | Spec / package | Qty per board | Qty total | Builds | Status | Source / notes |
|---|---|---|---|---|---|---|
| **Core** | | | | | | |
| PCB (reversible) | 142 x 119 mm, 2 layers, 1.6 mm | 1 | 2 (order 5 min, fab MOQ) | all | to buy | JLCPCB/PCBWay, phase 4 (not routed yet) |
| Diode | 1N4148 DO-35, 7.62 mm pitch | 31 | 68 | all | to buy | decision 9 (THT); +10% |
| Switch | MX or Choc v1 (PG1350) | 31 (30 with encoder) | 62 | MX / Choc | to buy | Choc v1 for this build (decision 1); switch model TBD |
| Hotswap socket, Choc | Kailh CPG135001S30 | 31 | 68 | Choc | to buy | +10%; only if Choc |
| Hotswap socket, MX | Kailh CPG151101S11 | 31 | 68 | MX | to buy | +10%; only if MX; later build (phase 7) |
| Keycaps | Choc v1 set, 31 per half | 31 | 62 | Choc / MX | to buy | profile/set TBD; MX caps for MX build |
| Pin header, 1x12 | 2.54 mm, male (or female sockets, see below) | 2 | 4 | all | to buy | controller footprint is 2 x 12 |
| Reset switch | PTS636 THT tact | 1 | 3 | all | to buy | |
| Power switch | SK12D07VG4, THT right-angle slide, 4 mm lever, 8.7 x 4.4 mm | 1 | 3 | all | to buy | decision 19; https://www.aliexpress.com/item/1005010652835713.html |
| **Controller variant** | | | | | | |
| nice!nano v2 | nRF52840, 2 x 12 | 1 | 2 | wireless | owned | decision 2 |
| Pro Micro (clone) | ATmega32U4, 2 x 12, USB-C or micro-USB | 1 | 2 | wired | to buy | decision 2a; model TBD |
| Header, 1x12 female socket | 2.54 mm, low profile | 2 | 4 | all | to buy | optional: socket the controller; else solder direct. Not decided |
| USB cable | USB-C (nice!nano) / per Pro Micro | 1 | 2 | all | to buy | data cable; match Pro Micro connector |
| **Wireless options** | | | | | | |
| LiPo battery | 303759, 3.7 V 700 mAh, 3.0 x 37 x 59 mm | 1 | 2 | wireless | owned | decision 3 |
| JST-PH connector | S2B-PH-K THT, 2 pin | 1 | 3 | wireless | to buy | check polarity vs LiPo lead |
| Battery solder jumper | PCB pad, no part | 1 | n/a | wireless | n/a | decision 3b; bridge for nice!nano only |
| RGB status LED | 3 mm RGB, 4-pin THT, common cathode/anode TBD | 1 | 3 | optional (wireless) | to buy | decision 4a; polarity must match footprint, check before ordering |
| LED resistors | axial THT, standing; value TBD (LED Vf) | 3 | 8 | optional (wireless) | to buy | R/G/B differ; see open questions |
| **Wired options** | | | | | | |
| TRRS jack | PJ-320A | 1 | 3 | optional (wired) | to buy | decision 2b |
| TRRS cable | 4-pole 3.5 mm, 1 cable | 0 (1 per pair) | 1 | optional (wired) | to buy | decision 2b; connect before USB |
| PTC fuse | ~200 mA, radial THT | 1 | 3 | optional (wired) | to buy | decision 2c; exact part TBD |
| Series resistor | 220 ohm axial THT, standing | 1 | 3 | optional (wired) | to buy | decision 2c; TRRS serial |
| EC11 encoder | stock EC11, with push switch | 1 | 2 | optional (wired) | to buy | decisions 16, 18; replaces T5 (sockets unsoldered); shaft/knob TBD |
| Encoder knob | fits EC11 shaft (6 mm D or knurled), height <= 30 mm | 1 | 2 | optional (wired) | to buy | decision 17 study |
| OLED | I2C on D0/D1, left half, Pro Micro only | 1 | 1 | optional (wired) | TBD | pin map shared pins; no footprint decided |
| **Optional** | | | | | | |
| Underglow LED | SK6812MINI-E, SMD, back face | TBD | TBD | optional | to buy | decision 4b; count TBD |
| Underglow cap | 0.1 uF SMD (typ. per LED) | TBD | TBD | optional | TBD | only if footprint adds one; not documented |
| **Mechanical / case** | | | | | | |
| M2 screw | length TBD (case + PCB stack) | 7 | 16 | all | to buy | 7 pinned holes per half |
| M2 heat-set insert | M2, short | 7 | 16 | all | to buy | case bosses; or standoffs, undecided |
| M2 standoff | length TBD | 7 | 16 | all | TBD | only if used instead of printed bosses |
| Case filament | PETG or ASA (research: PETG/ASA) | n/a | 1 spool | all | to buy | decision 10; not verified |
| Foam | 1-2 mm, under PCB | n/a | 1 sheet | all | to buy | research note; relief for sockets |
| Rubber feet / bumpers | silicone, adhesive | 4 | 10 | all | to buy | count and size TBD |
| Tenting hardware | magnets / 1/4"-20 insert / legs | TBD | TBD | optional | TBD | decision 10, open (phase 5) |
| **Tools / consumables** | | | | | | |
| Solder, flux, iron | leaded or lead-free, flux pen | n/a | n/a | all | TBD | check own stock; all parts self-soldered (decision 9) |
| Tweezers / desoldering braid | | n/a | n/a | all | TBD | for SK6812MINI-E and sockets |
| Spare switch puller / keycap puller | | n/a | 1 | all | TBD | |

## Open questions

- Underglow: LED count, per-LED decoupling cap (decision 4b, plan phase 3).
- LED resistor values: no values documented; need RGB LED part (Vf per colour, common anode/cathode) and 3.3 V rail.
- PTC fuse exact part and hold current (~200 mA, decision 2c).
- Case hardware: M2 screw length, insert vs standoff, bumper size (phase 5, case not designed).
- Tenting mechanism (decision 10, open).
- Controller socketed or soldered (header vs socket).
- Switch model, keycap set, Pro Micro clone model, OLED yes/no.
- Is SK12D07VG4 already purchased? Decision 19 lists only a source URL; marked to buy.
- Qty are provisional until routed PCB and BOM export (phase 4).
