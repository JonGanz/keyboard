# jong ZMK config (builds in Docker, 2026-12-12; not flashed or tested on hardware)

Split keyboard, reversible PCB, nice!nano v2 (nRF52840), left half = central. Standard zmk-config layout, built from this subfolder by `.github/workflows/zmk.yml` (stock ZMK workflow with `config_path` /
`build_matrix_path`; the repo-root `zephyr/module.yml` points `board_root` at this folder), or locally with `build.sh` (Docker).

## Layout

| Path | Content |
|---|---|
| `boards/shields/jong/` | shield: `jong_left` / `jong_right` (matrix, GPIO per half), optional `jong_encoder_*`, `jong_led_*` |
| `boards/shields/jong/jong-layout.dtsi`, `jong_left.overlay`, `jong_right.overlay` | GENERATED (physical layout, transform, matrix GPIO): `.venv/bin/python tools/gen_firmware.py` (from `layout/keys_left.csv`, `layout/pin_map.yaml`) |
| `config/jong.keymap` | keymap ported from `docs/keymap/keymap.yaml` (BASE, RAISE, LOWER, GAME) |
| `config/jong.conf`, `config/west.yml`, `build.yaml` | shared Kconfig, manifest (ZMK v0.3 = Zephyr 3.5, board `nice_nano_v2`; zmk-rgbled-widget pinned to its v0.3 tag), build matrix |

Matrix: 5 rows (ROW1 number row ... ROW4 bottom, ROW5 thumbs) x 7 columns (COL1..COL7), col2row, diode per key. Thumbs T1..T5
= ROW5 x COL3..COL7; the encoder push switch is T5. Right half: `col-offset = <7>`. Per-half GPIO lists follow
`docs/pin-map.md` (rows 5-12 of the controller swap west/east on the right half).

## Build

- GitHub Actions: `build.yaml` produces `jong_left`, `jong_right`, LED variants and `settings_reset`. Flash the `.uf2` by
  double-tap reset. First flash: `settings_reset` on both halves, then left and right firmware.
- Variants: LED shields `jong_left jong_led_left` / `jong_right jong_led_right`; encoder shields are in `build.yaml`
  (commented) and also need `#define JONG_ENCODER 1` in `config/jong.keymap`. LED and encoder share LED_R / LED_G: pick one.
- Local build: `firmware/zmk-config/build.sh "jong_left;jong_right"` -> `build/zmk/*.uf2` (Docker, ~8 GB of workspace). Built OK 2026-12-12: `jong_left` (with Studio), `jong_right`, both LED variants, `settings_reset`; the encoder variants are not built.
- Checks without west: `.venv/bin/python tools/check_firmware_pins.py` (GPIOs vs `layout/pin_map.yaml` and
  `docs/pin-map.md`, transform vs CSV, keymap row counts).
- Underglow (WS2812): not scaffolded. Decision 30/32: wired Pro Micro build only (5 V), never nice!nano (3.3 V). Pin D3
  (UNDERGLOW), 6 LEDs per half. An AVR Pro Micro cannot run ZMK, so a ZMK underglow build needs an RP2040-class Pro Micro
  board and its own overlay (led-strip on D3); that is open.

## TODOs

- Done (decision 33): thumb keys confirmed and set; numpad layer (index 4, toggle from left c1_home and right T3, keypad 1-9 centred on K, 0 on right T2); system layer (index 5).
- System layer = LOWER + RAISE held together (`zmk,conditional-layers`): `&bt BT_CLR`, `&bt BT_SEL 0-4`, `&out OUT_TOG` on the left number row, `&bootloader` / `&sys_reset` on Tab, Q (left) and `\`, P (right). Both act on the half whose key is pressed (locality = event-source), so flash or reset each half from its own key. The PCB reset button and double-tap reset also work. Unverified: written from memory of ZMK v0.3, not built.
- Mouse layer (decision 35, index 6): toggle on right T1; ESDF move, J / K / L = left / right / middle click, U / M scroll, encoder scrolls. `docs/keymap/img/proposal-mouse.png`. Unverified against ZMK v0.3 (pointing behaviors `&mmv`, `&msc`, `&mkp`, `zmk,behavior-sensor-rotate`).
- TODO(encoder-function): `&inc_dec_kp C_VOL_UP C_VOL_DN` is an assumption; right-half encoder events on the peripheral
  need checking in ZMK v0.3 (split sensor forwarding).
- Pin `zmk-rgbled-widget` to a commit; check its README for the current setup (`rgbled_adapter` shield vs `CONFIG_RGBLED_WIDGET`).
- QMK parity not ported: Caps Lock LED, Bootmagic lite, `SEND_STRING` single tap (ZMK `&kp` repeats while held).

## Assumptions

- ZMK `v0.3` (Zephyr 3.5, hardware model v1: board `nice_nano_v2`; `nice_nano//zmk` is the newer ZMK and does not exist here). It compiles; behaviour on hardware is untested.
- Physical layout: 100 = 1 u (19.05 mm), rotation clockwise in centi-degrees, right half = mirror of the left, gap 1 u
  (`--gap`); affects only ZMK Studio's picture.
- Raw `&gpioN M` references instead of `&pro_micro` labels (pin names in the comments match `docs/pin-map.md`).
- nice!nano P0.09 / P0.10 (COL5, COL6 on the left) are NFC pins: the board must configure them as GPIO (the nice!nano
  defconfig does, unverified here).
- Encoder: EC11, 20 detents (`triggers-per-rotation = 20`, `resolution = 4`), active low with pull-ups. Right half swaps a/b
  (plan polarity table).
- Studio only on the left half (central).
