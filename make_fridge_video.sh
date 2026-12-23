#!/bin/sh
# Gabung frame + cahaya neon (bloom) + tajuk + fade. Guna: sh make_fridge_video.sh
set -e
cd "$(dirname "$0")/render"
[ "$(ls fridge | wc -l)" -eq 720 ] || { echo "frame belum cukup"; exit 1; }
B=$(fc-match -f '%{file}' 'Inter:style=SemiBold')
R=$(fc-match -f '%{file}' 'Inter:style=Regular')
A="alpha='min(1,max(0,(t-26)/0.8))'"
ffmpeg -y -loglevel error -framerate 24 -i fridge/f_%04d.png -filter_complex "\
format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0 1/1',gblur=sigma=14[g];[a][g]blend=all_mode=screen,\
drawtext=fontfile=$B:text='Peti Sejuk LG 635L':fontcolor=white:fontsize=44:x=(w-tw)/2:y=1150:$A,\
drawtext=fontfile=$R:text='SIDE-BY-SIDE  |  MATTE BLACK':fontcolor=0xd8d8d8:fontsize=23:x=(w-tw)/2:y=1210:$A,\
fade=in:d=0.3,fade=out:st=29.4:d=0.6,format=yuv420p" \
  -c:v libx264 -crf 18 -movflags +faststart lg_fridge_635l_30s.mp4
