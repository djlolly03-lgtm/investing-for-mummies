#!/bin/bash
# v5: Hiral's three doubts re-cut with a few more frames after each line (the camera now waits for her to finish, then whips down to the desk),
# and all four voice pieces re-cut with their natural tails (v4's pieces stopped on, or inside, the last syllable: q3 lost the end of "commitment").
# One 4K HDR conversion at a time (five in parallel restarted the Mac once).
set -e
export PATH="/opt/homebrew/bin:$PATH"
W=~/Developer/ifm-jan-batch-reel; R=~/Developer/ifm-newyear-reel/raw; cd $W
/usr/bin/python3 conv.py $R/IMG_9686.MOV 33.30 35.10 src/q1.mp4     # 54 frames; her line ends 34.74, she speaks again at 35.06
/usr/bin/python3 conv.py $R/IMG_9686.MOV 36.13 38.33 src/q2.mp4     # 66 frames; line ends 37.90, next line starts 38.34
/usr/bin/python3 conv.py $R/IMG_9686.MOV 38.14 40.84 src/q3.mp4     # 81 frames; line ends 40.32
for k in q1 q2 q3; do rm -rf fr/h$k; mkdir -p fr/h$k; ffmpeg -nostdin -v error -y -i src/$k.mp4 -vf "scale=1080:1920:flags=lanczos" -q:v 3 fr/h$k/%04d.jpg; echo "h$k $(ls fr/h$k | wc -l)"; done
# q1 only: ease her last frames to a near-stop (frames 41-56 advance by these steps through the source), so "this?" lands before the camera moves
/usr/bin/python3 -I settle.py fr/hq1 40 0.9,0.8,0.7,0.6,0.5,0.4,0.35,0.3,0.25,0.2,0.2,0.2,0.2,0.2,0.2,0.2
vp(){ ffmpeg -nostdin -v error -y -ss $3 -t $(/usr/bin/python3 -c "print(round($4-$3,3))") -i $R/IMG_$2.MOV -vn -ac 1 -ar 48000 -af "highpass=f=80" audio/$1.wav; }
vp q1 9686 33.56 35.00
vp q2 9686 36.33 38.28
vp q3 9686 38.34 40.72
vp cl 9689 2.85 9.05
