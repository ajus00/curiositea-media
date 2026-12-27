#!/bin/bash
# finish.sh husq|kiruna  -> out/<reel>_final.mp4 : join the shots, add the mix, delivery encode
set -e
cd /home/claude/work/r2; r=$1; cd out
if [ "$r" = husq ]; then P=s; N=18; NF=1110; else P=k; N=16; NF=1161; fi
rm -f ${r}_list.txt; for i in $(seq -w 1 $N); do [ -f $P$i.mp4 ] || { echo "missing $P$i"; exit 1; }; echo "file '$P$i.mp4'" >> ${r}_list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i ${r}_list.txt -c copy ${r}_joined.mp4
n=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 ${r}_joined.mp4); [ "$n" = "$NF" ] || { echo "frame count $n, expected $NF"; exit 1; }
D=$(python3 -c "print($NF/30)")
ffmpeg -v error -y -i ${r}_joined.mp4 -i ${r}_stems/mix.wav -map 0:v -map 1:a -c:v copy -af "apad,atrim=0:$D" -c:a aac -b:a 256k -ar 48000 -movflags +faststart ${r}_big.mp4
ffmpeg -v error -y -i ${r}_big.mp4 -c:v libx264 -preset medium -b:v 7500k -maxrate 12000k -bufsize 15000k -profile:v high -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -g 60 -c:a copy -movflags +faststart tmp_${r}.mp4
mv tmp_${r}.mp4 ${r}_final.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,color_space,pix_fmt -of compact ${r}_final.mp4; ls -la ${r}_final.mp4
ffmpeg -hide_banner -nostats -i ${r}_final.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3
