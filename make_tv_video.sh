#!/bin/sh
# Gabung frame + cahaya neon + teks USP (senyap, tiada audio). Guna: sh make_instaview_video.sh
set -e
cd "$(dirname "$0")/render"
[ "$(ls tv | wc -l)" -eq 720 ] || { echo "frame belum cukup"; exit 1; }
B=$(fc-match -f '%{file}' 'Inter:style=SemiBold')
R=$(fc-match -f '%{file}' 'Inter:style=Regular')
T=""
usp() { # mula tamat tajuk keterangan
  A="alpha='max(0,min(1,min((t-$1)/0.35,($2-t)/0.35)))':x=(w-tw)/2:shadowcolor=black@0.8:shadowx=2:shadowy=2"
  T="$T,drawtext=fontfile=$B:text='$3':fontcolor=white:fontsize=40:y=1138:$A"
  T="$T,drawtext=fontfile=$R:text='$4':fontcolor=0xe0e0e0:fontsize=25:y=1196:$A"
}
usp 0.8 3.9 'LG OLED AI B6 65"' 'Model OLED65B6SSA'
usp 4.3 9.3 'Perfect Black & Perfect Color' 'Hitam pekat, warna tepat'
usp 9.8 14.3 'Reka Bentuk Ultra Nipis' 'Hanya 45.9 mm tanpa kaki'
usp 14.7 17.4 '4K sehingga 144Hz' 'G-SYNC Compatible + FreeSync Premium'
usp 17.6 19.9 'alpha 8 AI Processor 4K Gen3' 'Gambar dipertingkat oleh AI'
usp 20.3 22.9 'Dolby Vision + Dolby Atmos' 'Rasa pawagam di rumah'
usp 23.1 25.8 'webOS 26 + LG Shield' 'Smart TV dengan perlindungan data'
usp 26.4 30 'LG OLED AI B6 65"' 'Waranti 5 tahun dengan LG Subscribe'
ffmpeg -y -loglevel error -framerate 24 -i tv/f_%04d.png -filter_complex "\
format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0 1/1',gblur=sigma=14[g];[a][g]blend=all_mode=screen$T,\
fade=in:d=0.3,fade=out:st=29.5:d=0.5,format=yuv420p" \
  -c:v libx264 -crf 18 -movflags +faststart lg_oled_b6_65_30s.mp4
