#!/bin/bash
# one take at a time (5 in parallel exhausted 16 GB and restarted the Mac); resumable: a take with seg/sN.ok is skipped
export PATH="/opt/homebrew/bin:$PATH"
cd ~/Developer/ifm-reel-dec16/build
/usr/bin/python3 -c "
import json
for k,t,a,b in json.load(open('segs.json')): print(k,t,a,b)" | while read k t a b; do
  [ -f seg/$k.ok ] && { echo skip $k; continue; }
  nice -n 5 /usr/bin/python3 conv.py ../raw/$t.MOV $a $b seg/$k.mp4 </dev/null && ffmpeg -nostdin -y -v error -ss $a -t $(echo "$b - $a" | bc) -i ../raw/$t.MOV -vn -ac 1 -ar 48000 seg/$k.wav && nice -n 5 ffmpeg -nostdin -y -v error -i seg/$k.mp4 -vf scale=1080:1920 -c:v libx264 -crf 18 -preset fast seg/${k}_1080.mp4 && touch seg/$k.ok && echo done $k
done
echo ALLDONE
