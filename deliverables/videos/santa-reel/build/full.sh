set -e
export NODE_PATH=~/.claude/skills/gstack/node_modules
p=(0 331 662 993 1325)
pids=""; for i in 0 1 2 3; do node render_ov.js ${p[$i]} ${p[$((i+1))]} & pids="$pids $!"; done; for x in $pids; do wait $x; done
[ "$(ls ov/f*.png | wc -l)" -eq 1325 ]
pids=""; for i in 0 1 2 3; do /usr/bin/python3 comp_santa.py part ${p[$i]} ${p[$((i+1))]} part$i.mp4 & pids="$pids $!"; done; for x in $pids; do wait $x; done
/usr/bin/python3 bed.py; /usr/bin/python3 comp_santa.py audio mix.wav
for i in 0 1 2 3; do echo "file part$i.mp4"; done > parts.txt
/opt/homebrew/bin/ffmpeg -y -v error -f concat -safe 0 -i parts.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart ../santa_v6.mp4
ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration -show_entries format=size -of compact ../santa_v6.mp4
