#!/bin/sh
# Gabung frame + cahaya neon + teks USP (senyap, tiada audio). Guna: sh make_wm_video.sh
set -e
cd "$(dirname "$0")/render"
[ "$(ls wm | wc -l)" -eq 720 ] || { echo "frame belum cukup"; exit 1; }
B=$(fc-match -f '%{file}' 'Inter:style=SemiBold')
R=$(fc-match -f '%{file}' 'Inter:style=Regular')
T=""
usp() { # mula tamat tajuk keterangan
  A="alpha='max(0,min(1,min((t-$1)/0.35,($2-t)/0.35)))':x=(w-tw)/2:shadowcolor=black@0.8:shadowx=2:shadowy=2"
  T="$T,drawtext=expansion=none:fontfile=$B:text='$3':fontcolor=white:fontsize=40:y=1138:$A"
  T="$T,drawtext=expansion=none:fontfile=$R:text='$4':fontcolor=0xe0e0e0:fontsize=25:y=1196:$A"
}
usp 0.8 3.9 'Mesin Basuh LG 15/8kg' 'Pintu depan, F2515RNTKAR'
usp 4.3 7.8 'AI DD™' 'Pilih gerakan basuhan ikut berat & jenis fabrik'
usp 8.4 12.3 'TurboWash™ 360°' 'Basuh bersih dalam 39 minit (muatan 3kg)'
usp 12.8 16.3 'Steam™ Allergy Care' 'Kurangkan habuk hama, alergen & bakteria'
usp 16.9 20.3 'Basuh 15kg, kering 8kg' 'Dram keluli tahan karat'
usp 20.8 23.3 'Laci detergen & pelembut' 'Mudah isi dari depan'
usp 23.8 26.8 'LG ThinQ™' 'Kawal dan pantau dari telefon'
usp 27.3 30 'LG Washer Dryer 15/8kg' 'Sewa bulanan dengan LG Subscribe'
ffmpeg -y -loglevel error -framerate 24 -i wm/f_%04d.png -filter_complex "\
format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0 1/1',gblur=sigma=14[g];[a][g]blend=all_mode=screen$T,\
fade=in:d=0.3,fade=out:st=29.5:d=0.5,format=yuv420p" \
  -c:v libx264 -crf 18 -movflags +faststart lg_f2515_30s.mp4
