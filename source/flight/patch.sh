#!/bin/sh
# sh flight/patch.sh ROOM FRAMES [night]  : recomposite only these frames of a finished move, then encode it again
set -e
cd "$(dirname "$0")/.."
B="blender -b --disable-autoexec --python-exit-code 1 -P"; F="$PWD/flight/frames/$1"; export ROOM="$1" FRAMES="$2"
[ "$3" = night ] && { export NIGHT=1; F="$F/night"; }
$B flight/post.py -- "$F/fg" "$F/bg" "$F/fx" | grep -E "Error" || true
sh flight/encode.sh "$1" "$F/fx" $3
echo "$1 $3 PATCHED"
