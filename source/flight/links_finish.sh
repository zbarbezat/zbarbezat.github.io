#!/bin/sh
# sh flight/links_finish.sh A B dusk|night  : composite, join, finish and encode a curve links.sh has filmed -> concepts/img/{A_B,B_A}{_night,}{_tall,}.mp4
# (JOINED=dir skips straight to finishing frames that are already joined)
set -e
cd "$(dirname "$0")/.."
A=$1 B_=$2; F="$PWD/flight/frames/links/${A}_$B_"; export LINK="$A,$B_"
B="blender -b --disable-autoexec --python-exit-code 1 -P"
[ "$3" = night ] && S=_night || S=""
if [ -z "$JOINED" ]; then
  for r in $A $B_; do
    X="$F/$r"; export ROOM=$r
    if [ "$3" = night ]; then unset NIGHT; $B flight/night.py -- "$X" "$X/night" > "$X/night.log" 2>&1 || { grep -A8 Traceback "$X/night.log"; exit 1; }; X="$X/night"; export NIGHT=1; fi
    mkdir -p "$X/fx"; $B flight/post.py -- "$X/fg" "$X/bg" "$X/fx" > "$X/post.log" 2>&1 || { grep -A8 Traceback "$X/post.log"; exit 1; }
    [ "$3" = night ] && N=night/ || N=""
  done
  JOINED="$F/all$S"; $B flight/join.py -- $A $B_ "$F/$A/${N}fx" "$F/$B_/${N}fx" "$JOINED" $([ "$3" = night ] && echo night) 2>&1 | grep -E "JOINED|Error"
fi
T=$(mktemp -d); mkdir "$T/wide" "$T/tall"
$B flight/finish_link.py -- $A $B_ "$JOINED" "$T/wide" "$T/tall" 2>&1 | grep -E "FINISHED|Error"
L=$(($(ls "$JOINED" | grep -c png) - 1))
for v in wide tall; do s=""; [ $v = tall ] && s=_tall
  for n in ${A}_$B_ ${B_}_$A; do r=""; [ $n = ${B_}_$A ] && r="reverse,"
    ffmpeg -y -loglevel error -framerate 60 -i "$T/$v/f%03d.png" -vf "${r}scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
      -c:v libx264 -preset slower -crf 25 -x264-params "zones=0,11,b=5/$((L - 11)),$L,b=5" -colorspace bt709 -color_primaries bt709 -color_trc iec61966-2-1 -color_range tv -movflags +faststart "concepts/img/$n$S$s.mp4"
  done
done
rm -rf "$T"
echo "${A}_$B_ $3 DONE"
