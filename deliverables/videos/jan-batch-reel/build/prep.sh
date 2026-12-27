#!/bin/bash
# Jan batch reel: source prep. Hiral takes HLG->SDR (one at a time: parallel 4K conversions restarted the Mac once), frame sets, voice pieces.
set -e
export PATH="/opt/homebrew/bin:$PATH"
W=~/Developer/ifm-jan-batch-reel; R=~/Developer/ifm-newyear-reel/raw; S="/Users/lollyg/Documents/investing for Mummies/highlight-reel-assets"
cd $W; mkdir -p src fr audio
# id take videoStart videoEnd
conv(){ [ -f src/$1.mp4 ] || /usr/bin/python3 conv.py $R/IMG_$2.MOV $3 $4 src/$1.mp4; }
conv q1 9686 33.30 34.95
conv q2 9686 36.13 38.10
conv q3 9686 38.14 40.50
conv cl 9689 2.60 9.30
for k in q1 q2 q3; do mkdir -p fr/$k; ffmpeg -nostdin -v error -y -i src/$k.mp4 -vf "crop=1440:1800:0:260,scale=720:900:flags=lanczos" -q:v 3 fr/$k/%04d.jpg; done
mkdir -p fr/cl; ffmpeg -nostdin -v error -y -i src/cl.mp4 -vf "scale=1080:1920:flags=lanczos" -q:v 3 fr/cl/%04d.jpg
# voice pieces: id take a b  (speech only)
vp(){ ffmpeg -nostdin -v error -y -ss $3 -t $(/usr/bin/python3 -c "print(round($4-$3,3))") -i $R/IMG_$2.MOV -vn -ac 1 -ar 48000 -af "highpass=f=80" audio/$1.wav; }
vp q1 9686 33.56 34.78
vp q2 9686 36.33 37.92
vp q3 9686 38.34 40.20
vp cl 9689 2.85 8.70
# class cells: id file start y0   (280x260 from a 1080x1003 band)
cell(){ mkdir -p fr/$1; ffmpeg -nostdin -v error -y -ss $3 -t 3.6 -i "$S/$2" -vf "fps=30,scale=1080:1920,crop=1080:1003:0:$4,scale=280:260:flags=lanczos" -frames:v 105 -q:v 4 fr/$1/%04d.jpg; }
cell c07 mummies/clips/m09.mov 1.0 150
cell c13 mummies/clips/m08.mov 3.0 380
cell c18 v8209.mov 2.0 330
cell c20 v8415.mov 0.7 700
cell c25 mummies/clips/m11.mov 4.0 330
cell c27 mummies/clips/m17.mov 1.0 60
cell c28 mummies/clips/m06.mov 6.5 480
# hero (also the cell for the 11th): the room laughing
mkdir -p fr/hero; ffmpeg -nostdin -v error -y -ss 0.3 -t 3.6 -i "$S/mummies/clips/m04.mov" -vf "fps=30,scale=1080:1920,crop=1080:1200:0:150,scale=900:1000:flags=lanczos" -frames:v 105 -q:v 3 fr/hero/%04d.jpg
for d in fr/*; do echo "$d $(ls $d | wc -l)"; done
echo PREP_DONE
