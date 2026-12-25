#!/usr/bin/env /usr/bin/python3
"""Compose the New Year reel.  comp.py part f0 f1 out.mp4 | still F out.jpg | audio mix.wav
video piece -> zoom -> [behind-her layer through a person matte] -> front overlay."""
import cv2,json,os,sys,subprocess,numpy as np,wave
TL=json.load(open('tl.json')); W,H=1080,1920; SP=TL['sp']; Q=TL['cue']; FF='/opt/homebrew/bin/ffmpeg'
CX,CY=600,640                                              # zoom about her face
io=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
def seg_at(F): return next((s for s in TL['segs'] if s['f0']<=F<s['f0']+s['n']),None)
def affine(s,F):
    t=(F-s['f0'])/max(1,s['n']-1); z=s['z'][0]+(s['z'][1]-s['z'][0])*t
    if s['f0']<=Q['rip']<s['f0']+s['n']: z*=1+.09*io((F-Q['rip']+1)/4)          # the one zoom: the rip
    M=np.float32([[.75*z,0,CX*(1-z)],[0,.75*z,CY*(1-z)]]); d=F-(Q['p10.start']-2)
    if 0<=d<9: M[0,2]+=14*np.sin(d*2.4)*(1-d/9); M[1,2]+=18*np.cos(d*2.9)*(1-d/9)      # START slam: a short shake
    return M
LUT=None
def grade(im):
    global LUT
    if LUT is None:
        x=np.arange(256)/255; y=x+0.035*np.sin(2*np.pi*(x-.5))*-1; LUT=(np.clip(y,0,1)*255+.5).astype(np.uint8)   # gentle S curve, no lift
    im=cv2.LUT(im,LUT); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(np.int16); hsv[...,1]=np.clip(hsv[...,1]*1.06,0,255)
    return cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR)
_sg=None;_prev=None
def matte(src,reset):
    """person alpha (float, source size /2.667 = 540x960)"""
    global _sg,_prev
    import mediapipe as mp
    from mediapipe.tasks import python as mpp
    from mediapipe.tasks.python import vision
    if _sg is None: _sg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=mpp.BaseOptions(model_asset_path=os.path.expanduser("~/.cache/reel-matting/selfie_multiclass_256x256.tflite")),output_confidence_masks=True,output_category_mask=False))
    f=cv2.resize(src,(540,960),interpolation=cv2.INTER_AREA)
    a=1-_sg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(f,cv2.COLOR_BGR2RGB))).confidence_masks[0].numpy_view().astype(np.float32).squeeze()
    a=cv2.resize(a,(540,960)); a=np.clip((a-.3)/.4,0,1)
    if _prev is not None and not reset: a=np.where(np.abs(a-_prev)<.25,.5*a+.5*_prev,a)
    _prev=a
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    return np.clip(cv2.ximgproc.guidedFilter(g,a,6,1e-3),0,1)
class Src:
    k=None
    def get(self,s,F):
        i=int(round((F-s['f0'])*SP))+s['off']; new=False
        if self.k!=s['k'] or i<self.i or i>self.i+60:
            self.k=s['k']; self.cap=cv2.VideoCapture(f"seg/{s['seg']}.mp4"); st=max(0,i-12); self.cap.set(cv2.CAP_PROP_POS_FRAMES,st); self.i=st-1; self.fr=None; new=True
        while self.i<i:
            if self.i<i-1: self.cap.grab()
            else:
                ok,f=self.cap.read(); self.fr=f if ok else self.fr
            self.i+=1
        return self.fr,new
def over(c,ov):
    if ov.shape[2]==3: return ov.copy()
    a=ov[...,3:].astype(np.float32)/255; return (c*(1-a)+ov[...,:3]*a).astype(np.uint8)
def frame(F,S):
    ov=cv2.imread(f"ov/f{F:05d}.png",-1)
    if F>=TL['end']['f0']: return ov[...,:3]
    s=seg_at(F); src,new=S.get(s,F); M=affine(s,F)
    c=grade(cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE))
    if s['back']:
        m=matte(src,new)                                     # every frame of these pieces, so the smoothing has no holes
        bk=cv2.imread(f"bk/f{F:05d}.png",-1)
        if bk is not None:
            if Q['mindA']<=F<Q['mindB']:                         # inside her head: she shrinks under the brain (anchored bottom centre)
                sc=1-.27*io((F-Q['mindA'])/10); M=M.copy(); M[:,:2]*=sc; M[:,2]=sc*M[:,2]+(1-sc)*np.float32([540,1920])
                c=grade(cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_AREA)); m=m.copy(); r=np.linspace(0,1,14,dtype=np.float32); m[:,:14]*=r; m[:,-14:]*=r[::-1]
            Mm=M.copy(); Mm[:,:2]*=1440/540
            pa=cv2.warpAffine(m,Mm,(W,H),flags=cv2.INTER_LINEAR)[...,None]
            c=(over(c.copy(),bk)*(1-pa)+c*pa).astype(np.uint8)
    if ov is not None: c=over(c,ov)
    return c
