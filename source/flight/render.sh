#!/bin/sh
# sh flight/render.sh plate            -> street/plate3d_film_web.jpg, the page's street, from the same scene as the moves
# sh flight/render.sh about|work|music|contact  -> raw frames in flight/frames/ROOM (fg, bg, and ex: the light split up, for night)
# sh flight/finish.sh ROOM             -> the clips.   Render the plate first: every move starts from it.
set -e
cd "$(dirname "$0")/.."
B="blender -b --disable-autoexec --python-exit-code 1 -P"
D="$PWD/flight/frames/$1"; mkdir -p "$D/fg" "$D/bg" "$D/ex"
if [ "$1" = plate ]; then
  export PLATE=1 ROOM=about
  EXR="$D/ex" $B flight/fly.py -- "$D/fg" 3840 128 0 | grep --line-buffered -E "FRAME|Error"
  BG=1 $B flight/fly.py -- "$D/bg" 3840 16 0 | grep --line-buffered -E "FRAME|Error"
  $B flight/post.py -- "$D/fg" "$D/bg" "$D/plate.png" | grep --line-buffered -E "POST|Error"
  ffmpeg -y -loglevel error -i "$D/plate.png" -pix_fmt yuvj444p -q:v 3 street/plate3d_film_web.jpg
  echo PLATE DONE; exit
fi
export ROOM="$1"
EXR="$D/ex" $B flight/fly.py -- "$D/fg" 1920 48 | grep --line-buffered -E "FRAME|Error"
BG=1 $B flight/fly.py -- "$D/bg" 1920 8 | grep --line-buffered -E "FRAME|Error"
echo "$1 FRAMES DONE"
