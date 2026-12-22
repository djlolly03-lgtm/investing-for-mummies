import numpy as np, wave
r=48000;t=np.arange(int(r*.9))/r;o=np.zeros_like(t);g=np.random.RandomState(1)
for h,a in ((0,1),(.12,.6),(.24,.85),(.36,.5),(.48,.35)):
    for _ in range(26):
        f=g.uniform(4200,11500);d=h+g.uniform(0,.018);u=t-d;o+=a*g.uniform(.3,1)*np.where(u>0,np.sin(6.283*f*u)*np.exp(-np.maximum(u,0)*g.uniform(14,30)),0)
o*=.8/abs(o).max();w=wave.open('jingle.wav','wb');w.setparams((1,2,r,0,'NONE',''));w.writeframes((o*32767).astype('<i2').tobytes())
