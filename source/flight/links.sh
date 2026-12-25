#!/bin/sh
# sh flight/links.sh  : film every window-to-window curve at full size, into flight/frames/links/A_B/ROOM (fg bg ex). Sides already complete are skipped.
set -e
cd "$(dirname "$0")/.."
B="blender -b --disable-autoexec --python-exit-code 1 -P"
for v in "work about" "about contact" "about music" "work music" "work contact" "music contact"; do
  set -- $v; export LINK="$1,$2"
  for r in $1 $2; do
    D="$PWD/flight/frames/links/$1_$2/$r"; [ -f "$D/done" ] && continue
    mkdir -p "$D/fg" "$D/bg" "$D/ex"; export ROOM=$r
    BG=1 $B flight/fly.py -- "$D/bg" 1920 8 > "$D/bg.log" 2>&1 || { grep -A8 Traceback "$D/bg.log"; exit 1; }
    EXR="$D/ex" $B flight/fly.py -- "$D/fg" 1920 48 > "$D/fg.log" 2>&1 || { grep -A8 Traceback "$D/fg.log"; exit 1; }
    [ "$(ls "$D/fg" | grep -c png)" = 28 ] && [ "$(ls "$D/ex" | grep -c exr)" = 28 ] && [ "$(ls "$D/bg" | grep -c png)" = 28 ] || { echo "$1_$2 $r: frames missing"; exit 1; }
    touch "$D/done"; echo "$(date +%H:%M) $1_$2 $r"
  done
done
echo ALL FILMED
