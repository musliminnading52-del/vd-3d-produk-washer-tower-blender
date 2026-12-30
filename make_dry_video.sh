#!/bin/sh
# Gabung frame + cahaya neon + teks USP (senyap, tiada audio). Guna: sh make_dry_video.sh
set -e
cd "$(dirname "$0")/render"
[ "$(ls dry | wc -l)" -eq 720 ] || { echo "frame belum cukup"; exit 1; }
B=$(fc-match -f '%{file}' 'Inter:style=SemiBold')
R=$(fc-match -f '%{file}' 'Inter:style=Regular')
T=""
usp() { # mula tamat tajuk keterangan
  A="alpha='max(0,min(1,min((t-$1)/0.35,($2-t)/0.35)))':x=(w-tw)/2:shadowcolor=black@0.8:shadowx=2:shadowy=2"
  T="$T,drawtext=expansion=none:fontfile=$B:text='$3':fontcolor=white:fontsize=40:y=1138:$A"
  T="$T,drawtext=expansion=none:fontfile=$R:text='$4':fontcolor=0xe0e0e0:fontsize=25:y=1196:$A"
}
usp 0.8 3.9 'Pengering LG 10kg' 'Dual Inverter Heat Pump, RX10VHP3KR'
usp 4.3 7.8 'AI Dry™' 'Ikut jenis fabrik & muatan (sensor AI bawah 5kg)'
usp 8.4 12.3 'TurboDry' 'Siap dalam 81 minit (ujian muatan 5kg)'
usp 12.8 16.3 'Allergy Care' 'Kurangkan habuk hama penyebab alahan'
usp 16.9 20.3 'Kapasiti 10kg' 'Suhu rendah, kurangkan pengecutan'
usp 20.8 23.3 'Tangki air di depan' 'Mudah ditarik dan dibuang airnya'
usp 23.8 26.8 'Auto Cleaning Condenser' 'Kondenser dibersihkan secara automatik'
usp 27.3 30 'LG Dryer 10kg' 'Sewa bulanan dengan LG Subscribe'
ffmpeg -y -loglevel error -framerate 24 -i dry/f_%04d.png -filter_complex "\
format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0 1/1',gblur=sigma=14[g];[a][g]blend=all_mode=screen$T,\
fade=in:d=0.3,fade=out:st=29.5:d=0.5,format=yuv420p" \
  -c:v libx264 -crf 18 -movflags +faststart lg_rx10vhp3kr_30s.mp4
