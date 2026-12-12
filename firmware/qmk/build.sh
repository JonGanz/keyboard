#!/usr/bin/env bash
# Compile the QMK keyboards in this folder inside the official QMK CLI container (Docker).
# QMK userspace only adds keymaps, not keyboards, so the keyboard tree is copied into a qmk_firmware checkout first.
# Usage: firmware/qmk/build.sh [keyboard] [keymap]        default: jong_bringup default
# Output: build/qmk/out/<keyboard>_<keymap>.hex   (checkout cached in build/qmk/qmk_firmware)
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
KB=${1:-jong_bringup}; KM=${2:-default}
WORK=${QMK_WORK:-$HERE/../../build/qmk}
mkdir -p "$WORK/out"; WORK=$(cd "$WORK" && pwd)
docker run --rm -v "$WORK":/work -v "$HERE":/src:ro -w /work ghcr.io/qmk/qmk_cli bash -c "
  set -euo pipefail
  git config --global --add safe.directory '*'
  [ -d qmk_firmware ] || git clone --depth 1 --recurse-submodules --shallow-submodules https://github.com/qmk/qmk_firmware.git qmk_firmware
  cp -r /src/keyboards/. qmk_firmware/keyboards/
  qmk config user.qmk_home=/work/qmk_firmware >/dev/null
  qmk compile -kb $KB -km $KM -e BUILD_DIR=/work/out/build
  cp qmk_firmware/${KB}_${KM}.hex /work/out/ 2>/dev/null || cp /work/out/build/*.hex /work/out/
"
ls -la "$WORK"/out/*.hex
