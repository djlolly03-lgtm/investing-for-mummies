"""green-screen Santa -> santa/NNN.png (RGBA); hat -> hat.png"""
import cv2,os,numpy as np
def key(im):
    f=im.astype(np.float32);b,g,r=f[...,0],f[...,1],f[...,2]
    d=g-np.maximum(r,b); a=1-np.clip((d-18)/70,0,1)
    a=cv2.erode(a,np.ones((3,3)),iterations=1); a=cv2.GaussianBlur(a,(0,0),.8)
    f[...,1]=np.minimum(g,np.maximum(r,b)*1.02)
    return np.dstack([f,a*255]).clip(0,255).astype(np.uint8)
h=key(cv2.imread('../flow/hat_green.jpg')); ys,xs=np.where(h[...,3]>40); h=h[ys.min():ys.max()+1,xs.min():xs.max()+1]
s=900/h.shape[1]; h=cv2.resize(h,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); cv2.imwrite('hat.png',h); print('hat',h.shape)
os.makedirs('santa',exist_ok=True); c=cv2.VideoCapture('../flow/greensanta.mp4'); i=0
while True:
    ok,f=c.read()
    if not ok: break
    cv2.imwrite(f'santa/{i:03d}.png',key(f)); i+=1
print(i)
bg=np.full((h.shape[0]+40,940,3),(90,60,40),np.uint8); a=h[...,3:]/255.; bg[20:20+h.shape[0],20:920]=bg[20:20+h.shape[0],20:920]*(1-a)+h[...,:3]*a
s=cv2.resize(cv2.imread('santa/040.png',-1),None,fx=.45,fy=.45); a=s[...,3:]/255.; b2=(np.full(s.shape[:2]+(3,),(90,60,40),np.uint8)*(1-a)+s[...,:3]*a).astype(np.uint8)
H=max(bg.shape[0],b2.shape[0]); cv2.imwrite('../work/key.jpg',np.hstack([cv2.copyMakeBorder(x,0,H-x.shape[0],0,0,cv2.BORDER_CONSTANT) for x in(bg,b2)]))
