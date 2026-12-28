#!/bin/bash
# v4: Hiral full-frame for the three doubts (1080x1920, one frame per reel frame). The closing take (fr/cl) is already full-frame from prep.sh.
set -e
export PATH="/opt/homebrew/bin:$PATH"
cd ~/Developer/ifm-jan-batch-reel
for k in q1 q2 q3; do rm -rf fr/h$k; mkdir -p fr/h$k; ffmpeg -nostdin -v error -y -i src/$k.mp4 -vf "scale=1080:1920:flags=lanczos" -q:v 3 fr/h$k/%04d.jpg; echo "h$k $(ls fr/h$k | wc -l)"; done
