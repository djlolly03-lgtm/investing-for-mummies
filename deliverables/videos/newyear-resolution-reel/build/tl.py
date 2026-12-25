#!/usr/bin/env /usr/bin/python3
"""Timeline for the IFM New Year resolution reel. pieces.json (take seconds + words per piece) -> tl.json + tl.js
Piece = one continuous range of one take, cut right at her voice. Speech runs SP x faster (pitch kept)."""
import json,re
FPS=30; SP=1.08
CONV=dict(a=3.0,b=14.1,c=30.3,d=0.7,e=17.3,f=2.5,g=23.8)      # where each converted file starts in its take
# zoom per piece: (z0,z1) eased over the piece; back = needs the behind-her layer + matte
Z=dict(p1=(1.0,1.0),p1b=(1.02,1.05),p2=(1.12,1.14),p3a=(1.0,1.01),p3=(1.01,1.04),p3c=(1.04,1.05),p5b=(1.04,1.05),p4=(1.04,1.06),p5=(1.0,1.05),p6=(1.0,1.0),p7=(1.0,1.0),p7b=(1.0,1.0),p7c=(1.0,1.0),p7d=(1.0,1.0),p8=(1.0,1.0),p9=(1.0,1.02),p10=(1.10,1.13),p11=(1.0,1.03))
BACK={"p3","p3c","p5b","p4","p5","p6","p7","p7b","p7c","p7d","p8","p9","p10"}
NOCAP={"p1","p1b","p3c","p4","p6","p7","p7b","p7c","p7d","p10"}                                               # a graphic carries these words
KEY=set("""done resolutions don't work one new skill every year habit exciting growing overthink everything talk ourselves
motto simple just do it commit life good start send favourite overthinker tell try""".split())
FIX={"Year's":"Year’s","I'm":"I’m","I've":"I’ve","don't":"don’t","let's":"let’s","that's":"that’s","what's":"what’s","you're":"you’re"}
P=json.load(open('pieces.json')); segs=[]; caps=[]; cue={}; f=0
for p in P:
    n=round((p['b']-p['a'])/SP*FPS); k=p['k']
    W=[[FIX.get(w,w),f+s/SP*FPS,f+e/SP*FPS] for w,s,e in p['words'] if not (w.lower().strip('.,')=='you' and k in('p1','p3a','p3c'))]
    if k=='p9': W.insert(6,["just",W[6][1]-5,W[6][1]])          # she says "just don't overthink"; whisper dropped the "just"
    segs.append(dict(k=k,seg=p['seg'],f0=f,n=n,off=round((p['a']-CONV[p['seg']])*FPS),z=Z[k],back=k in BACK))
    for w,s,e in W: cue[f"{k}.{re.sub('[^a-z]','',w.lower().replace('’',''))}"]=round(s)
    if k not in NOCAP:
        # caption cards: 2-3 words, break at punctuation
        card=[]
        def flush():
            global card
            if not card: return
            html=' '.join(f"<b>{w}</b>" if re.sub('[^a-z]','',w.lower().replace('’','')) in KEY else w for w,_,_ in card)
            caps.append(dict(f0=round(card[0][1]),f1=round(card[-1][2]),html=html,k=k)); card=[]
        for w in W:
            card.append(w)
            if len(card)==3 or w[0][-1] in ',.?!' : flush()
        flush()
    f+=n
# a card stays up until the next one in the same piece (max 12 frames of hold), and never past its piece
for i,c in enumerate(caps):
    end=next(s['f0']+s['n'] for s in segs if s['k']==c['k'])
    nx=caps[i+1]['f0'] if i+1<len(caps) and caps[i+1]['k']==c['k'] else end
    c['f1']=min(max(c['f1'],min(nx,c['f1']+12)),nx,end)
# skill-card window: captions off while the labels carry the words
caps=[c for c in caps if not (c['k']=='p3' and cue['p3.learn']-2<=c['f0'])]     # "1 new skill every year" tag carries these
caps=[c for c in caps if not (c['k']=='p9' and c['f0']>=cue['p9.do']-8)]           # JUST DO IT slam
cue['mindA']=cue['p6.we']-2; cue['mindB']=cue['p9.dont']-1
cue['rip']=round((4.80-4.25)/SP*FPS)
END=54
TL=dict(fps=FPS,sp=SP,segs=segs,caps=caps,cue=cue,speech=f,end=dict(f0=f,n=END),total=f+END)
json.dump(TL,open('tl.json','w'),indent=1); open('tl.js','w').write('window.TL='+json.dumps(TL)+';')
print('speech',f/30,'total',(f+END)/30,'frames',f+END)
for s in segs: print(s['k'],s['f0'],s['n'])
for c in caps: print(c['f0'],c['f1'],c['html'])
print({k:v for k,v in cue.items() if k.split('.')[0] in('p1','p1b','p3','p3a','p3c','p2','p5','p5b','p8')})
