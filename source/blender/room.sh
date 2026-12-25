#!/bin/sh
# room.sh contact|work [width] [samples]  — render, film, depth map, side-by-side with the reference (shots/NAME_cmp.jpg)
cd /Users/zak/src/site-redesign
run(){ blender -b --disable-autoexec --python-exit-code 1 -P blender/$N.py -- "$@" 2>&1 | grep -E "^DONE|Error|Traceback|line "; }
N=$1; REF=${N}_a; [ $N = about ] && REF=about_b; W=${2:-2880}; S=${3:-128}
run "$PWD/shots/$N.png" $W $S || exit 1
blender -b --disable-autoexec --python-exit-code 1 -P blender/room_post.py -- $N 2>&1 | grep -E "POSTED|Error|line "
if [ $N = contact ]; then                       # the letter through the slot (needs the 2880 render's grade)
  rm -rf shots/letter
  ANIM=1 run "$PWD/shots/letter_frame.png" 2880 96
  blender -b --disable-autoexec --python-exit-code 1 -P blender/letter_post.py 2>&1 | grep -E "PACKED|Error|line "
fi
DEPTH=1 run "$PWD/shots/${N}_depth.png" 1440 16
ffmpeg -y -loglevel error -i concepts/img/rooms/$REF.png -i concepts/img/${N}_model.jpg -filter_complex "[0]scale=1280:720[a];[1]scale=1280:720[b];[a][b]vstack" -frames:v 1 -q:v 2 shots/${N}_cmp.jpg
