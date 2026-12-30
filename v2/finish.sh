#!/bin/zsh
# finish.sh: mux render4k/video.mkv + audio/master.wav -> out/
cd ${0:a:h}; mkdir -p out; [[ -f audio/master.wav ]] || { echo 'audio/master.wav is missing: run npm run sound first' >&2; exit 1 }
A=(-c:a aac -b:a 320k -ar 48000); C=(-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -map_metadata -1 -map_chapters -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact -movflags +faststart -shortest)
# optional re-rendered ranges: render4k/patch_<first frame>.mkv replaces the frames it covers
P=(render4k/patch_*.mkv(Nn)); if (( $#P )); then
  I=(-i render4k/video.mkv); F="[0:v]split=$(($#P+1))"; for k in {0..$#P}; do F+="[s$k]"; done; F+=";"; at=0; J=""; k=0
  for p in $P; do st=${${p:t:r}#patch_}; n=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $p); I+=(-i $p)
    F+="[s$k]trim=start_frame=${at}:end_frame=${st},setpts=PTS-STARTPTS[a$k];[$((k+1)):v]setpts=PTS-STARTPTS[b$k];"; J+="[a$k][b$k]"; at=$((st+n)); k=$((k+1)); done
  F+="[s$k]trim=start_frame=${at},setpts=PTS-STARTPTS[z];${J}[z]concat=n=$((2*k+1)):v=1"
  ffmpeg -v error -y $I -filter_complex $F -r 60 -c:v libx264 -preset ultrafast -crf 9 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv render4k/video2.mkv && mv render4k/video2.mkv render4k/video.mkv && mkdir -p render4k/applied && mv $P render4k/applied/ || exit 1; fi
ffmpeg -v error -y -i render4k/video.mkv -i audio/master.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 16 -profile:v high -pix_fmt yuv420p $A $C out/multica-one-line-4k60.mp4 &
ffmpeg -v error -y -i render4k/video.mkv -i audio/master.wav -map 0:v -map 1:a -vf scale=1920:1080:flags=lanczos -c:v libx264 -preset slow -crf 18 -profile:v high -pix_fmt yuv420p $A $C out/multica-one-line-1080p60.mp4 &
wait; ls -la out
