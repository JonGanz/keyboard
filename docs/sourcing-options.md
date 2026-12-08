# Sourcing options (research, 2026-12-08)

Research only: nothing bought, no accounts, no carts. Items are numbered as in `docs/shopping-list.md` (itemized list). Buyer assumed in the US. Quantities are for 2 boards (1 left, 1 right) plus spares.

How to read: "seen" = on a page I fetched on 2026-12-08. "Not checked" = not seen. "From memory" = not verified. Retail sites (Digi-Key, Mouser, LCSC, JLCPCB prices) mostly refused automated fetches, so most prices are "not checked". Datasheets I could read are cited with URLs.

Known corrections to the brief: the SK6812MINI-E body is 3.2 x 2.8 x 1.78 mm (OPSCO datasheet rev 04), not 3.5 x 3.5 mm; our 3.6 x 3.1 mm cutout is consistent with 3.2 x 2.8.

**Links (added 2026-12-08):** each item section has a "Links" list; the "Order links" table at the end repeats the direct links of the recommended picks. Two kinds of link:
- **Direct** = product page URL copied from a web search result in this session. All are marked "from search result": I did not open any of them (retail sites refuse automated fetches), so the page content was not read here. Regional storefronts (digikey.co.uk, .ca, .com.mx, mouser.co.uk, ...) are used as found; the same part is on the US site.
- **Search** = deterministic distributor search URL built from the MPN (Digi-Key, Mouser, LCSC). It may show several variants or nothing: check the exact MPN in the result.
- Stock, price, lead time and MOQ change daily and differ per region: check them on the page before ordering. Figures quoted from search snippets are in the item text, not verified.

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

