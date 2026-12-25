#!/bin/zsh
cd /Users/zak/src/site-redesign/blender
V=../concepts/img/hq; mkdir -p $V hq
G="eq=contrast=1.04:saturation=.97,colorbalance=rh=.03:bh=-.04"
for tm in dusk night day dawn; do
  blender -b -P street.py -- $PWD/hq/$tm.png 3200 128 $tm > hq/$tm.log 2>&1
  ffmpeg -y -loglevel error -i hq/$tm.png -vf "$G,vignette=PI/5.4" -q:v 3 $V/$tm.jpg && echo "street $tm $(date +%H:%M)"
done
for tm in dusk night day dawn; do for k in work about music contact; do
  CROP=$k blender -b -P street.py -- $PWD/hq/c_${tm}_$k.png 9600 80 $tm > hq/c.log 2>&1
  ffmpeg -y -loglevel error -i hq/c_${tm}_$k.png -vf "$G" -q:v 3 $V/c_${tm}_$k.jpg && echo "crop $tm $k $(date +%H:%M)"
done; done
for r in office basement mail bedroom; do
  blender -b -P rooms.py -- $PWD/hq/$r.png 2880 192 $r > hq/$r.log 2>&1
  ffmpeg -y -loglevel error -i hq/$r.png -vf "eq=gamma=1.16:contrast=1.03:saturation=.96,colorbalance=rh=.03:bh=-.04,vignette=PI/5.8" -q:v 3 $V/$r.jpg && echo "room $r $(date +%H:%M)"
done
echo ALLDONE
