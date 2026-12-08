# Shopping list: electronics for one left + one right board

Derived from `docs/inventory.md` (tracker), `docs/plan.md` and `docs/sourcing-options.md` (candidates, datasheet checks, links). Scope: electronics only; case hardware, filament, keycaps and tools are in the inventory. Need = 2 boards (1 left, 1 right); Order = with about 10 % spares. Item numbers are stable: use them to ask for sourcing. Prices and stock were mostly not checked (retail sites blocked automated fetches).

Build assumed: **wireless Choc**, controllers socketed (decision 40). Sections C and D are only for the wired build and options. The PCB is reversible, so the same board makes both halves.

## A. Core

| # | Part | Spec | Need | Order | Status | Pick / notes |
|---|---|---|---|---|---|---|
| 1 | PCB | 145 x 119 mm, 2 layers, 1.6 mm, reversible | 2 | 5 (fab minimum) | to buy | `fab/main-routed-fab.zip`; confirm in the fab's DFM (slots, figure-8 holes) |
| 2 | Diode | 1N4148, DO-35 THT | 62 | 68 | to buy | |
| 3 | Switch | Kailh Choc v1 (PG1350) | 62 | 62 | to buy | 30 per board if the encoder replaces T5 |
| 4 | Hotswap socket | Kailh CPG135001S30 | 62 | 68 | to buy | T5 sockets left off when the encoder is fitted |
| 5 | Controller socket | Mill-Max 315-43-112-41-003000, 1x12 female, 2 per controller | 4 | 4 | to buy | 2.413 mm above board; -001000 variant is 3.099 mm. nice!nano underside clearance unverified: measure the module |
| 6 | Controller pins | Mill-Max 3320-0-00-15-00-00-03-0 (round 0.508 mm, 6.35 mm long) | 4 | 4 | to buy | standard 0.64 mm square header pins do NOT fit the Mill-Max sockets (max 0.559 mm): do not use the pins that came with the nice!nano |
| 7 | Reset switch | C&K PTS636 SL43 LFS (4.3 mm; 5.0 mm: SL50 / SM50 / SP50) | 2 | 3 | to buy | C&K land is 1.2 mm holes at 6.4 mm; ours 1.0 mm at 6.5 mm: lead thickness unconfirmed, may be tight |
| 8 | USB cable | USB-C data cable | 2 | 2 | to buy | |

## B. Wireless

| # | Part | Spec | Need | Order | Status | Pick / notes |
|---|---|---|---|---|---|---|
| 9 | nice!nano v2 | nRF52840 | 2 | 2 | owned | |
| 10 | LiPo battery | 303759, 3.7 V 700 mAh | 2 | 2 | owned | check the lead connector family and polarity with a multimeter |
| 11 | JST-PH connector | JST S2B-PH-K-S(LF)(SN), side entry; LCSC C173752 | 2 | 3 | to buy | matches our footprint (plug mates parallel to the PCB) |
| 12 | Power switch | SK12D07VG4 slide switch | 2 | 3 | to buy | https://www.aliexpress.com/item/1005010652835713.html; ON lever position unconfirmed (fit test open) |
| 13 | RGB status LED | 3 mm, common cathode, 4-lead | 2 | 3 | **open** | no 3 mm part with a datasheet (pitch, Vf) found; footprint assumes 1.7 mm pitch; optional |
| 14 | LED resistors | Yageo MFR25SFTF52-xxxx (1.9 mm body miniature 1/4 W) | 6 | 8 | to buy | red 470 R (about 2 mA), green / blue 100 R (protective only: Vf about 3.2 V on a 3.3 V rail, tune by eye); standard 1/4 W bodies are 2.4 mm and do not fit the 2.0 mm silk circle |

## C. Wired build only

| # | Part | Spec | Need | Order | Pick / notes |
|---|---|---|---|---|---|
| 15 | Pro Micro | ATmega32U4, 5 V | 2 | 2 | check VCC is 5 V; model open |
| 16 | TRRS jack | XKB PJ-320A, through-hole; LCSC C2884926 | 2 | 3 | datasheet pin offsets match; board holes are larger (fits loosely) |
| 17 | TRRS cable | 4-pole 3.5 mm | 1 | 1 | |
| 18 | PTC fuse | Bourns MF-R025 (0.25 A hold) with underglow, MF-R020 without | 2 | 3 | **conflict**: real parts are about 7.4 mm wide x 3.1 mm x 12 mm tall; our footprint is 5 x 3 mm and the case roof assumes 8 mm. 0.2 A trips under full-white underglow (about 220 mA) |
| 19 | Serial resistor | Yageo MFR25SFTF52-220R | 2 | 3 | |

## D. Optional

| # | Part | Spec | Need | Order | Pick / notes |
|---|---|---|---|---|---|
| 20 | EC11 encoder | with push switch | 2 | 2 | wired builds; slots 1.25 x 0.5 mm |
| 21 | Encoder knob | fits the EC11 shaft | 2 | 2 | |
| 22 | Underglow LED | SK6812MINI-E (3.2 x 2.8 x 1.78 mm): Adafruit 4960 10-pack (USD 2.95 seen), 2 packs; LCSC C5149201 (OPSCO) is cheaper | 12 | 14 | wired Pro Micro only; plain "SK6812 MINI" (3535) and MINI-EA / MINI-HS are different parts |
| 23 | Strip header | 1x3 cut from a 40-pin 2.54 mm break-away strip (Amphenol FCI 68000-236HLF or Sullins PRPC040SAAN-RC) | 2 | 2 | which face gets the plastic is open; plus a 3-pole pigtail for a 5 V strip |

## Open before ordering

- Item 13 (RGB LED part), and item 14's values depend on it.
- Item 18 (PTC size vs case roof).
- Item 5 clearance: measure the nice!nano underside and pin stick-out against the stack.
- Item 7: lead thickness against the 1.0 mm drill.
- Wired or wireless first, switch and keycap choice.
