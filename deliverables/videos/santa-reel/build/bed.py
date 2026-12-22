"""music bed: Christmas Rush, one on-beat loop so it stays loud through the dance, sleigh bells on every beat -> bed.wav"""
import subprocess,json,wave,numpy as np
R=48000;TL=json.load(open('tl.json'));tot=TL['total']/30
x=np.frombuffer(subprocess.run(['/opt/homebrew/bin/ffmpeg','-v','error','-i','../music_rush.mp3','-ac','1','-ar',str(R),'-f','s16le','-'],capture_output=True).stdout,'<i2')/32768.
B=60/90;P=.66
y=x[:int(tot*R)].copy()          # short enough to run without a loop
y=np.pad(y,(0,int(tot*R)-len(y)))
g=np.random.RandomState(3);F=g.uniform(5200,12500,40);A=g.uniform(.3,1,40)
def shake(L):
    t=np.arange(int(L*R))/R;o=np.zeros_like(t)
    for q,a in zip(F,A):o+=a*np.sin(6.283*q*t+g.uniform(0,6))*np.exp(-t*g.uniform(16,34))*np.minimum(1,t/.004)
    return o/abs(o).max()
b=np.zeros(int(tot*R)+R);k=0;t=P%(B/2)
while t<tot-2.0:
    i=int(t*R);v=1. if k%2 else .45;h=shake(.3)*v;b[i:i+len(h)]+=h;k+=1;t+=B/2
y=y+.085*b[:len(y)];y*=.9/abs(y).max()
o=wave.open('bed.wav','wb');o.setparams((1,2,R,0,'NONE',''));o.writeframes((y*32767).astype('<i2').tobytes())
