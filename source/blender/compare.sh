#!/bin/sh
# current photo | photo with the modelled house dropped in.  usage: compare.sh house.png out.png
cd /Users/zak/src/site-redesign
ffmpeg -y -loglevel error -i street/plate.jpg -i "$1" -filter_complex "[0]split[a][b];[1]scale=580:1220[h];[b][h]overlay=860:0[c];[a]crop=640:1220:830:0[l];[c]crop=640:1220:830:0[r];[l]pad=660:1220:0:0:black[lp];[lp][r]hstack" -frames:v 1 "$2"