def audio(out):
    R=48000; tot=TL['total']/30; N=int(tot*R); v=np.zeros(N+R,np.float32)
    rd=lambda args:np.frombuffer(subprocess.run([FF,'-v','error',*args,'-ac','1','-ar',str(R),'-f','s16le','-'],capture_output=True).stdout,'<i2').astype(np.float32)/32768
    for s in TL['segs']:
        x=rd(['-i',f"pw/{s['k']}.wav",'-af',f"highpass=f=80,atempo={SP}"]); n=min(len(x),int(s['n']/30*R)); x=x[:n].copy()
        e=int(.012*R); x[:e]*=np.linspace(0,1,e); x[-e:]*=np.linspace(1,0,e); i=int(s['f0']/30*R); v[i:i+n]+=x
    v*=10**(-18/20)/max(1e-6,np.sqrt(np.mean(v[np.abs(v)>.01]**2)))            # voice RMS about -18 dBFS
    np.save('voice.npy',v[:N])
    m=rd(['-ss','4.77','-i','music.mp3','-af','equalizer=f=1800:t=q:w=0.6:g=-12,highshelf=f=7000:g=-3']) if os.path.exists('music.mp3') else np.zeros(N,np.float32)
    m*=10**(-18/20)/max(1e-6,np.sqrt(np.mean(m**2)))
    # a real ending: at the START slam jump to the track's own outro, so its final chord lands on the logo and rings out
    w=m[-13*R:-9*R]; ev=np.convolve(np.abs(w),np.ones(480)/480,'same'); hit=len(m)-13*R+int(np.argmax(ev[2400:]-ev[:-2400]))+1200
    ts=int((Q['p10.start']+4)/30*R); te=int((TL['end']['f0']+2)/30*R); src=hit-(te-ts); x=int(.06*R); body=m[:ts+x].copy(); tail=m[src:src+N-ts].copy()*1.5
    body[-x:]*=np.linspace(1,0,x); tail[:x]*=np.linspace(0,1,x); mm=np.zeros(N,np.float32); mm[:ts+x]=body; mm[ts:ts+len(tail)]+=tail; m=mm; print('music outro: hit at',hit/R,'splice',ts/R,'chord lands',te/R)
    # duck under speech: envelope of the voice
    env=np.sqrt(np.convolve(v[:N]**2,np.ones(4800)/4800,'same')); duck=np.clip(env/0.03,0,1); duck=np.convolve(duck,np.ones(9600)/9600,'same')
    g=10**(-7/20)-(10**(-7/20)-10**(-21/20))*duck; g[te:]=10**(-5/20); g[-int(1.1*R):]*=np.linspace(1,0,int(1.1*R))**1.5; mix=v[:N]+m*g
    X=os.path.expanduser("~/.claude/skills/ghost-editor/library/sfx/")
    for name,fr,vol in SFX():
        x=rd(['-i',X+name+'.wav']); i=int(max(0,fr)/30*R); n=min(len(x),N-i)
        if n>0: mix[i:i+n]+=x[:n]*vol/max(1e-6,np.abs(x).max())
    mix=np.tanh(mix*1.5)/1.5; mix*=.93/np.abs(mix).max()
    o=wave.open(out,'wb'); o.setparams((1,2,R,0,'NONE','')); o.writeframes((mix*32767).astype('<i2').tobytes())
def F0c(k): return next(s['f0'] for s in TL['segs'] if s['k']==k)
def SFX():
    f0=lambda k:next(s['f0'] for s in TL['segs'] if s['k']==k); p7=f0('p7'); p8=f0('p8'); e=TL['end']['f0']
    L=[("impact-2",3,.22),("impact-1",Q['rip'],.36),("whoosh-2",Q['rip']-3,.22),("pop-2",Q['p1b.making']-1,.22),
       ("marker-scribble",F0c("p2")+4,.12),("marker-scribble",F0c("p2")+10,.12),("marker-scribble",F0c("p2")+16,.12),("pop-1",Q['p3.learn']-2,.26),("whoosh-2",Q['p3c.diving']-6,.07),
       ("whoosh-2",Q['mindA']-4,.16),("pop-2",p7,.2),("pop-1",F0c("p7b"),.2),("pop-3",F0c("p7c"),.2),("pop-2",F0c("p7d"),.2)]
    L+=[("pop-1",p8+26+7*i,.06) for i in range(9)]
    L+=[("whoosh-1",Q['p9.dont']-7,.12),("impact-1",Q['mindB']-2,.13),("pop-2",Q['p9.just']-3,.12),("impact-2",Q['p9.it']+5,.3),
        ("marker-scribble",Q['p10.life']+2,.2),("marker-scribble",Q['p10.it']+1,.2),("whoosh-2",Q['p10.just']-2,.1),("impact-2",Q['p10.start']+5,.3),("ding-1",Q['p10.start']+9,.16),("send-swoosh",f0("p11")-6,.08),("tech-notification-2",Q["p11.and"]+3,.1),("cc0-swell-short",e-12,.1)]
    return L
if __name__=='__main__':
    if sys.argv[1]=='audio': audio(sys.argv[2])
    elif sys.argv[1]=='still':
        F=int(sys.argv[2]); S=Src(); cv2.imwrite(sys.argv[3],frame(F,S))
    else:
        f0,f1=int(sys.argv[2]),int(sys.argv[3]); S=Src()
        enc=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]],stdin=subprocess.PIPE)
        for F in range(f0,f1): enc.stdin.write(frame(F,S).tobytes())
        enc.stdin.close(); enc.wait(); print('part',f0,f1)
