# Research summary (Dec 2026)

## Ergogen

- Version: npm `ergogen` 4.3.0 (2026-12-02). No v5. Docs: https://docs.ergogen.xyz. Guide: https://flatfootfox.com/ergogen-introduction/
- Config sections: `units`, `points`, `outlines`, `pcbs`, `cases`.
- Units: `U`=19.05, `u`=19 (MX); `cx`=18, `cy`=17 (Choc).
- Exact placement: one zone (or column) per irregular key with `anchor: {shift: [x, y], rotate: r}`. Our layout fits normal zones (stagger per column) plus a thumb zone with per-key rotation.
- SVG y is down, Ergogen y is up. `layout/keys_left.csv` is already converted.
- Split: `mirror` on the zones generates the right half.
- PCB output: unrouted `.kicad_pcb` only (no schematic). Route manually in KiCad, or use Freerouting.
- Footprints: `ceoloide/ergogen-footprints` (git submodule). Needs KiCad 8 template and `meta.engine: 4.1.0`+. Has MX/Choc hotswap, nice!nano, SuperMini nRF52840, JST-PH battery, power/reset switches, nice!view, EC11, mounting holes. No XIAO BLE footprint.
- Reversible single PCB (both halves from one design) supported by ceoloide footprints.
- Case output: `.jscad` extrusions only (basic). Better: export DXF outlines, build case in CadQuery/OpenSCAD/FreeCAD/Fusion.

## ZMK

- Latest release v0.3.0 (2025-08), Zephyr 4.1. Hardware model v2 board names: `nice_nano//zmk`, `xiao_ble//zmk`.
- Custom shield lives in a zmk-config repo (from `unified-zmk-config-template`) under `boards/shields/<name>/`: `Kconfig.shield`, `Kconfig.defconfig`, `<name>.dtsi`, `_left/_right.overlay`, `.keymap`, `.zmk.yml`.
- Kscan: GPIO matrix (`col2row` + diodes) or direct GPIO.
- Physical layout node (x, y, rot per key) is required for ZMK Studio (runtime remap). Generate from the CSV.
- GitHub Actions builds `.uf2` per half.
- Split: left = central by default. Optional dongle makes both halves peripherals (better battery).
- Displays (nice!view) still "proof of concept" in docs.

## Pin budget for 31 keys/half

| Option | GPIO needed | Fits |
|---|---|---|
| Direct wiring | 31 | nothing common |
| Matrix 5×7 | 12 | nice!nano (~18–20 GPIO), SuperMini clone; XIAO BLE (11) only with underside pads |
| Matrix 4×8 | 12 | same |

Matrix needs 1 diode/key (1N4148W SOD-123).

## Hardware

- MX: standard height, widest switch/keycap choice. Matches current board.
- Choc v1: low profile, 18×17 spacing (would change layout). Choc v2: 18×18, MX keycaps.
- Battery: LiPo 301230 (110 mAh) to 502030 (250 mAh), JST-PH 2.0; check polarity.
- Power: slide switch on battery +. Reset: tact switch.
- Fab: JLCPCB/PCBWay. Hotswap sockets and diodes can be PCBA'd; controller hand-soldered.

## Case (unverified, community knowledge; check before relying)

- Sound: wall thickness, cavity and mounting matter more than material. Suggested: 2.5 mm walls, high infill at plate, PETG/ASA, 1–2 mm foam under PCB (relief for sockets), many PCB standoffs, silicone feet. Choc plate ~1.2–1.5 mm at cutouts.
- Deployable tenting options: magnets + printed wedges/legs; 1/4"-20 heat-set insert + mini tripod; splitkb tenting puck; flip-out printed legs (PETG); screw-in legs (small angles only).
- OpenSCAD: `import()` Ergogen DXF, `offset`, `linear_extrude`; BOSL2 for rounding, screw holes, insert bosses. Limits: fillets on arbitrary outlines, no STEP export. Use the Manifold backend for speed. Alternatives: build123d/CadQuery (true fillets, STEP).

## Choc v1 vs v2 (partly unverified; check Kailh datasheets before ordering)

