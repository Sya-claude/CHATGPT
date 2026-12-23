#!/bin/bash
# full pipeline: run.sh WORKDIR ; every stage resumes from finished frames
cd "$(dirname "$0")/.."; F=$1; mkdir -p $F
[ -d $F/ui ] || { for i in 0 1 2 3; do node src/shoot.js ui $F/ui /tmp $i 4 & done; wait; }
for i in 0 1; do python3 src/render.py $F/full $F/ui $i 2 >$F/r$i.log 2>&1 & done; wait
for i in 0 1 2 3; do OMP_NUM_THREADS=1 python3 src/wingfix.py $F/full $F/fin $i 4 & done; wait
for i in 0 1 2 3; do node src/shoot.js comp $F/cm $F/fin $i 4 & done; wait
python3 src/sfx.py $F/sfx.wav
ffmpeg -y -v error -framerate 30 -i $F/cm/f%04d.jpg -i $F/sfx.wav -frames:v 1800 -t 60 -c:v libx264 -preset slow -maxrate 14M -bufsize 28M -crf 22 -pix_fmt yuv420p -vf "scale=in_range=full:out_range=tv:out_color_matrix=bt709" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart bunbee-3-tips-save-mobile-data.mp4
