#!/bin/bash
# v5: the circle and stamp clips retimed for the whip-down hand-over. The camera arrives over the first 3 reel frames, so the pen rests on the 7
# (and the page waits, circled) until it has landed; the stamp then comes in and hits on reel frame 8.
set -e
cd ~/Developer/ifm-jan-batch-reel
export BLEND=0
P="/usr/bin/python3 -I"; D=flow/dl4
rm -rf fr/circ fr/stamp
$P flowclip.py $D/Woman_circling_date_on_calendar_a3e5ae64_1080p.mp4   fr/circ  "0:40,3:43,15:63,18:70,21:78"                       # 22 frames
$P flowclip.py $D/Woman_stamping_desk_calendar_2645c3ac_1080p.mp4      fr/stamp "0:14,3:19,8:29,11:36,12:74,14:78,21:90,24:96,36:119"   # 37 frames
for d in circ stamp; do echo "$d $(ls fr/$d | wc -l)"; done
