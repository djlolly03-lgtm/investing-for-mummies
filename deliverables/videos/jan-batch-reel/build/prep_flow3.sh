#!/bin/bash
# v3 Flow shots -> reel frames. Clips are Google Flow /animate takes (Omni 1.2 Flash, 5 s) made from my own start and
# end frames in flowin3/ (tear0->tear1, stamp0->stamp1, ph0->ph1); 1080p upscales live in flow/dl3/.
# knots = "reelFrame:clipFrame" (reel 30 fps, clip 24 fps). Counts must match TEAR/STAMP/PHONE n in tl.py.
set -e
cd ~/Developer/ifm-jan-batch-reel
P="/usr/bin/python3 -I"
# tear: hand in by 0.2 s, page lifts, detaches on the rip beat (0.80 = reel frame 24), clean January by the hook (1.30)
$P flowclip.py flow/dl3/tearA_1080.mp4  fr/tear  "0:10,6:20,12:42,24:56,39:80,46:84"      # 47 frames
# stamp: lands on reel frame 4 (bar 13), short press, lifts to show START, gone before the pull-back
$P flowclip.py flow/dl3/stampA_1080.mp4 fr/stamp "0:7,4:14,9:29,14:36,18:43,22:46"         # 23 frames
# phone: lies flat on reel frame 18 (27.80, on the beat), hand off before the screen wakes at 28.30
$P flowclip.py flow/dl3/phoneB_1080.mp4 fr/phone "0:7,12:20,18:29,21:38,31:51,33:53"       # 34 frames
for d in tear stamp phone; do echo "$d $(ls fr/$d | wc -l)"; done
