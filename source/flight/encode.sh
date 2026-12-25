#!/bin/sh
# sh flight/encode.sh ROOM FRAMES [night]  -> concepts/img/ROOM_{in,out}{_night,}{_tall,}.mp4
# 60 frames a second, one for every refresh; colours are labelled so browsers show them as they show the stills
set -e
[ "$3" = night ] && D=_night || D=""
cd "$(dirname "$0")/.."
T=$(mktemp -d); mkdir "$T/wide" "$T/tall"
blender -b --python-exit-code 1 -P flight/finish.py -- "$1" "$2" "$T/wide" "$T/tall" | grep -E "FINISHED|Error"
# the eye rests on both ends of a move, where it meets a still picture: spend more there, so nothing sharpens on arrival
L=$(($(ls "$2" | grep -c png) - 1))
for v in wide tall; do s=""; [ $v = tall ] && s=_tall
  for way in in out; do r=""; z="zones=0,4,b=4/$((L - 11)),$L,b=5"; [ $way = out ] && r="reverse," && z="zones=0,11,b=5/$((L - 4)),$L,b=4"
    ffmpeg -y -loglevel error -framerate 60 -i "$T/$v/f%03d.png" -vf "${r}scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
      -c:v libx264 -preset slower -crf 25 -x264-params "$z" -colorspace bt709 -color_primaries bt709 -color_trc iec61966-2-1 -color_range tv -movflags +faststart "concepts/img/$1_$way$D$s.mp4"
  done
done
rm -rf "$T"
