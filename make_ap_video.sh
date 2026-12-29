#!/bin/sh
# Gabung frame + cahaya neon + teks USP (senyap, tiada audio). Guna: sh make_instaview_video.sh
set -e
cd "$(dirname "$0")/render"
[ "$(ls ap | wc -l)" -eq 720 ] || { echo "frame belum cukup"; exit 1; }
B=$(fc-match -f '%{file}' 'Inter:style=SemiBold')
R=$(fc-match -f '%{file}' 'Inter:style=Regular')
T=""
usp() { # mula tamat tajuk keterangan
  A="alpha='max(0,min(1,min((t-$1)/0.35,($2-t)/0.35)))':x=(w-tw)/2:shadowcolor=black@0.8:shadowx=2:shadowy=2"
  T="$T,drawtext=expansion=none:fontfile=$B:text='$3':fontcolor=white:fontsize=40:y=1138:$A"
  T="$T,drawtext=expansion=none:fontfile=$R:text='$4':fontcolor=0xe0e0e0:fontsize=25:y=1196:$A"
}
usp 0.8 3.9 'LG PuriCare AeroMini' 'Model AS30GGW10'
usp 4.3 8.8 'Penulenan Udara 360°' 'Sesuai sehingga 27 m²'
usp 9.3 12.8 'Sensor PM1.0' 'Lampu kualiti udara 4 warna'
usp 13.4 18.8 'Turas Aero H (H13)' 'Tapis 99.999% habuk 0.01µm (ujian makmal)'
usp 19.3 21.9 'Senyap, 26dB' 'Dalam mod tidur'
usp 22.1 24.8 'LG ThinQ™' 'Pantau dan kawal dari telefon'
usp 25.6 30 'LG PuriCare AeroMini' 'Waranti 5 tahun dengan LG Subscribe'
ffmpeg -y -loglevel error -framerate 24 -i ap/f_%04d.png -filter_complex "\
format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0 1/1',gblur=sigma=14[g];[a][g]blend=all_mode=screen$T,\
fade=in:d=0.3,fade=out:st=29.5:d=0.5,format=yuv420p" \
  -c:v libx264 -crf 18 -movflags +faststart lg_aeromini_30s.mp4
