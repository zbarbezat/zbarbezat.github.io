#!/bin/sh
# quick look: render at comparison size and set it under the photo (shots/m.png)
cd "$(dirname "$0")/.."
blender -b --disable-autoexec --python-exit-code 1 -P blender/basement2.py -- "$PWD/shots/p.png" 2048 ${1:-40} 2>&1 | grep -E "DONE|Error|Traceback|line " 
blender -b --disable-autoexec -P blender/match.py -- "$PWD/shots/p.png" "$PWD/shots/m.png" 2>&1 | grep -E "Error|Trace"
