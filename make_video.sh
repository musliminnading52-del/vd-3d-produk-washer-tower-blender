#!/bin/sh
# Gabung frame cinematic + tajuk + fade. Guna: sh make_video.sh
set -e
cd "$(dirname "$0")/render"
[ "$(ls cine | wc -l)" -eq 192 ] || { echo "frame belum cukup"; exit 1; }
A="alpha='min(1,max(0,(t-6.2)/0.6))'"
ffmpeg -y -loglevel error -framerate 24 -i cine/f_%04d.png -vf "\
drawtext=font='Inter:style=SemiBold':text='LG WashTower':fontcolor=white:fontsize=66:x=(w-tw)/2:y=80:$A,\
drawtext=font='Inter':text='WASHER 25 KG  |  DRYER 20 KG':fontcolor=0xd9cfc2:fontsize=34:x=(w-tw)/2:y=170:$A,\
fade=in:d=0.5,fade=out:st=7.6:d=0.4" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart lg_washtower_cinematic.mp4
