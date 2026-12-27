"""Contact sheet of stills with the Instagram safe-area guides drawn in. usage: board.py out.jpg cols [files...]"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
out=sys.argv[1]; cols=int(sys.argv[2]); files=sys.argv[3:] or sorted(glob.glob('stills/*.jpg'))
sc=0.4; w,h=int(1080*sc),int(1920*sc); rows=(len(files)+cols-1)//cols
S=Image.new('RGB',(cols*(w+8),rows*(h+8)),(20,20,20)); d=ImageDraw.Draw(S); font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',22)
for i,f in enumerate(files):
    im=Image.open(f).convert('RGB').resize((w,h)); x=(i%cols)*(w+8); y=(i//cols)*(h+8); S.paste(im,(x,y))
    for gy in (250,1500): d.line([x,y+gy*sc,x+w,y+gy*sc],fill=(0,255,255),width=2)
    d.rectangle([x+950*sc,y+1050*sc,x+w-1,y+1500*sc],outline=(255,0,255),width=2)
    lab=os.path.basename(f).replace('.jpg',''); d.rectangle([x,y,x+110,y+28],fill=(0,0,0)); d.text((x+5,y+3),lab,fill=(255,230,0),font=font)
S.save(out,quality=85); print(out,S.size)
