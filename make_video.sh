#!/bin/sh
# Gabung frame cinematic + tajuk + fade. Guna: sh make_video.sh
set -e
cd "$(dirname "$0")/render"
[ "$(ls cine | wc -l)" -eq 720 ] || { echo "frame belum cukup"; exit 1; }
A="alpha='min(1,max(0,(t-26)/0.8))'"
ffmpeg -y -loglevel error -framerate 24 -i cine/f_%04d.png -vf "\
drawtext=fontfile=$(fc-match -f '%{file}' 'Inter:style=SemiBold'):text='LG WashTower':fontcolor=white:fontsize=44:x=(w-tw)/2:y=52:$A,\
drawtext=fontfile=$(fc-match -f '%{file}' 'Inter:style=Regular'):text='WASHER 25 KG  |  DRYER 20 KG':fontcolor=0xd9cfc2:fontsize=23:x=(w-tw)/2:y=112:$A,\
fade=in:d=0.5,fade=out:st=29.4:d=0.6" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart lg_washtower_wt2520nheg_30s.mp4
