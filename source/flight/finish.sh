#!/bin/sh
# sh flight/finish.sh ROOM [night]  : composite, grade and encode what render.sh made.  ROOM may be plate: the street picture itself
set -e
cd "$(dirname "$0")/.."
B="blender -b --disable-autoexec --python-exit-code 1 -P"; F="$PWD/flight/frames/$1"; X="$F/fx"
export ROOM="$1"; [ "$1" = plate ] && export PLATE=1 ROOM=about
if [ "$2" = night ]; then export NIGHT=1; $B flight/night.py -- "$F" "$F/night" | grep --line-buffered -E "Error|NIGHT .*[05]0$" || true; F="$F/night"; X="$F/fx"; fi
mkdir -p "$X"
if [ "$1" = plate ]; then
  $B flight/post.py -- "$F/fg" "$F/bg" "$F/plate.png" | grep -E "Error|POST"
  ffmpeg -y -loglevel error -i "$F/plate.png" -pix_fmt yuvj444p -q:v 3 "street/plate3d_$([ -n "$NIGHT" ] && echo night || echo film)_web.jpg"
else
  $B flight/post.py -- "$F/fg" "$F/bg" "$X" | grep --line-buffered -E "Error|POST .*[05]0$"
  sh flight/encode.sh "$1" "$X" $2
fi
echo "$1 $2 DONE"
