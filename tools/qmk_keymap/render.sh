#!/usr/bin/env bash
# Regenerate docs/keymap/ (keymap.yaml, keymap-drawer input, SVG + PNG per layer) from the user's QMK keymap.
# Usage: tools/qmk_keymap/render.sh QMK_KEYBOARD_DIR [OUT_DIR]
#   QMK_KEYBOARD_DIR: keyboards/handwired/dowhiletrue from https://github.com/JonGanz/qmk_firmware (branch keyboard/jong)
#   OUT_DIR: default docs/keymap
# Needs: .venv with pyyaml + keymap-drawer (pip install keymap-drawer), build/main/points/points.yaml
#   (npx ergogen ergogen -o build/main -d --clean), headless Chromium for PNGs.
set -euo pipefail
TOOLS=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$TOOLS/../.." && pwd)
SRC=${1:?QMK keyboard dir required}
OUT=$(mkdir -p "${2:-$REPO/docs/keymap}" && cd "${2:-$REPO/docs/keymap}" && pwd)
POINTS=$REPO/build/main/points/points.yaml
VENV=${VENV:-$REPO/.venv}
CHROME=$(ls -d ~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell | sort -V | tail -1)
IMG=$OUT/img
mkdir -p "$IMG"

"$VENV/bin/python" -I "$TOOLS/build_keymap.py" "$SRC/keymaps/default/keymap.c" "$POINTS" "$OUT"

draw() {  # draw NAME [layers...]
  local name=$1; shift
  local sel=()
  [ $# -gt 0 ] && sel=(-s "$@")
  # keymap-drawer.yaml points to drawer/info.json relative to OUT
  (cd "$OUT" && "$VENV/bin/keymap" -c "$TOOLS/drawer-config.yaml" draw drawer/keymap-drawer.yaml "${sel[@]}" -o "$IMG/$name.svg")
  # PNG size from the SVG viewBox, 2x scale
  read -r w h < <(sed -n 's/.*viewBox="0 0 \([0-9.]*\) \([0-9.]*\)".*/\1 \2/p' "$IMG/$name.svg" | head -1)
  "$CHROME" --headless --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --default-background-color=FFFFFFFF \
    --window-size="${w%.*},${h%.*}" --screenshot="$IMG/$name.png" "file://$IMG/$name.svg" >/dev/null 2>&1
  echo "$IMG/$name.png"
}

draw overview BASE RAISE LOWER GAME
for l in BASE RAISE LOWER GAME; do draw "layer-${l,,}" "$l"; done
draw keynames "KEY NAMES"
