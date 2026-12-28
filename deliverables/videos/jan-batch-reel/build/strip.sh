#!/bin/bash
# review strip: every frame (or every Nth) of a time range, tiled. usage: strip.sh video t0 t1 step cols out.jpg [tileWidth]
# step = take every Nth frame (1 = all 30 fps frames)
export PATH="/opt/homebrew/bin:$PATH"
V=$1; T0=$2; T1=$3; STEP=$4; COLS=$5; OUT=$6; W=${7:-216}
N=$(/usr/bin/python3 -c "import math;print(math.ceil((($T1-$T0)*30/$STEP)/$COLS))")
ffmpeg -nostdin -v error -y -ss $T0 -t $(/usr/bin/python3 -c "print($T1-$T0)") -i "$V" -vf "select='not(mod(n,$STEP))',scale=$W:-2,tile=${COLS}x${N}" -frames:v 1 -fps_mode passthrough -q:v 3 "$OUT"
echo "$OUT rows=$N"
