#!/bin/sh
# block + street furniture + composite.  usage: build.sh [samples]
cd /Users/zak/src/site-redesign
blender -b --disable-autoexec -P blender/block.py -- /Users/zak/src/site-redesign/shots/block.png ${2:-1.5} ${1:-128} > shots/block.log 2>&1
grep -E "^DONE|Error|Traceback|line " shots/block.log | head -5
blender -b --disable-autoexec -P blender/compose.py 2>&1 | grep -E "COMPOSED|Error|line "
DEPTH=1 blender -b --disable-autoexec -P blender/block.py -- $PWD/shots/block_depth.png 0.5 16 > shots/block_depth.log 2>&1
blender -b --disable-autoexec -P blender/street_depth.py 2>&1 | grep -E "DEPTH|Error|line "
blender -b --disable-autoexec -P blender/film.py 2>&1 | grep -E "FILM|Error|line "
