# Sourcing options (research, 2026-12-08)

Research only: nothing bought, no accounts, no carts. Items are numbered as in `docs/shopping-list.md` (itemized list). Buyer assumed in the US. Quantities are for 2 boards (1 left, 1 right) plus spares.

How to read: "seen" = on a page I fetched on 2026-12-08. "Not checked" = not seen. "From memory" = not verified. Retail sites (Digi-Key, Mouser, LCSC, JLCPCB prices) mostly refused automated fetches, so most prices are "not checked". Datasheets I could read are cited with URLs.

Known corrections to the brief: the SK6812MINI-E body is 3.2 x 2.8 x 1.78 mm (OPSCO datasheet rev 04), not 3.5 x 3.5 mm; our 3.6 x 3.1 mm cutout is consistent with 3.2 x 2.8.

## Summary (recommendations)

| Item | Recommended MPN | Source | Unit price seen |
|---|---|---|---|
| 5 Socket | Mill-Max 315-43-112-41-003000 + loose pins Mill-Max 3320-0-00-15-00-00-03-0 | Mouser / Digi-Key | not checked (search snippet only: Mouser about $4.31 at qty 1, unconfirmed) |
| 7 Reset switch | C&K PTS636 SL43 LFS (Digi-Key CKN12301-ND, alias GSPTS003901) | Digi-Key / Mouser / LCSC (C2689636 is the SM43 variant) | not checked (SP43 variant seen on digikey.co.uk: GBP 0.13 at qty 1, 7,944 in stock) |
| 11 JST-PH | JST S2B-PH-K-S(LF)(SN) | LCSC C173752 / Digi-Key / Mouser | not checked |
| 13 RGB LED | none verified: no 3 mm common-cathode 4-lead RGB with a real datasheet found | n/a | n/a |
| 14 LED resistors | Yageo MFR25SFTF52-xxxx (miniature 1/4 W, body 1.9 mm per Yageo catalog): 470 R red, 100 R green, 100 R blue | Digi-Key | not checked |
| 16 TRRS jack | PJ-320A (XKB drawing matches footprint); LCSC C2884926 XKB, or C18185602 SHOU HAN PJ-320A-4P | LCSC | not checked |
| 18 PTC | Bourns MF-R025 (0.25 A hold) if underglow is fitted, MF-R020 otherwise; both too large for footprint and 8 mm roof (see item 18) | Digi-Key / Mouser | not checked |
| 19 Series resistor | Yageo MFR25SFTF52-220R | Digi-Key | not checked |
| 22 Underglow LED | Adafruit 4960 (10-pack SK6812-E), buy 2 packs; LCSC C5149201 (OPSCO SK6812MINI-E) as the cheap source | Adafruit / LCSC | Adafruit USD 2.95 per 10 (1-9 packs), seen, in stock |
| 23 Header | Standard 1x3 break-away from a 40-pin 2.54 mm strip (Amphenol 68000-236HLF family or Sullins PRPC040SAAN-RC) | Digi-Key / Mouser | not checked |

## 5. Controller sockets and pins (nice!nano v2, reverse-mounted)

Our footprint: 2 x 12, 2.54 mm pitch, row spacing 15.24 mm, plated 1.0 mm hole, pad 1.8 mm (`mcu_nice_nano.js`). Module sits components-toward-PCB on the sockets, USB north.

| Option | MPN | Verified specs (Mill-Max datasheet PDF, seen 2026-12-08) | Risk |
|---|---|---|---|
| A (recommended) | Mill-Max 315-43-112-41-003000 (1x12) | above-board 2.413 mm, insulator 1.803 mm, tail 2.413 mm, tail dia 0.762 mm, mounting hole 0.965 mm, accepts lead 0.381-0.559 mm dia, single row, tin shell / gold contact | Accepts max 0.559 mm: the 0.508 +-0.051 mm 3320 pin sits at the upper limit |
| B | Mill-Max 315-43-112-41-001000 (1x12) | above-board 3.099 mm, insulator 2.794 mm, tail 2.743 mm, tail dia 0.762 mm, hole 0.965 mm, accepts 0.381-0.635 mm | 0.69 mm taller; wider lead range |
| C | 315-93-164-41-003000 (64-pos, plating code 93) | seen only as the part in the Lectronz socket kit, page says "3.1 mm height over PCB" | That height conflicts with the 2.413 mm datasheet value for the -003000 family; not verified, only useful if cut to length |
| Pins | Mill-Max 3320-0-00-15-00-00-03-0 (single loose pin, bulk) | body/head/tail 0.508 mm dia, overall 6.35 mm, mounting hole 0.610 mm | Loose pins: 48 for 2 boards, plus spares. Alignment matters (Lectronz note: insert pins into the socket first, then solder the module) |

