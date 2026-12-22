#!/bin/bash
# one take at a time: parallel 4K HDR conversions have exhausted this Mac's memory before
cd "$HOME/Developer/ifm-santa-reel/build" || exit 1
c() { [ -s "seg/$1.mp4" ] || /usr/bin/python3 conv.py "../raw/$2.MOV" "$3" "$4" "seg/$1.mp4" </dev/null; }
c s1 IMG_9383 3.3 11.7
c s2 IMG_9384 20.7 33.2
c s3 IMG_9389 48.6 62.3
c s4 IMG_9391 1.3 9.0
c s5 IMG_9394 3.0 10.2
c s6 IMG_9397 1.4 12.4
ls -la seg
