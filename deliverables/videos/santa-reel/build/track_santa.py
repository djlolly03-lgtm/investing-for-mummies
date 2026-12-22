"""usage: track_santa.py face s1 | matte apparently   -> face_s1.json (cx,cy,w,h,roll per file frame, smoothed) | matte/fNNNNN.png"""
import cv2,json,os,sys,numpy as np
TL=json.load(open('tl.json'))
def smooth(a,s):
    k=np.exp(-np.arange(-9,10)**2/(2*s*s));k/=k.sum()
    return np.stack([np.convolve(np.pad(a[:,i],9,'edge'),k,'valid') for i in range(a.shape[1])],1)
if sys.argv[1]=='face':
    k=sys.argv[2]; yn=cv2.FaceDetectorYN.create(os.path.expanduser("~/.claude/skills/effects/models/yunet.onnx"),"",(540,960),.6,.3,20)
    c=cv2.VideoCapture(f'seg/{k}_1080.mp4');rows=[];last=None
    while True:
        ok,f=c.read()
        if not ok:break
        _,d=yn.detect(cv2.resize(f,(540,960)))
        if d is not None and last: d=[r for r in d if abs(r[0]*2+r[2]-last[0])<90 and abs(r[1]*2+r[3]-last[1])<90]   # no jumping to the mic / a pattern
        if d is not None and len(d):
            r=max(d,key=lambda r:r[2]*r[3]);x,y,w,h=[float(v)*2 for v in r[:4]]
            # eye midpoint steadier than the box
            ex,ey=(r[4]+r[6]),(r[5]+r[7]); roll=float(np.degrees(np.arctan2(r[7]-r[5],r[6]-r[4])))
            last=[x+w/2,y+h/2,w,h,roll,float(ex),float(ey)]
        rows.append(last)
    first=next(r for r in rows if r);a=np.array([r or first for r in rows]);P=np.pad(a,((3,3),(0,0)),'edge');a=np.median(np.stack([P[i:i+len(a)] for i in range(7)]),0)
    s=smooth(a,1.6); s[:,2:4]=smooth(a[:,2:4],6)
    json.dump(s.round(2).tolist(),open(f'face_{k}.json','w')); print(k,len(a),np.median(a,0).round(1).tolist(),'max step',np.abs(np.diff(s,axis=0)).max(0).round(1)[[0,1,4,5,6]].tolist())
else:
    import mediapipe as mp
    from mediapipe.tasks import python as mpp
    from mediapipe.tasks.python import vision
    sg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=mpp.BaseOptions(model_asset_path=os.path.expanduser("~/.cache/reel-matting/selfie_multiclass_256x256.tflite")),output_confidence_masks=True,output_category_mask=False))
    os.makedirs('matte',exist_ok=True)
    sh=next(s for s in TL['shots'] if s['id']==sys.argv[2]);S=next(s for s in TL['segs'] if s['k']==sh['seg'])
    c=cv2.VideoCapture(f"seg/{S['src']}_1080.mp4");prev=None
    pos=-1
    for F in range(sh['f0'],sh['f1']):
        i=int(round((F-S['f0'])*TL['sp']))+S['off']
        while pos<i:ok,f=c.read();pos+=1
        if not ok:break
        a=1-sg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(f,cv2.COLOR_BGR2RGB))).confidence_masks[0].numpy_view().astype(np.float32).squeeze()
        a=np.clip((a-.3)/.4,0,1)
        if prev is not None:a=np.where(np.abs(a-prev)<.25,.5*a+.5*prev,a)
        prev=a
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
        a=cv2.ximgproc.guidedFilter(g,a,8,1e-3) if hasattr(cv2,'ximgproc') else cv2.GaussianBlur(a,(0,0),1.2)
        cv2.imwrite(f'matte/f{F:05d}.png',(np.clip(a,0,1)*255).astype(np.uint8))
    print(sys.argv[2],'matte',sh['f1']-sh['f0'])
