#!/bin/bash
# overlays (4 procs) -> video parts (4 procs) -> audio -> mux.  usage: full.sh out.mp4
set -e
cd "$HOME/Developer/ifm-newyear-reel/build"; export NODE_PATH=~/.claude/skills/gstack/node_modules
T=$(/usr/bin/python3 -c "import json;print(json.load(open('tl.json'))['total'])")
rm -rf ov bk; mkdir -p ov bk
q=$((T/4+1)); pids=""
for i in 0 1 2 3; do a=$((i*q)); b=$(( (i+1)*q )); [ $b -gt $T ] && b=$T; node render_gfx.js front $a $b & pids="$pids $!"; done
node render_gfx.js back 100 1070 & pids="$pids $!"
for x in $pids; do wait $x; done
pids=""; : > parts.txt
for i in 0 1 2 3; do a=$((i*q)); b=$(( (i+1)*q )); [ $b -gt $T ] && b=$T; /usr/bin/python3 comp.py part $a $b part$i.mp4 2>/dev/null & pids="$pids $!"; echo "file part$i.mp4" >> parts.txt; done
for x in $pids; do wait $x; done
/usr/bin/python3 comp.py audio mix.wav 2>/dev/null
/opt/homebrew/bin/ffmpeg -nostdin -y -v error -f concat -safe 0 -i parts.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -af loudnorm=I=-14:TP=-1.5:LRA=11 -movflags +faststart "$1"
/opt/homebrew/bin/ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration -show_entries format=size -of compact "$1"
