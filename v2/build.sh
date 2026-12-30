#!/bin/zsh
# build.sh W H N outdir procs  -> outdir/video.mkv (near-lossless)
cd ${0:a:h}; W=$1 H=$2 N=$3 O=$4 P=${5:-2}; mkdir -p $O; F=5760; S=$((F/P)); pids=()
for ((i=0;i<P;i++)); do ENC="-c:v libx264 -preset ultrafast -crf ${CRF:-9}" node src/render.mjs seq $W $H $N $O/seg$i.mkv $((i*S)) $(((i+1)*S)) > $O/seg$i.log 2>&1 & pids+=($!); done
for p in $pids; do wait $p || exit 1; done
rm -f $O/l.txt; for ((i=0;i<P;i++)); do echo "file seg$i.mkv" >> $O/l.txt; done
ffmpeg -v error -y -f concat -safe 0 -i $O/l.txt -c copy $O/video.mkv && ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $O/video.mkv
