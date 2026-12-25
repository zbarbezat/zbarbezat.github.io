#!/bin/sh
# sh flight/link.sh A B WIDTH SAMPLES OUTDIR [nofinish]  : film the curve from A's window to B's, composite it, join it to the moves on either side
set -e
cd "$(dirname "$0")/.."
A=$1 B_=$2 W=$3 S=$4 D=$5; export LINK="$A,$B_"
B="blender -b --disable-autoexec --python-exit-code 1 -P"
for r in $A $B_; do
  mkdir -p "$D/$r/fg" "$D/$r/bg" "$D/$r/ex" "$D/$r/fx"
  if [ "$W" -ge 1920 ]; then export EXR="$D/$r/ex"; else unset EXR; fi
  ROOM=$r $B flight/fly.py -- "$D/$r/fg" $W $S > "$D/$r/fg.log" 2>&1 || { grep -A8 Traceback "$D/$r/fg.log"; exit 1; }
  ROOM=$r BG=1 $B flight/fly.py -- "$D/$r/bg" $W 8 > "$D/$r/bg.log" 2>&1 || { grep -A8 Traceback "$D/$r/bg.log"; exit 1; }
  ROOM=$r $B flight/post.py -- "$D/$r/fg" "$D/$r/bg" "$D/$r/fx" > "$D/$r/post.log" 2>&1 || { grep -A8 Traceback "$D/$r/post.log"; exit 1; }
  echo "$r side: $(ls "$D/$r/fx" | grep -c png) frames"
done
$B flight/join.py -- $A $B_ "$D/$A/fx" "$D/$B_/fx" "$D/all" 2>&1 | grep -E "JOINED|Error"
