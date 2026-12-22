"""head_santa.py s3 -> head/fNNNNN.png (hair+face mask of a square crop) + head_s3.json {frame:[x0,y0,size, left,right]} ; left/right = hair edges along the hat line, in face-width units from the eyes"""
import cv2,json,os,sys,numpy as np,mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision
k=sys.argv[1];TL=json.load(open('tl.json'));S=next(s for s in TL['segs'] if s['k']==k);SH={s['id']:s for s in TL['shots']}
on=SH['real']['f0']+SH['real']['cues']['hat'];off=SH['rally']['f0']+20
sg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=mpp.BaseOptions(model_asset_path=os.path.expanduser("~/.cache/reel-matting/selfie_multiclass_256x256.tflite")),output_confidence_masks=True))
A=np.array(json.load(open(f'face_{S["src"]}.json')));c=cv2.VideoCapture(f'seg/{S["src"]}_1080.mp4');os.makedirs('head',exist_ok=True);R={}
pos=-1
for F in range(S['f0'],S['f0']+S['n']):
    i=int(round((F-S['f0'])*TL['sp']))+S['off']
    while pos<i:c.grab();pos+=1
    sh=next((s for s in TL['shots'] if s['f0']<=F<s['f1']),None)
    if sh is None or sh['layout']=='flow' or not(on<=F<off):continue
    f=c.retrieve()[1];cx,cy,fw,fh,roll,ex,ey=A[min(len(A)-1,i)]
    n=int(2.9*fw);x0=int(ex-n/2);y0=int(ey-n*.5);M=np.float32([[1,0,-x0],[0,1,-y0]])
    p=cv2.warpAffine(f,M,(n,n),borderMode=cv2.BORDER_REPLICATE)
    m=sg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(cv2.resize(p,(512,512)),cv2.COLOR_BGR2RGB))).confidence_masks
    h=np.clip(m[1].numpy_view().squeeze()+m[3].numpy_view().squeeze(),0,1);h=cv2.resize(h,(512,512));cv2.imwrite(f'head/f{F:05d}.png',(h*255).astype(np.uint8))
    r=np.radians(roll);u=np.array([np.cos(r),np.sin(r)]);up=np.array([np.sin(r),-np.cos(r)]);o=np.array([ex-x0,ey-y0])+up*.42*fh;q=512/n
    def edge(sg_):
        for t in np.arange(0,1.3,.01):
            x,y=(o+u*sg_*t*fw)*q
            if not(0<=int(x)<512 and 0<=int(y)<512) or h[int(y),int(x)]<.5:return t
        return 1.3
    R[F]=[x0,y0,n,-edge(-1),edge(1)]
json.dump(R,open(f'head_{k}.json','w'));v=np.array([r[3:] for r in R.values()]);print(k,len(R),'L/R median',np.median(v,0),'10-90%',np.percentile(v,[10,90],0).tolist())
