#!/bin/sh
# Gabung frame + cahaya neon + teks USP (senyap, tiada audio). Guna: sh make_instaview_video.sh
set -e
cd "$(dirname "$0")/render"
[ "$(ls instaview | wc -l)" -eq 720 ] || { echo "frame belum cukup"; exit 1; }
B=$(fc-match -f '%{file}' 'Inter:style=SemiBold')
R=$(fc-match -f '%{file}' 'Inter:style=Regular')
T=""
usp() { # mula tamat tajuk keterangan
  A="alpha='max(0,min(1,min((t-$1)/0.35,($2-t)/0.35)))':x=(w-tw)/2:shadowcolor=black@0.8:shadowx=2:shadowy=2"
  T="$T,drawtext=fontfile=$B:text='$3':fontcolor=white:fontsize=40:y=1138:$A"
  T="$T,drawtext=fontfile=$R:text='$4':fontcolor=0xe0e0e0:fontsize=25:y=1196:$A"
}
usp 0.8 3.9 'LG InstaView 508L' 'Model GC-G22FFQAB'
usp 4.2 9.3 'InstaView™' 'Ketuk 2 kali, nampak dalam'
usp 9.5 12.4 'UVnano™ Dispenser' 'Air dan ais, tanpa sambungan paip'
usp 12.7 14.6 'LinearCooling™ + DoorCooling+™' 'Sejuk lebih sekata'
usp 14.7 16.5 'Hygiene Fresh+™' 'Bantu nyahbau dalam peti'
usp 16.7 20.4 'Ruang Beku 2 Pintu' 'Laci tersusun, senang dicapai'
usp 21.5 24.2 'Inverter Linear Compressor™' 'Waranti alat ganti kompresor 10 tahun'
usp 24.3 26.9 'LG ThinQ™' 'Pantau peti sejuk dari telefon'
usp 27.2 30 'Peti Sejuk LG InstaView 508L' 'Essence Matte Black'
ffmpeg -y -loglevel error -framerate 24 -i instaview/f_%04d.png -filter_complex "\
format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0 1/1',gblur=sigma=14[g];[a][g]blend=all_mode=screen$T,\
fade=in:d=0.3,fade=out:st=29.5:d=0.5,format=yuv420p" \
  -c:v libx264 -crf 18 -movflags +faststart lg_instaview_508l_30s.mp4