Datasheets: `https://www.mill-max.com/products/datasheet/sockets/315-43-112-41-003000`, `.../315-43-112-41-001000`, `https://www.mill-max.com/products/datasheet/pins/3320-0-00-15-00-00-03-0`. Lectronz kit page (sockets + pins, nice!nano listed): https://lectronz.com/products/socket-kit-for-controller.

Fit and stack:
- Tail 0.762 mm in a 1.0 mm drill: 0.12 mm per side, fine (Mill-Max recommends 0.965 mm).
- Module underside height above PCB is set by how far the pin sticks out of the module: it can be as low as 2.413 mm (module resting on the socket) up to about 4.4 mm (pin tip bottomed in the socket; my estimate from 6.35 mm pin minus 1.6 mm PCB, not measured). Mechboards reports about 3.1 mm for its reverse-mount stack (https://mechboards.co.uk/products/machine-pin-sockets, search snippet).
- **Cannot confirm** the clearance to the nice!nano v2 underside components: no official drawing or component-height data found (nicekeyboards.com pages give no dimensions; retailers say 3.3 mm total height, 1.6 mm PCB). Measure the owned module with calipers (tallest part on the face that will point at the PCB), then compare with 2.413 mm.
- Conflict: `docs/shopping-list.md` lists "Pin header 1x12 male" for the module. Standard 0.64 mm square header pins (about 0.9 mm diagonal) do not fit Mill-Max low-profile sockets (max 0.559 or 0.635 mm round). Use round 0.508 mm pins, cut diode legs, or an alternative socket.
- Price/stock: not checked.

Recommendation: A + 3320 pins; fall back to B if the pin accept limit is tight or the module needs more standoff.

## 7. Reset switch (PTS636, THT)

Footprint: pads at x = +-3.25 (6.5 mm pitch), drill 1.0, pad 1.8, silkscreen body 6.0 x 3.5 (`reset_switch_tht_top.js`).

C&K datasheet (copy seen, revision dated 7 Oct 2020): https://static.chipdip.ru/lib/287/DOC011287439.pdf. Newer revision dated 03/14/25 exists at ckswitches.com but returned "access denied". Body 6.0 +-0.2 x 3.5 +-0.2 mm, THT heights 4.3 and 5.0 mm (2.5 mm is SMT only). Digi-Key lists "actuator height off PCB 4.30 mm" for the 43 parts, so the height is measured from the PCB.

| Option | MPN | Force / travel / life | Height | Source |
|---|---|---|---|---|
| A (recommended) | PTS636 SL43 LFS (Digi-Key CKN12301-ND) | 130 gf, 0.25 mm, 50,000 | 4.3 mm | Digi-Key, Mouser (611-PTS636SL43LFS), LCSC |
| B | PTS636 SM43 LFS (LCSC C2689636, the ceoloide footprint datasheet) | 180 gf, 0.30 mm, 50,000 | 4.3 mm | LCSC |
| C | PTS636 SM50 LFS or SL50 LFS | 180 / 130 gf | 5.0 mm (more actuator stick-out for a roof pin hole) | listed in the datasheet; stock not checked |
| D | PTS636 SP43 LFS (Digi-Key CKN12304-ND) | 320 gf, 0.30 mm, 20,000 | 4.3 mm | seen digikey.co.uk: GBP 0.13 at qty 1, 7,944 in stock, 12 week lead time |

Compatible alternative: Panasonic EVQ-PE4 / PE5 / PE6 (6.0 x 3.5 mm DIP top push) per https://na.industrial.panasonic.com/products/switches-encoders-interface-devices/switches/light-touch-tactile-switches/series/79328; page returned 502, pitch and heights not verified.

Footprint conflicts (datasheet THT drawing): PCB land is 2 holes dia 1.2 mm at 6.4 mm spacing; ours is 1.0 mm drill at 6.5 mm. Lead thickness is not readable from the drawing; lead width is 1.0 mm, so a 1.0 mm hole is tight for a lead 1.0 mm wide. Verify on arrival with the fit-test plate. Pitch difference is 0.1 mm.

Case: with a 4.3 mm part the actuator top is 4.3 mm above the PCB face it is mounted on; a 5.0 mm part gets closer to the roof. A pin hole through the roof needs the actuator plus pin travel to reach it; choose height after the case roof gap is fixed. Reversible footprint: the part is inserted from either face.

## 11. JST-PH battery connector

JST datasheet (PH series, side-entry table): https://cdn.sparkfun.com/assets/0/e/f/7/2/ePH.pdf. JST drawing: S2B-PH-K-S is the SIDE entry type (B2B-PH-K-S is top entry), 2.0 mm pitch, 2 circuits, B = 5.9 mm wide, 6.25 mm deep, 4.8 mm high, 2 A, 100 V, PCB hole phi 0.7 +0.1 / 0 (from the JST sheet; our drill 0.75 is inside that).

Our footprint (`battery_connector_jst_ph_2.js`): pins at x = +-1, drill 0.75, fab outline 5.9 wide and y from -1.35 to 6.25 (6.25 deep), courtyard to y = 10.5 for the plug. That matches the SIDE-ENTRY S2B: the plug mates sideways along +y, parallel to the PCB, so the case needs a wire/plug pocket on that side, no roof hole. Do not buy B2B-PH-K (top entry, different body).

| Option | MPN | Notes |
|---|---|---|
| A (recommended) | S2B-PH-K-S(LF)(SN) | The (LF)(SN) is the RoHS label on the same part, S = natural white. LCSC C173752 (page seen: no price or stock shown; attributes: right angle, 5.9 mm, brass/tin). JLCPCB C173752 lists 4.8 mm board height, 7.6 mm. Also at Digi-Key, Mouser, RS, Future (Future lead time 16 weeks, MOQ 300 per search) |
| B | S2B-PH-K-S in other plating/pack variants | JST ePH sheet also shows S2B-PH-KL (not checked) |
| Pin-compatible alternate | none found | search found only JST originals; do not assume a clone has the same kinked-pin side-entry body |

LiPo 303759 lead connector is unknown (no listing found). To check: connector family (JST-PH 2.0 mm vs JST-SH 1.0 / GH 1.25 / MX 1.25 / Molex 2.0), then polarity: measure the lead voltage with a multimeter before plugging in. Red/black wire colour does not guarantee polarity (vendors differ; sources: Digi-Key maker blog, SparkFun LiPo care guide). If reversed, swap the wires in the plug by lifting the contact retention tab. Footprint silkscreen shows polarity; the footprint assumption is GND at -1 mm, BAT_P at +1 mm (shopping list).

## 13. 3 mm RGB LED, common cathode, 4 leads

**No part found** that has all of: 3 mm, common cathode, 4 leads, real datasheet with lead pitch and per-colour Vf. Searches of Digi-Key, Mouser, LCSC, Kingbright, Wurth, Lumex, RS gave only 5 mm RGB parts, 3 mm bi-colour (3 lead) parts, common-anode parts or SMD parts.

What I did find:

| Candidate | Spec seen | Lead pitch | Fit to 1.7 mm footprint |
|---|---|---|---|
| Arcade Express "3mm RGB LED common cathode" (OEM, EUR 0.50, https://www.arcadexpress.com/en/electronics-power-supplies/874-3mm-rgb-led-diode-3mm-common-cathode.html) | Vf: R 1.9-2.1 V, G 3.1-3.3 V, B 3.0-3.2 V (shop text, no datasheet) | not listed | unknown |
| RS PRO 0588791 (5 mm, datasheet https://docs.rs-online.com/37ae/A700000013964624.pdf) | CC, diffused; Vf R 1.6/2.0/2.4 V, G and B 2.8/3.2/3.6 V (min/typ/max at 20 mA) | 1.27 mm between adjacent leads (3.81 mm over 4 leads) | 5 mm body: does not fit the 3.4 mm flange footprint; lead order is B, R, common, G, differs from ours (R, K, G, B) |
| SparkFun COM-00105/09264 (5 mm) | Vf 2.0 / 3.2 / 3.2 V (store text) | not on page | 5 mm |

Findings: every datasheet-backed 4-lead RGB found has 1.27 mm lead pitch (5 mm family). A 3 mm part probably has similar tight spacing (from memory, unverified). With our 1.7 mm pitch the outer leads would have to spread by about 0.43 mm each step; leads can be bent. Pin order varies by maker (RS PRO: B, R, K, G); with a different order the colours land on the wrong resistors (not dangerous at these currents, but the colours swap).

Plan: buy a small bag of whichever generic 3 mm CC 4-lead parts are available and measure pitch, flat edge side and pin order before ordering PCBs, or set the footprint `pitch` parameter to the measured value. Datasheet-backed alternative: use a 5 mm RS PRO part only if the footprint is changed (not recommended).

## 14. LED resistors

Assumptions: 3.3 V rail (nice!nano VCC, decision 30), GPIO high about VDD minus 0.2 to 0.4 V under load. nRF52840 standard drive source current: I_OH,SD min 1 mA, typ 3 mA, max 4 mA at VDD - 0.4 V (Nordic electrical specification page, via search snippet: https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/_tmp/nrf52840/autodita/current/parameters.frontpage.html; I could not read the table directly, high-drive rows not confirmed). Target: about 2 mA per LED, within standard drive, plenty bright for a status LED. Vf values below are the RS PRO 5 mm sample figures (typical at 20 mA) since no 3 mm datasheet exists; Vf drops at low current, from memory, unverified, so real currents will be somewhat higher for G and B.

| Path | Vf typ (20 mA) | Calc R for 2 mA | E24 pick | Current with pick |
|---|---|---|---|---|
| Red | 2.0 V | (3.3 - 0.3 - 2.0) / 2 mA = 500 R | 470 R (510 R is the other E24 neighbour) | about 2.1 mA (1.96 mA with 510 R) |
| Green | 3.2 V | no headroom: (3.3 - 0.3) - 3.2 < 0, so current is set by the LED knee, not by R | 100 R (protective, keeps current below the 4 mA drive limit if Vf is low) | likely 0.5 to 3 mA; tune by eye |
| Blue | 3.2 V | same as green | 100 R | likely 0.5 to 3 mA |

Consequence: the shopping-list assortment (100, 150, 220, 330, 470, 680) covers this. If green or blue are too dim, drop to 47 R; with Vf at the 3.6 V max they may stay nearly dark on a 3.3 V rail, which is a property of 3.3 V drive, not a resistor choice.

Footprint check (`passive_tht_2pin.js`, config): LED resistors use `body_size [2.0, 2.0]` (silkscreen circle 2.0 mm, courtyard margin 0.1), pad 1.65, pitch 2.54, standing. Serial resistor uses 2.6 mm.

| Option | MPN | Body | Fit |
|---|---|---|---|
| A (recommended) | Yageo MFR25SFTF52-xxxxR (miniature style; e.g. MFR25SFTF52-220R seen on Digi-Key HK; MFR25SFTE52-470R / -220R seen on element14, 0.25 W, 200 V, axial) | L 3.4 +-0.3, dia 1.9 +-0.2 mm, lead 0.45 mm (Yageo MFR catalog, https://www.pdp8online.com/mfm/board/datasheets/Yageo_MFR.pdf, older copy; the "MFR25S" miniature column) | dia up to 2.1 mm: about equal to the 2.0 mm silk circle |
| B | Yageo MFR-25FRF52-xxxxR / MFR-25FBF52 (standard 1/4 W) | L 6.3 +-0.5, dia 2.4 +-0.2 mm | up to 2.6 mm: exceeds the 2.0 mm circle by 0.4 to 0.6 mm; check neighbours and the courtyard |
| C | Vishay MRS25 | dia 2.5 max (search summary; official PDF not read), 0.6 W part | too big |

Cheap assortment: not verified. Typical 1/4 W kits are 2.3 to 2.5 mm body (from memory, unverified), so they exceed our 2.0 mm silkscreen circle; for 6 LED resistors per 2 boards, buying 10 of each value of option A is cheap.

## 16. TRRS jack PJ-320A

Footprint (`trrs_pj320a.js`, config: reversible, symmetric, pad_extra 0.1): body 6.1 x 12.1 outline, NPTH 1.5 mm at y = 1.6 and 8.6 (7.0 mm apart), oval slots 0.9 wide at y = 3.2 (pin 2, sleeve), 6.2 (pin 3, ring 2), 10.75 (tip slot 2.6 long covering the pin 4 and 5 positions).

XKB PJ-320A drawing (seen, https://atta.szlcsc.com/upload/public/pdf/source/20211009/3530D3239D5E54DF713226555EC23A50.pdf): body 6.1 wide, 12.2 long (13.2 overall), height 5.0, pins 2, 3, 4 at 3.0 and 4.0 mm spacing, terminal 5 on the opposite row, positioning holes 2 x dia 1.2 mm at 7.0 mm spacing, terminal slots 0.5 x 1.5 mm. All our pin offsets match (hole to pin 2 = 1.6 mm, 3.0 to pin 3, 4.0 to pin 4). Our holes are bigger than the drawing (1.5 vs 1.2 mm; slots 0.9 vs 0.5 mm), so the part fits loosely but solders fine.

| Option | MPN | Source | Notes |
|---|---|---|---|
| A (recommended) | XKB PJ-320A | LCSC C2884926 (seen: through hole, right angle, 14.2 x 6.2 x 5 mm, 500 mA, 30 V; page says "stereo", so confirm 4 terminals on arrival) | Same maker as the verified drawing |
| B | SHOU HAN PJ-320A-4P | LCSC C18185602 | datasheet not read |
| C | CAX PJ-320A-4P (C50176629), kinghelm KH-PJ-320A-Z (C3038674), Hong Cheng HC-PJ-320A (C7501806, the footprint's cited datasheet, not readable) | LCSC | drawings not compared |
| D | Tayda PJ-320A | taydaelectronics.com | page refused fetch; not checked |

Not footprint-compatible: SparkFun/CUI SJ-43514 (different pinout and size), SMD TRRS jacks, PJ-320D, PJ-3120 variants (not checked, from memory these differ). Check on arrival that the shipped part has the same drawing as XKB.

Quantity: 2 needed, 3 ordered (shopping list). Prices: not checked.

## 18. PTC fuse (wired TRRS link)

Footprint: `passive_tht_2pin`, pitch 5.08, rect body 5.0 x 3.0; case roof assumes 8 mm max height.

| Option | MPN | Hold / trip | Size (datasheet) | Source |
|---|---|---|---|---|
| A | Bourns MF-R025 | 0.25 A / 0.50 A, 60 V, Imax 40 A, Rmin 1.00, Rmax 1.95 ohm | width 7.4 max, height 12.7 max, thickness 3.1 max, lead spacing 5.1 +-0.7, lead dia 0.51 mm | Digi-Key / Mouser |
| B | Bourns MF-R020 | 0.20 A / 0.40 A, 60 V, Imax 40 A, Rmin 1.50, Rmax 2.84, R1max 4.40 ohm, trip 2.2 s at 1.0 A | same body (7.4 x 12.7 x 3.1) | Digi-Key / Mouser |
| C | Littelfuse RXEF020 (also RXEF020-2 seen on Digi-Key) | 0.20 A / 0.40 A, 72 V | from listings: 7.4 x 3 x 11.7 mm, lead pitch 5.1 (datasheet table not read) | LCSC C413561, Digi-Key |

Bourns datasheet: https://www.bourns.com/docs/Product-Datasheets/mfr.pdf (seen; dimension letters A width, B height, C lead spacing, E thickness).

**Conflicts**: every 0.2 to 0.25 A radial PTC I found is about 7.4 mm wide, 3.1 mm thick and 11.7 to 12.7 mm tall. Footprint body 5.0 x 3.0 is 2.4 mm too narrow; the 8 mm roof is 4 to 5 mm too low. The pads at 5.08 pitch are fine (5.1 +-0.7). Either bend the leads to lay the part flat (about 7.4 x 12 x 3 mm footprint, needs board area and a courtyard update), or pick a thinner, shorter device (none found). Not resolved.

Hold current reasoning (assumptions marked): the link supplies the slave half from USB 5 V; USB 2.0 budget 500 mA. Slave load = Pro Micro (about 20 to 30 mA, from memory, unverified) + 6 SK6812MINI-E (OPSCO datasheet: 12 mA per colour channel, IDD 1 mA, so about 37 mA per LED at full white, about 220 mA for six). Bourns derating: MF-R020 holds 0.16 A at 40 C and 0.14 A at 50 C. So 0.2 A hold trips under full-white underglow on the slave; fine for a half without underglow or with firmware brightness limited to about 40 percent. For full-white margin use MF-R025 (0.20 A at 40 C, trip 0.5 A at 23 C) and keep the TRRS contact rating in mind (listing says 500 mA). Hold must stay below the 500 mA USB budget and the jack rating; trip current should not exceed it by much.

## 19. Series resistor, 220 ohm

Same footprint rules as item 14 (serial resistor uses `body_size [2.6, 2.6]`, so even the standard 2.4 +-0.2 mm body fits).

| Option | MPN | Source |
|---|---|---|
| A (recommended) | Yageo MFR25SFTF52-220R (0.25 W, 1 percent, axial, metal film; seen on digikey.hk listing, price not read) | Digi-Key |
| B | Yageo MFR-25FRF52-220R (seen on Mouser listing; 100 ppm, 250 V) or MFR-25FTE52-220R (LCSC C172985, RS) | Mouser / LCSC |
| C | Same assortment as item 14 (220 R is in the shopping-list assortment) | any |

## 22. Underglow LED (SK6812MINI-E)

OPSCO datasheet rev 04 (seen, https://akizukidenshi.com/goodsaffix/sk6812mini-e.pdf): body 3.2 x 2.8 x 1.78 mm, overall width with leads 5.88 mm (each lead 1.34 mm long), lens 0.84 mm, VDD 3.7 to 5.5 V (5.2 V typical), logic high 0.7 x VDD, static IDD 1 mA, "12 mA" current version, pins: 1 VDD, 2 DOUT, 3 GND, 4 DIN, MSL level 5a (24 h floor life after opening, bake before hand soldering if the bag was open). Recommended pad drawing on page 4. Matches our footprint header (VCC, data out, GND, data in).

| Option | MPN | Source | Seen |
|---|---|---|---|
| A (recommended for hobby qty) | Adafruit 4960 "NeoPixel Reverse Mount RGB LEDs, 10 pack of SK6812-E" | https://www.adafruit.com/products/4960 | USD 2.95 (1-9), 2.66 (10-99), in stock; 3.1 x 2.7 x 1.7 mm excl. pads, cutout required, 5 V, 12 mA constant current; Adafruit datasheet https://cdn-shop.adafruit.com/product-files/4960/4960_SK6812MINI-E_REV02_EN.pdf (not read) |
| B | OPSCO SK6812MINI-E | LCSC C5149201 | price shown in search about USD 0.086 for 5+ and stock about 181k (search snippet, not read on the page) |
| C | Tayda "SK6812 MINI-E" | taydaelectronics.com | search snippet: USD 0.10 each, 210 available (page refused) |
| D | AliExpress listings | not checked | counterfeit risk, no way to verify |

Warnings: LCSC also lists OPSCO SK6812MINI-EA (C5378731) and SK6812MINI-HS (C2922787), which are different parts; JLCPCB C9900001298 is an assembly-service part, not the OPSCO original. Pin numbering differs between older SK6812 mini datasheets (the Shenzhen 3535 mini sheet has DIN on pin 1). "SK6812 MINI" without -E is the 3.5 x 3.5 mm 3535 top-emitter, which is NOT this part. Keep the original bag until soldering; 3.3 V data from a nice!nano is below the 0.7 x VDD threshold (3.5 V at 5 V), which is why underglow is wired Pro Micro only (decision 30).

Quantity: 12 needed, 14 ordered; Adafruit: 2 packs (20 LEDs, USD 5.90 seen).

## 23. Underglow strip header (1x3, 2.54 mm)

Footprint: plain vertical pins, drill 1.0 mm, pad 1.7, pin 1 north, plated holes both faces (`pin_header_1x3.js`).

Standard break-away strips (verified values are from distributor listings, not read from a full datasheet):

| Option | MPN | Mating length | Tail | Overall | Notes |
|---|---|---|---|---|---|
| A | Amphenol FCI 68000-236HLF (1x36, break away) | 5.84 mm | 2.41 mm post (listings) | 10.80 mm contact | Digi-Key/Heilind listings |
| B | Sullins PRPC040SAAN-RC (1x40) | 5.842 mm mating | tail not confirmed | height 8.74 mm (datasheets.com/Lion Circuits) | right-angle sibling PRPC040SGAN-M71RC lists 3.05 mm post and 2.50 mm insulation height; do not assume for the straight part |
| C | FCI 68002-236HLF | 5.84 mm | 3.81 mm post | 12.19 mm contact | longer tail |

Plastic body height is about 2.5 mm on standard strips (from memory; Sullins RA listing shows 2.50 mm, straight part not confirmed). Cut a 1x3 from a 1x36/40 strip with flush cutters.

Case consideration: the plastic sits on the face you insert from. If the plastic is on the case-floor side, the long mating pins stick toward the floor (plastic 2.5 mm plus 5.84 mm pins about 8.3 mm below that face) and the tails come out 2.4 to 3.8 mm on the other face. For a header that stays flush on the floor face you want a short-pin, low profile type, or insert from the top and cut the tails flush. I could not verify a specific short-pin 1x3 part; decide the orientation first.

Mating pigtail: 3-pole 2.54 mm Dupont female housing with 22 to 26 AWG wires matches this header. Addressable 5 V strips often come with a 3-pin JST-SM pigtail (from memory, unverified); a JST-PH pigtail does not mate with 2.54 mm pins. Not checked: specific part numbers.

## Things to verify when parts arrive

1. Measure the nice!nano v2 underside component height and pin hole size; compare to 2.413 mm socket height and decide pin stick-out.
2. Pins (0.508 mm) enter the 315-43-112-41-003000 socket without force; sockets seat in the 1.0 mm holes.
3. PTS636: lead thickness and spacing (6.4 vs 6.5 mm) in the 1.0 mm holes using the fit-test plate; actuator height vs case roof.
4. JST S2B-PH-K-S: side entry (mating opening faces +y), plug and wire clearance in the case; battery plug family and polarity (multimeter).
5. RGB LED: flange diameter, lead pitch, flat edge side, pin order; test colours.
6. Resistor body diameter vs the 2.0 mm silkscreen circle; the 5.08 mm PTC body (7.4 x 3.1 x 11.7+ mm) vs footprint and 8 mm roof.
7. PJ-320A: 4 terminals, positioning holes and terminal positions match the XKB drawing; plug seats fully.
8. SK6812MINI-E: pin 1 marking and cutout fit (3.2 x 2.8 body in 3.6 x 3.1 window), MSL bake.
9. Header: plastic height and pin lengths against case floor.

## Unanswered questions for the user

1. Is a soldered male pin on the nice!nano acceptable (round 0.508 mm Mill-Max pins instead of standard square headers)? Does the module's underside clearance measure under about 2.4 mm to 3 mm?
2. Which 3 mm RGB LED part (and lead pitch) do you want to try? Willing to accept leads bent from about 1.27 mm to 1.7 mm, or change the footprint pitch after measuring?
3. Is a 7.4 x 3.1 x 12 mm PTC acceptable (lay it flat, or move/resize the footprint and roof)? Will underglow run at full white on the slave half (decides 0.2 vs 0.25 A hold)?
4. Do you want the 4.3 mm or 5.0 mm reset switch, and what is the case roof height above the reset position?
5. Which face does the underglow header plastic go on, and what pigtail does the strip use?
6. Which of the LCSC PJ-320A variants do you prefer (single-source, XKB), and is shipping from LCSC acceptable?
7. Preferred supplier mix: LCSC (cheap, slow) vs Digi-Key / Mouser (fast, more expensive)? Hobby-quantity prices were not checked.