Links:
- A, 315-43-112-41-003000: direct: none found (a search snippet showed Mouser listings in stock, about USD 2.81 at qty 1 on mouser.co.il; unconfirmed). Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=315-43-112-41-003000), [Mouser](https://www.mouser.com/c/?q=315-43-112-41-003000).
- B, 315-43-112-41-001000: direct: none found (search snippet: Mouser PN 575-3154311241001000, listed in stock on a Mouser regional page). Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=315-43-112-41-001000), [Mouser](https://www.mouser.com/c/?q=315-43-112-41-001000).
- C, 315-93-164-41-003000: direct: none. Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=315-93-164-41-003000), [Mouser](https://www.mouser.com/c/?q=315-93-164-41-003000).
- Pins, 3320-0-00-15-00-00-03-0: direct: [Mouser UK](https://www.mouser.co.uk/ProductDetail/575-3320000150000030) (from search result; snippet: bulk, pack quantity 1000), [Digi-Key CA](https://www.digikey.ca/en/products/detail/mill-max-manufacturing-corp/3320-0-00-15-00-00-03-0/4147392) (from search result; Digi-Key PN ED1134-ND per snippet; stock differs by region, one regional page showed none). Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=3320-0-00-15-00-00-03-0), [Mouser](https://www.mouser.com/c/?q=3320-0-00-15-00-00-03-0).
- Note: a sibling 315-43-112-41-004000 exists (LCSC C3320252, shown with 0 stock in a snippet); not evaluated.

## 7. Reset switch (PTS636, THT)

Footprint: pads at x = +-3.25 (6.5 mm pitch), drill 1.0, pad 1.8, silkscreen body 6.0 x 3.5 (`reset_switch_tht_top.js`).

C&K datasheet (copy seen, revision dated 7 Oct 2020): https://static.chipdip.ru/lib/287/DOC011287439.pdf. Newer revision dated 03/14/25 exists at ckswitches.com but returned "access denied". Body 6.0 +-0.2 x 3.5 +-0.2 mm, THT heights 4.3 and 5.0 mm (2.5 mm is SMT only). Digi-Key lists "actuator height off PCB 4.30 mm" for the 43 parts, so the height is measured from the PCB.

| Option | MPN | Force / travel / life | Height | Source |
|---|---|---|---|---|
| A (recommended) | PTS636 SL43 LFS (Digi-Key CKN12301-ND) | 130 gf, 0.25 mm, 50,000 | 4.3 mm | Digi-Key, Mouser (611-PTS636SL43LFS), LCSC |
| B | PTS636 SM43 LFS (LCSC C2689636, the ceoloide footprint datasheet) | 180 gf, 0.30 mm, 50,000 | 4.3 mm | LCSC |
| C | PTS636 SM50 LFS or SL50 LFS | 180 / 130 gf | 5.0 mm (more actuator stick-out for a roof pin hole) | listed in the datasheet; stock not checked |
| D | PTS636 SP43 LFS (Digi-Key CKN12304-ND) | 320 gf, 0.30 mm, 20,000 | 4.3 mm | seen digikey.co.uk: GBP 0.13 at qty 1, 7,944 in stock, 12 week lead time |

Links:
- A, PTS636 SL43 LFS: direct: [Digi-Key UK](https://www.digikey.co.uk/en/products/detail/c-k/PTS636SL43-LFS/10071714), [Digi-Key CA (alias GSPTS003901)](https://www.digikey.ca/en/products/detail/c-k/GSPTS003901/10071714), [Mouser UK](https://www.mouser.co.uk/ProductDetail/611-PTS636SL43LFS) (all from search result; snippet: Mouser pack qty 1000, reel fee GBP 3.50); C&K datasheet [ckswitches.com](https://www.ckswitches.com/media/2779/pts636.pdf) (from search result; doc says this site refused earlier). Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=PTS636%20SL43%20LFS), [Mouser](https://www.mouser.com/c/?q=PTS636%20SL43%20LFS), [LCSC](https://www.lcsc.com/search?q=PTS636%20SL43%20LFS).
- B, PTS636 SM43 LFS: direct: [LCSC C2689636](https://www.lcsc.com/product-detail/C2689636.html) (from search result; snippet: through hole, 180 gf; JLCPCB lists it as extended part). Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=PTS636%20SM43%20LFS), [Mouser](https://www.mouser.com/c/?q=PTS636%20SM43%20LFS), [LCSC](https://www.lcsc.com/search?q=C2689636). Do not buy the SMT variants (e.g. SL43 SMTR LFS) by mistake: different MPN and LCSC numbers.
- C, PTS636 SM50 LFS / SL50 LFS: direct: none. Search: [Digi-Key SM50](https://www.digikey.com/en/products/result?keywords=PTS636%20SM50%20LFS), [Mouser SM50](https://www.mouser.com/c/?q=PTS636%20SM50%20LFS), [Digi-Key SL50](https://www.digikey.com/en/products/result?keywords=PTS636%20SL50%20LFS), [Mouser SL50](https://www.mouser.com/c/?q=PTS636%20SL50%20LFS).
- D, PTS636 SP43 LFS: direct: none (the earlier digikey.co.uk page is not re-found in this session's results). Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=PTS636%20SP43%20LFS), [Mouser](https://www.mouser.com/c/?q=PTS636%20SP43%20LFS), [LCSC](https://www.lcsc.com/search?q=PTS636%20SP43%20LFS).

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

Links:
- A, S2B-PH-K-S(LF)(SN): direct: [LCSC C173752](https://www.lcsc.com/product-detail/C173752.html), [JLCPCB C173752](https://jlcpcb.com/partdetail/C173752), [Digi-Key UK (S2B-PH-K-S, DK PN 455-1719-ND per snippet; lead time 16 weeks and one regional page showed no stock)](https://www.digikey.co.uk/en/products/detail/jst-sales-america-inc/S2B-PH-K-S/926626) (all from search result). Mouser PN 306-S2BPHKSLFSNPP appeared only on an aggregator (findchips), no Mouser page seen. Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=S2B-PH-K-S%28LF%29%28SN%29), [Mouser](https://www.mouser.com/c/?q=S2B-PH-K-S%28LF%29%28SN%29), [LCSC](https://www.lcsc.com/search?q=C173752).
- Caution: LCSC C265016 (S2B-PH-K(LF)(SN), no "-S") also appeared; do not mix it up with C173752 until the difference is checked (not checked).
- B, S2B-PH-KL: direct: none. Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=S2B-PH-KL), [Mouser](https://www.mouser.com/c/?q=S2B-PH-KL).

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

Links: no distributor MPN is recommended for this item, so no search links added. Candidates: [Arcade Express 3 mm RGB CC](https://www.arcadexpress.com/en/electronics-power-supplies/874-3mm-rgb-led-diode-3mm-common-cathode.html) (URL already in the table above, from the earlier session, not re-seen); RS PRO 0588791 datasheet [docs.rs-online.com](https://docs.rs-online.com/37ae/A700000013964624.pdf) (from the earlier session, not re-seen). No direct product links found for the RS PRO part or SparkFun COM-00105/09264.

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

Links:
- A, MFR25SFTF52-470R / -100R / -220R: direct: none for these exact MPNs. A search this session did not re-find the digikey.hk 220R page cited above; the only Digi-Key Yageo page seen is the sibling value [MFR25SFTF52-2K2](https://www.digikey.com/en/products/detail/yageo/MFR25SFTF52-2K2/9144509) (from search result), which shows the series exists at Digi-Key. Also seen: [element14 AU MFR25SFTE52-220R](https://au.element14.com/yageo/mfr25sfte52-220r/resistor-220r-1-0-25w-200v-axial/dp/4667208) (from search result; TE52 is a different packaging code than TF52). Search 470R: [Digi-Key](https://www.digikey.com/en/products/result?keywords=MFR25SFTF52-470R), [Mouser](https://www.mouser.com/c/?q=MFR25SFTF52-470R). Search 100R: [Digi-Key](https://www.digikey.com/en/products/result?keywords=MFR25SFTF52-100R), [Mouser](https://www.mouser.com/c/?q=MFR25SFTF52-100R). 220R: see item 19.
- B, MFR-25FRF52-xxxxR: direct (220R only): [Mouser UK MFR-25FRF52-220R](https://www.mouser.co.uk/ProductDetail/603-MFR-25FRF52-220R) (from search result). Search 470R: [Digi-Key](https://www.digikey.com/en/products/result?keywords=MFR-25FRF52-470R), [Mouser](https://www.mouser.com/c/?q=MFR-25FRF52-470R). Search 100R: [Digi-Key](https://www.digikey.com/en/products/result?keywords=MFR-25FRF52-100R), [Mouser](https://www.mouser.com/c/?q=MFR-25FRF52-100R).
- C, Vishay MRS25: direct: none. Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=MRS25), [Mouser](https://www.mouser.com/c/?q=MRS25).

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

Links (all direct links from search result; LCSC stock and price vary by snapshot, check the page):
- A, XKB PJ-320A: direct: [LCSC C2884926](https://www.lcsc.com/product-detail/C2884926.html). Search: [LCSC](https://www.lcsc.com/search?q=C2884926), [Digi-Key](https://www.digikey.com/en/products/result?keywords=PJ-320A), [Mouser](https://www.mouser.com/c/?q=PJ-320A).
- B, SHOU HAN PJ-320A-4P: direct: [LCSC C18185602](https://www.lcsc.com/product-detail/C18185602.html) (snippet: MOQ 10, LCSC-hosted datasheet exists, not read). Search: [LCSC](https://www.lcsc.com/search?q=C18185602).
- C, CAX PJ-320A-4P: direct: [LCSC C50176629](https://www.lcsc.com/product-detail/C50176629.html). kinghelm KH-PJ-320A-Z (C3038674) and Hong Cheng HC-PJ-320A (C7501806): direct none; search: [C3038674](https://www.lcsc.com/search?q=C3038674), [C7501806](https://www.lcsc.com/search?q=C7501806). Another LCSC PJ-320A seen: HanElectricity C22459514 (not evaluated).
- D, Tayda PJ-320A: no link (page refused fetch, not searched).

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

Links:
- A, Bourns MF-R025: direct: [Digi-Key UK](https://www.digikey.co.uk/en/products/detail/bourns-inc/MF-R025/259962), [Digi-Key CA](https://www.digikey.ca/en/products/detail/bourns-inc/MF-R025/259962) (from search result; snippet: MF-R025-ND, 7.40 x 3.10 mm disc, lead spacing 5.10 mm, bulk). Variants MF-R025-2 (tape, [Digi-Key UK](https://www.digikey.co.uk/en/products/detail/bourns-inc/MF-R025-2/2561644)) and MF-R025-AP (not normally stocked) also exist; check the exact MPN. Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=MF-R025), [Mouser](https://www.mouser.com/c/?q=MF-R025) (Mouser PN 652-MFR025 seen on an aggregator only).
- B, Bourns MF-R020: direct: [Digi-Key US](https://www.digikey.com/en/products/detail/bourns-inc/MF-R020/259961) (from search result). Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=MF-R020), [Mouser](https://www.mouser.com/c/?q=MF-R020).
- C, Littelfuse RXEF020: direct: [LCSC C413561](https://www.lcsc.com/product-image/C413561.html) (image page, from search result), [Digi-Key MX, RXEF020-2](https://www.digikey.com.mx/en/products/detail/littelfuse-inc/RXEF020-2/5015936) (from search result; this is the -2 variant, not RXEF020). A search snippet said the Digi-Key RXEF020 page showed out of stock / backorder. Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=RXEF020), [Mouser](https://www.mouser.com/c/?q=RXEF020), [LCSC](https://www.lcsc.com/search?q=C413561).

## 19. Series resistor, 220 ohm

Same footprint rules as item 14 (serial resistor uses `body_size [2.6, 2.6]`, so even the standard 2.4 +-0.2 mm body fits).

| Option | MPN | Source |
|---|---|---|
| A (recommended) | Yageo MFR25SFTF52-220R (0.25 W, 1 percent, axial, metal film; seen on digikey.hk listing, price not read) | Digi-Key |
| B | Yageo MFR-25FRF52-220R (seen on Mouser listing; 100 ppm, 250 V) or MFR-25FTE52-220R (LCSC C172985, RS) | Mouser / LCSC |
| C | Same assortment as item 14 (220 R is in the shopping-list assortment) | any |

Links:
- A, MFR25SFTF52-220R: direct: none; this session's search found no Digi-Key page for this exact MPN (only the SFRF52 / SFTE52 220R siblings on aggregators and the TF52 2K2 page, see item 14). Check the Digi-Key search result for the exact MPN before relying on it. Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=MFR25SFTF52-220R), [Mouser](https://www.mouser.com/c/?q=MFR25SFTF52-220R). Seen: [element14 AU MFR25SFTE52-220R](https://au.element14.com/yageo/mfr25sfte52-220r/resistor-220r-1-0-25w-200v-axial/dp/4667208) (from search result; different packaging code).
- B, MFR-25FRF52-220R: direct: [Mouser UK](https://www.mouser.co.uk/ProductDetail/603-MFR-25FRF52-220R) (from search result). MFR-25FTE52-220R: direct: [LCSC C172985](https://www.lcsc.com/product-image/C172985.html) (image page, from search result). Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=MFR-25FRF52-220R), [Mouser](https://www.mouser.com/c/?q=MFR-25FRF52-220R), [LCSC](https://www.lcsc.com/search?q=C172985).

## 22. Underglow LED (SK6812MINI-E)

OPSCO datasheet rev 04 (seen, https://akizukidenshi.com/goodsaffix/sk6812mini-e.pdf): body 3.2 x 2.8 x 1.78 mm, overall width with leads 5.88 mm (each lead 1.34 mm long), lens 0.84 mm, VDD 3.7 to 5.5 V (5.2 V typical), logic high 0.7 x VDD, static IDD 1 mA, "12 mA" current version, pins: 1 VDD, 2 DOUT, 3 GND, 4 DIN, MSL level 5a (24 h floor life after opening, bake before hand soldering if the bag was open). Recommended pad drawing on page 4. Matches our footprint header (VCC, data out, GND, data in).

| Option | MPN | Source | Seen |
|---|---|---|---|
| A (recommended for hobby qty) | Adafruit 4960 "NeoPixel Reverse Mount RGB LEDs, 10 pack of SK6812-E" | https://www.adafruit.com/products/4960 | USD 2.95 (1-9), 2.66 (10-99), in stock; 3.1 x 2.7 x 1.7 mm excl. pads, cutout required, 5 V, 12 mA constant current; Adafruit datasheet https://cdn-shop.adafruit.com/product-files/4960/4960_SK6812MINI-E_REV02_EN.pdf (not read) |
| B | OPSCO SK6812MINI-E | LCSC C5149201 | price shown in search about USD 0.086 for 5+ and stock about 181k (search snippet, not read on the page) |
| C | Tayda "SK6812 MINI-E" | taydaelectronics.com | search snippet: USD 0.10 each, 210 available (page refused) |
| D | AliExpress listings | not checked | counterfeit risk, no way to verify |

Warnings: LCSC also lists OPSCO SK6812MINI-EA (C5378731) and SK6812MINI-HS (C2922787), which are different parts; JLCPCB C9900001298 is an assembly-service part, not the OPSCO original. Pin numbering differs between older SK6812 mini datasheets (the Shenzhen 3535 mini sheet has DIN on pin 1). "SK6812 MINI" without -E is the 3.5 x 3.5 mm 3535 top-emitter, which is NOT this part. Keep the original bag until soldering; 3.3 V data from a nice!nano is below the 0.7 x VDD threshold (3.5 V at 5 V), which is why underglow is wired Pro Micro only (decision 30).

Links:
- A, Adafruit 4960: direct: [Adafruit](https://www.adafruit.com/products/4960) (from search result; fetched in the earlier session per the table above), [Digi-Key ZA, Adafruit 4960](https://www.digikey.co.za/en/products/detail/adafruit-industries-llc/4960/14302512) (from search result; snippet: 24 week lead time). Snippets from other retailers (Little Bird, The Pi Hut) said out of stock; check Adafruit stock. Search: [Adafruit product 4960](https://www.adafruit.com/product/4960) (the product URL itself), [Digi-Key](https://www.digikey.com/en/products/result?keywords=4960), [Mouser](https://www.mouser.com/c/?q=Adafruit%204960).
- B, OPSCO SK6812MINI-E: direct: [LCSC C5149201](https://www.lcsc.com/product-detail/C5149201.html?s_z=t_HRE), [JLCPCB C5149201](https://jlcpcb.com/partdetail/OPSCOOptoelectronics-SK6812MINIE/C5149201) (from search result; JLCPCB lists it as extended part). Search: [LCSC](https://www.lcsc.com/search?q=C5149201), [Digi-Key](https://www.digikey.com/en/products/result?keywords=SK6812MINI-E), [Mouser](https://www.mouser.com/c/?q=SK6812MINI-E).
- C, Tayda SK6812 MINI-E: no link (page refused fetch). D, AliExpress: no link (not checked).

Quantity: 12 needed, 14 ordered; Adafruit: 2 packs (20 LEDs, USD 5.90 seen).

## 23. Underglow strip header (1x3, 2.54 mm)

Footprint: plain vertical pins, drill 1.0 mm, pad 1.7, pin 1 north, plated holes both faces (`pin_header_1x3.js`).

Standard break-away strips (verified values are from distributor listings, not read from a full datasheet):

| Option | MPN | Mating length | Tail | Overall | Notes |
|---|---|---|---|---|---|
| A | Amphenol FCI 68000-236HLF (1x36, break away) | 5.84 mm | 2.41 mm post (listings) | 10.80 mm contact | Digi-Key/Heilind listings |
| B | Sullins PRPC040SAAN-RC (1x40) | 5.842 mm mating | tail not confirmed | height 8.74 mm (datasheets.com/Lion Circuits) | right-angle sibling PRPC040SGAN-M71RC lists 3.05 mm post and 2.50 mm insulation height; do not assume for the straight part |
| C | FCI 68002-236HLF | 5.84 mm | 3.81 mm post | 12.19 mm contact | longer tail |

Links:
- A, 68000-236HLF: direct: [Digi-Key (azcus.digikey.com)](https://azcus.digikey.com/en/products/detail/amphenol-cs-fci/68000-236HLF/2023290) (from search result; DK PN 609-3465-ND per snippet; snippets showed 0 stock / backorder on some regional pages and 7 week lead time, so check). Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=68000-236HLF), [Mouser](https://www.mouser.com/c/?q=68000-236HLF).
- B, PRPC040SAAN-RC: direct: [Future Electronics](https://www.futureelectronics.com/p/interconnect--connectors-pcb--header-plug-board-mount/prpc040saan-rc-sullins-2018156) (from search result; snippet: MOQ 1,000, 8 week lead time), [LCSC datasheet C3332743](https://lcsc.com/datasheet/lcsc_datasheet_2410010103_Sullins-Connector-Solutions-PRPC040SAAN-RC_C3332743.pdf) (from search result, not read). Snippet: Digi-Key PRPC040SAAN-RC out of stock / backorder on one regional page; the Digi-Key page seen for PREC040SAAN-RC is a different part. Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=PRPC040SAAN-RC), [Mouser](https://www.mouser.com/c/?q=PRPC040SAAN-RC), [LCSC](https://www.lcsc.com/search?q=C3332743).
- C, 68002-236HLF: direct: none. Search: [Digi-Key](https://www.digikey.com/en/products/result?keywords=68002-236HLF), [Mouser](https://www.mouser.com/c/?q=68002-236HLF).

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

## Order links

Direct links only (all "from search result", pages not read; check stock and price on the page). Items with no direct link: use the search links in the item section.

| Item | Part | MPN | Links |
|---|---|---|---|
| 5 | Socket 1x12 | 315-43-112-41-003000 | no direct link found; [Digi-Key search](https://www.digikey.com/en/products/result?keywords=315-43-112-41-003000), [Mouser search](https://www.mouser.com/c/?q=315-43-112-41-003000) |
| 5 | Loose pin | 3320-0-00-15-00-00-03-0 | [Mouser UK](https://www.mouser.co.uk/ProductDetail/575-3320000150000030), [Digi-Key CA](https://www.digikey.ca/en/products/detail/mill-max-manufacturing-corp/3320-0-00-15-00-00-03-0/4147392) |
| 7 | Reset switch | PTS636 SL43 LFS | [Digi-Key UK](https://www.digikey.co.uk/en/products/detail/c-k/PTS636SL43-LFS/10071714), [Mouser UK](https://www.mouser.co.uk/ProductDetail/611-PTS636SL43LFS) |
| 11 | JST-PH side entry | S2B-PH-K-S(LF)(SN) | [LCSC C173752](https://www.lcsc.com/product-detail/C173752.html), [Digi-Key UK](https://www.digikey.co.uk/en/products/detail/jst-sales-america-inc/S2B-PH-K-S/926626) |
| 13 | RGB LED | none recommended | n/a |
| 14 | LED resistors | MFR25SFTF52-470R / -100R | no direct link found; [Digi-Key sibling 2K2 page](https://www.digikey.com/en/products/detail/yageo/MFR25SFTF52-2K2/9144509); search: [470R](https://www.digikey.com/en/products/result?keywords=MFR25SFTF52-470R), [100R](https://www.digikey.com/en/products/result?keywords=MFR25SFTF52-100R) |
| 16 | TRRS jack | PJ-320A (XKB) | [LCSC C2884926](https://www.lcsc.com/product-detail/C2884926.html) |
| 18 | PTC | MF-R025 (or MF-R020) | [MF-R025 Digi-Key UK](https://www.digikey.co.uk/en/products/detail/bourns-inc/MF-R025/259962), [MF-R020 Digi-Key](https://www.digikey.com/en/products/detail/bourns-inc/MF-R020/259961) |
| 19 | Series resistor | MFR25SFTF52-220R | no direct link found; [Digi-Key search](https://www.digikey.com/en/products/result?keywords=MFR25SFTF52-220R); alt MFR-25FRF52-220R: [Mouser UK](https://www.mouser.co.uk/ProductDetail/603-MFR-25FRF52-220R) |
| 22 | Underglow LED | Adafruit 4960 | [Adafruit](https://www.adafruit.com/products/4960), [LCSC C5149201 (cheap source)](https://www.lcsc.com/product-detail/C5149201.html?s_z=t_HRE) |
| 23 | 1x3 header | 68000-236HLF (or PRPC040SAAN-RC) | [Digi-Key 68000-236HLF](https://azcus.digikey.com/en/products/detail/amphenol-cs-fci/68000-236HLF/2023290), [Future PRPC040SAAN-RC](https://www.futureelectronics.com/p/interconnect--connectors-pcb--header-plug-board-mount/prpc040saan-rc-sullins-2018156) |

## Unanswered questions for the user

1. Is a soldered male pin on the nice!nano acceptable (round 0.508 mm Mill-Max pins instead of standard square headers)? Does the module's underside clearance measure under about 2.4 mm to 3 mm?
2. Which 3 mm RGB LED part (and lead pitch) do you want to try? Willing to accept leads bent from about 1.27 mm to 1.7 mm, or change the footprint pitch after measuring?
3. Is a 7.4 x 3.1 x 12 mm PTC acceptable (lay it flat, or move/resize the footprint and roof)? Will underglow run at full white on the slave half (decides 0.2 vs 0.25 A hold)?
4. Do you want the 4.3 mm or 5.0 mm reset switch, and what is the case roof height above the reset position?
5. Which face does the underglow header plastic go on, and what pigtail does the strip use?
6. Which of the LCSC PJ-320A variants do you prefer (single-source, XKB), and is shipping from LCSC acceptable?
7. Preferred supplier mix: LCSC (cheap, slow) vs Digi-Key / Mouser (fast, more expensive)? Hobby-quantity prices were not checked.
