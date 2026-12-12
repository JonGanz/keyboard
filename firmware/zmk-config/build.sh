#!/usr/bin/env bash
# Local ZMK build in Docker (same container and west flow as the GitHub workflow). Needs ~8 GB free for the west workspace.
# Usage: firmware/zmk-config/build.sh ["jong_left;jong_right;jong_left jong_led_left;settings_reset"]
#   default: jong_left;jong_right (Studio is not enabled here: add WESTARGS="-S studio-rpc-usb-uart" EXTRA="-DCONFIG_ZMK_STUDIO=y")
# Output: build/zmk/<shield>.uf2 (spaces in a shield list become _). Workspace: build/zmk/ws (kept between runs).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${ZMK_WORK:-$HERE/../../build/zmk}
mkdir -p "$OUT/ws/zmk-config" && OUT=$(cd "$OUT" && pwd)
cp -r "$HERE"/. "$OUT/ws/zmk-config/"
export SHIELDS=${1:-"jong_left;jong_right"}
docker run --rm -e SHIELDS -e EXTRA -e WESTARGS -v "$OUT":/work -w /work/ws/zmk-config zmkfirmware/zmk-build-arm:stable bash -c '
  set -euxo pipefail
  [ -d .west ] || west init -l config
  west update
  west zephyr-export
  IFS=";" read -ra L <<< "$SHIELDS"
  for sh in "${L[@]}"; do
    n=${sh// /_}
    west build -s zmk/app -d build/$n -b nice_nano_v2 ${WESTARGS:-} -- -DSHIELD="$sh" ${EXTRA:-} \
      -DZMK_CONFIG=/work/ws/zmk-config/config -DBOARD_ROOT=/work/ws/zmk-config
    cp build/$n/zephyr/zmk.uf2 /work/$n.uf2
  done
'
ls -la "$OUT"/*.uf2