| | v1 PG1350 | v2 PG1353 |
|---|---|---|
| Stem | twin-prong, Choc caps only | MX-style cross, low-profile MX caps (XVX, SMOLO, DSA-LP) |
| Travel / pre-travel | ~3.0 / ~1.5 mm | 3.2 / 1.3 mm (silent 2.8) |
| Centre hole | 3.4 mm | 5.0 mm |
| Posts | side posts ±5.5 mm | one corner post, 1.6 mm |
| Hotswap socket | Kailh Choc CPG1350 | same |
| Plate | optional | needed |
| Range | wider, older | Red/Brown/Blue/silent + third-party |

Sources: https://blog.keeb.io/kailh-choc-v2-switch-comparison/, https://deskthority.net/wiki/Kailh_PG1353_series, https://showcase.beekeeb.com/choc-spaced-chocv2-keycaps/. Clicky v2 click-bar may need an extra hole (Deskthority). Clipping the v2 corner post: no community report found.

## Status LED (2026-12-07)

- `caksoylar/zmk-rgbled-widget` (main e6b4677, 2026-07-09): needs 3 GPIO LEDs (`led-red`/`led-green`/`led-blue` aliases, Zephyr `gpio-leds`); no addressable (WS2812/SK6812) support. PR #15 (WS2812) closed unmerged 2026-08-17.
- Forks: `phsb5321/zmk-rgbled-widget` (WS2812 on its own strip/pin, `CONFIG_RGBLED_WIDGET_WS2812`); `awkannan/zmk-smart-rgbled-widget` (reuses the underglow strip, stale since 2025-03). Neither saves pins reliably, so the 3-GPIO RGB LED stays (decision 4a, 16).
- nice!nano v2 on-board: orange charge LED (hardware), blue user LED (P0.15, not on the header). Both face the controller, hidden under the case top unless a window/light pipe is added.

## Underglow on other splits (2026-12-07, partly unverified)

| Board | Per half | Part | Face | Source |
|---|---|---|---|---|
| Corne v3 | 6 | WS2812B 5050 | back, shining down | foostan/crkbd `docs/corne-cherry/v3/buildguide_en.md` |
| Corne classic | 6 | SK6812MINI | back, shining down | daysgobye/crkbd `corne-classic/doc/buildguide_en.md` |
| Lily58L | 6 | WS2812 5050 | not stated | Keycapsss/Lily58L-Build-Guide |
| Sofle RGB | 6 "drop lights" (12 in BOM) | SK6812 mini | back, shining down | josefadamcik.github.io/SofleKeyboard/build_guide_rgb.html |
| Kyria rev3 | 6 (12 in kit) | WS2812B | back, shining down; chain head, JP2 bypass | docs.splitkb.com/product-guides/kyria/build-guides/revision-3 |
| Aurora series | 6 (Corne, from schematic snippet) | WS2812B | back, "distributed along the PCB" | docs.splitkb.com/product-guides/aurora-series/build-guide/rgb-underglow |

- Not verified: Iris rev 6/7, Corne v4, Ferris/Sweep (likely none), exact positions (PCB images not read).
- Convention: 6 per half, top-mount on the back face, on VCC (5 V assumed). None found using reverse-mount SK6812MINI-E for underglow.
- Diffusion: light through a translucent bottom plate/case or the gap under the board (splitkb FAQ); no diffusers found.

## Routing tools (2026-12-07)

- Freerouting v2.6.0 (github.com/freerouting/freerouting/releases/tag/v2.6.0), native CLI `freerouting-cli-2.6.0-linux-x64.tar.gz`, SHA256 `dafccebde17577c6752e755eaba40504a6b37df03842b57be8b1bc9d17132445` (matches the release checksums file). Installed in `~/.local/share/freerouting/cli/freerouting-cli`, run from `/tmp`.
- The v2.6.0 jar (SHA256 `a2929fe37767a71d119f52ac99a1615a9aa2b0538742fa514ddafd72a7785729`, also in that directory) needs Java 25 (class file 69); only Java 17 is installed, hence the native CLI.
- Flags: `-de in.dsn -do out.ses -mp passes` (also `-mt threads`, `-is sequential|prioritized`, `-dr rules`). About 45 s per pass on this board.
- KiCad: no DSN/SES in `kicad-cli`; the `pcbnew` Python module exists only in `/usr/bin/python3` (KiCad 9.0.8), not in the pyenv / `.venv` python. KiCad 9 stores net classes and design rules in `.kicad_pro`, not in the `.kicad_pcb`, so `tools/pcb_setup.py` writes it.
