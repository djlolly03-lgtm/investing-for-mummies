#!/bin/bash
# v3 class footage: Nov/Dec batch clips pulled from Drive (raw/, by catalogue id) and converted HLG->SDR into src/ by conv.py.
# hero sets 900x1000 (also the cell for that date), cell sets 280x260; 105 frames each (the scene plays them from T.a2).
set -e
export PATH="/opt/homebrew/bin:$PATH"
cd ~/Developer/ifm-jan-batch-reel
# hero: dir clip start cropY   (1440x1600 band)
hero(){ rm -rf fr/$1; mkdir -p fr/$1; ffmpeg -nostdin -v error -y -ss $3 -i src/$2.mp4 -vf "crop=1440:1600:0:$4,scale=900:1000:flags=lanczos,tpad=stop_mode=clone:stop_duration=4" -frames:v 105 -q:v 3 fr/$1/%04d.jpg; }
hero hero  c1276 0.3 260     # 11th: the room cracking up during Swayamvar
hero hero2 c1272 0.0 320     # 20th: "The Swayamvar is Open" on the screen, suitor card on a phone
hero hero3 c1220 0.0 320     # 27th: last-day cake, everyone clapping
# cell: dir clip start cropY speed   (1440x1337 band)
cell(){ rm -rf fr/$1; mkdir -p fr/$1; ffmpeg -nostdin -v error -y -ss $3 -i src/$2.mp4 -vf "setpts=$5*PTS,fps=30,crop=1440:1337:0:$4,scale=280:260:flags=lanczos,tpad=stop_mode=clone:stop_duration=4" -frames:v 105 -q:v 4 fr/$1/%04d.jpg; }
cell c07 c1274 0.8 320 1.0   # 7th: picking a suitor on her phone
cell c18 c1277 0.0 480 1.1   # 18th: results on the laptop, pan to the room
cell c25 c1273 2.0 0   1.0   # 25th: Hiral walking the room through the suitors
# 13th: laughing at the game, 1.7 s forward then back (the camera drifts to a wall after that)
rm -rf fr/c13; mkdir -p fr/c13
ffmpeg -nostdin -v error -y -t 1.7 -i src/c419.mp4 -filter_complex "[0:v]crop=1440:1337:0:320,scale=280:260:flags=lanczos,fps=30,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1,tpad=stop_mode=clone:stop_duration=2" -frames:v 105 -q:v 4 fr/c13/%04d.jpg
# 28th: big laugh, 0.5 s played at half speed forward then back (the camera whips away after that)
rm -rf fr/c28; mkdir -p fr/c28
ffmpeg -nostdin -v error -y -t 0.5 -i src/c1275.mp4 -filter_complex "[0:v]crop=1100:1021:0:150,scale=280:260:flags=lanczos,setpts=2*PTS,fps=30,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1,split[c][d];[c][d]concat=n=2:v=1" -frames:v 105 -q:v 4 fr/c28/%04d.jpg
for d in hero hero2 hero3 c07 c13 c18 c25 c28; do echo "$d $(ls fr/$d | wc -l)"; done
