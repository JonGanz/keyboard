# Shopping list: electronics for one left + one right board

Derived from `docs/inventory.md` (the tracker) and `docs/plan.md` (parts table). Scope: electronics only; case hardware, filament, keycaps and tools are in the inventory. Qty = parts for 2 boards (1 left, 1 right) and the suggested order with spares. Status: owned items come from the inventory only, so tell me what else you have.

Assumed build: **wireless Choc** (nice!nano, ZMK), the main build. Wired-build parts, the encoder and underglow are separate blocks below. The PCB reverses, so the same board makes both halves.

## 1. Core (every build)

| Part | Spec | Needed | Order | Status | Notes |
|---|---|---|---|---|---|
| PCB | 145.0 x 118.8 mm, 2 layers, 1.6 mm, reversible | 2 | 5 (fab minimum) | to buy | gerber + drill zip exported (`fab/main-routed-fab.zip`, `tools/export_fab.sh`, bare PCB: no BOM / CPL, hand-soldered); ordering size 145 x 119 mm. Plated slots are now >= 2x their width (JLCPCB rule); confirm in the fab's DFM |
| Diode | 1N4148 DO-35, THT | 62 | 68 | to buy | 31 per board |
| Switch | Kailh Choc v1 (PG1350) | 62 | 62 | to buy | 30 per board if the encoder replaces T5 |
| Hotswap socket | Kailh CPG135001S30 (Choc v1) | 62 | 68 | to buy | 31 per board; T5 sockets left off when the encoder is fitted |
| Pin header | 1x12, 2.54 mm male | 4 | 4 | to buy | 2 per board |
| Header socket | 1x12 female, low profile | 4 | 4 | to buy | optional: socket the controller instead of soldering it |
| Reset switch | PTS636 THT tact, 6.5 mm pad pitch | 2 | 3 | to buy | |
| USB cable | USB-C data cable | 2 | 2 | to buy | one for each half's programming and charging |

## 2. Wireless parts (nice!nano build)

| Part | Spec | Needed | Order | Status | Notes |
|---|---|---|---|---|---|
| nice!nano v2 | nRF52840, 2 x 12 | 2 | 2 | **owned** | |
| LiPo battery | 303759, 3.7 V 700 mAh, 3.0 x 37 x 59 mm | 2 | 2 | **owned** | check the lead connector and polarity against the board's JST |
| JST-PH connector | S2B-PH-K THT, 2 pin | 2 | 3 | to buy | footprint pins from the body: GND -1 mm, BAT_P +1 mm. Check polarity against the LiPo lead |
| Power switch | SK12D07VG4, THT right-angle slide | 2 | 3 | to buy | https://www.aliexpress.com/item/1005010652835713.html (decision 19) |
| RGB status LED | 3 mm RGB, 4-pin THT, common cathode | 2 | 3 | to buy | optional, wireless only. Real lead pitch unknown (footprint assumes 1.7 mm) |
| LED resistors | axial THT, 3 per board | 6 | 8 | to buy | values TBD: buy an assortment (100, 150, 220, 330, 470, 680 ohm). Red needs more than green or blue, but I haven't calculated them |

JP1, the JST jumper pairs and the MCU jumper pads are solder bridges on the board, not parts.

## 3. Wired build instead of wireless (Pro Micro, QMK)

Do not buy these for the wireless build. They replace the power switch, JST, battery and LED.

| Part | Spec | Needed | Order | Status | Notes |
|---|---|---|---|---|---|
| Pro Micro | ATmega32U4, 2 x 12, 5 V, USB-C or micro-USB | 2 | 2 | to buy | check the clone has 5 V on VCC (some put 3.3 V); model TBD |
| TRRS jack | PJ-320A | 2 | 3 | to buy | |
| TRRS cable | 4-pole 3.5 mm | 1 | 1 | to buy | connect before USB |
| PTC fuse | about 200 mA, radial, 5.08 mm lead pitch | 2 | 3 | to buy | exact part TBD |
| Serial resistor | 220 ohm axial THT | 2 | 3 | to buy | |

## 4. Optional add-ons

| Part | Spec | Needed | Order | Builds | Notes |
|---|---|---|---|---|---|
| EC11 encoder | stock EC11 with push switch | 2 | 2 | wired (optional) | replaces the T5 switch; the terminal slots are 1.25 x 0.5 mm; knob TBD |
| Encoder knob | fits the EC11 shaft (6 mm D or knurled), height 30 mm or less | 2 | 2 | wired | |
| Underglow LED | SK6812MINI-E, reverse mount | 12 | 14 | wired Pro Micro only (5 V) | 6 per board. Not for the nice!nano (3.3 V) |
| Underglow strip header | 1x3 pin header, 2.54 mm male | 2 | 2 | wired only | plus a 3-pole pigtail and an addressable 5 V strip if used |
| Flux, braid | see inventory tools | | | | needed for the SK6812MINI-E and solder jumpers |

## 5. Open before ordering

- Switch and keycap choice (Choc v1 assumed).
- Wired or wireless first: the lists differ in section 2 and 3 only.
- LED resistor values and the exact RGB LED part (datasheet for forward voltages).
- PTC fuse part, for the wired build.
- Socketed or soldered controller.
- BOM and CPL export from the final board, which will replace these provisional counts.
