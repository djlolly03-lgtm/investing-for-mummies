#!/bin/bash
# v4 Flow shots -> reel frames. Clips are Google Flow /animate takes (Omni 1.2 Flash, 5 s) made from my own start and
# end frames in flowin4/ (tear0->tear1, circ0->circ1, stamp0->stamp1); takes and 1080p upscales live in flow/dl4/.
# knots = "reelFrame:clipFrame" (reel 30 fps, clip 24 fps). Counts must match TEAR/CIRC/STAMP n in tl.py.
set -e
cd ~/Developer/ifm-jan-batch-reel
export BLEND=0     # nearest real frame: blended frames showed the torn page as a see-through double image
P="/usr/bin/python3 -I"
D=flow/dl4
# tear: hand is already coming in on frame 0, grips by 0.2 s, peels, the page comes off on the rip beat (0.80 = reel frame 24), clean January by the hook (1.30)
$P flowclip.py $D/Woman_tearing_calendar_page_off_679a0cc0_1080p.mp4   fr/tear  "0:12,6:21,12:42,24:60,39:90,46:100"         # 47 frames
# circle: pen is poised on the 7 at the cut, draws the ring in under half a second, lifts away as we cut to the whole month
$P flowclip.py $D/Woman_circling_date_on_calendar_a3e5ae64_1080p.mp4   fr/circ  "0:40,2:43,15:63,19:70,23:78"                # 24 frames
# stamp: lands on reel frame 4 (bar 13), a short press, lifts to show START, then the mark holds in close-up
$P flowclip.py $D/Woman_stamping_desk_calendar_2645c3ac_1080p.mp4      fr/stamp "0:20,4:29,7:36,8:74,10:78,17:90,20:96,32:119"  # 33 frames
for d in tear circ stamp; do echo "$d $(ls fr/$d | wc -l)"; done
