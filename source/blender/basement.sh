#!/bin/sh
# the basement, start to finish: sh blender/basement.sh [samples]
cd "$(dirname "$0")/.."
run() { blender -b --disable-autoexec -P blender/basement2.py -- "$@" 2>&1 | grep -E "DONE|Error|line "; }
run "$PWD/shots/basement.png" 2880 ${1:-192}
for k in 0 1 2; do run "$PWD/shots/basement_g$k.png" 1440 40 $k; done
DEPTH=1 run "$PWD/shots/basement_depth.png" 1440 16
blender -b --disable-autoexec -P blender/basement_post.py 2>&1 | grep -E "POSTED|Error|line "
