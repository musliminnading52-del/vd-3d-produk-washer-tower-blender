#!/bin/sh
# Gabung frame + cahaya neon + teks USP (senyap, tiada audio). Guna: sh make_wp_video.sh
set -e
cd "$(dirname "$0")/render"
[ "$(ls wp | wc -l)" -eq 720 ] || { echo "frame belum cukup"; exit 1; }
B=$(fc-match -f '%{file}' 'Inter:style=SemiBold')
R=$(fc-match -f '%{file}' 'Inter:style=Regular')
T=""
usp() { # mula tamat tajuk keterangan
  A="alpha='max(0,min(1,min((t-$1)/0.35,($2-t)/0.35)))':x=(w-tw)/2:shadowcolor=black@0.8:shadowx=2:shadowy=2"
  T="$T,drawtext=expansion=none:fontfile=$B:text='$3':fontcolor=white:fontsize=40:y=1138:$A"
  T="$T,drawtext=expansion=none:fontfile=$R:text='$4':fontcolor=0xe0e0e0:fontsize=25:y=1196:$A"
}
usp 0.8 3.9 'LG PuriCare Objet Collection' 'Penapis Air WD518AN, Calming Beige'
usp 4.4 8.8 'Suhu & isi padu boleh pilih' '40°C, 75°C, 85°C  |  120 hingga 1000ml'
usp 9.4 14.8 'Panas, suam & sejuk' 'Paip boleh naik turun'
usp 15.4 19.8 'Turas All Puri 4 peringkat' 'Tapis logam berat, bakteria & virus'
usp 20.4 23.8 'Sterilisasi UV' 'Muncung air dinyahkuman secara automatik'
usp 24.3 26.9 'Slim 17cm, LG ThinQ™' 'Pantau dari telefon'
usp 27.3 30 'LG PuriCare Objet' 'Sewa bulanan dengan LG Subscribe'
ffmpeg -y -loglevel error -framerate 24 -i wp/f_%04d.png -filter_complex "\
format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0 1/1',gblur=sigma=14[g];[a][g]blend=all_mode=screen$T,\
fade=in:d=0.3,fade=out:st=29.5:d=0.5,format=yuv420p" \
  -c:v libx264 -crf 18 -movflags +faststart lg_wd518an_30s.mp4
