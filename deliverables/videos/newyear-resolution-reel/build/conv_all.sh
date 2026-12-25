#!/bin/bash
# one take at a time (parallel 4K HDR conversions have exhausted this Mac's memory before)
cd "$HOME/Developer/ifm-newyear-reel/build" || exit 1
c() { [ -s "seg/$1.mp4" ] || /usr/bin/python3 conv.py "../raw/IMG_$2.MOV" "$3" "$4" "seg/$1.mp4" </dev/null; }
c a 9682 3.0 18.0
c b 9684 14.1 18.7
c c 9686 30.3 40.8
c d 9687 0.7 5.3
c e 9688 17.3 21.5
c f 9689 2.5 9.0
c g 9691 23.8 29.8
c h 9709 0.0 12.0
ls -la seg
