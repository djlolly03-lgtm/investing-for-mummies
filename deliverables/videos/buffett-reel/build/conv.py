"""iPhone HLG -> SDR 1080x1920 30fps for one range (tone curve from reel-factory/bin/hdr2sdr.py). usage: conv.py src a b out.mp4"""
import numpy as np,subprocess,sys
src,a,b,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
W,H=2160,3840;FF='/opt/homebrew/bin/ffmpeg'
A,B,C=0.17883277,0.28466892,0.55991073
M=np.array([[1.6605,-0.5876,-0.0728],[-0.1246,1.1329,-0.0083],[-0.0182,-0.1006,1.1187]],np.float32)
def hable(x):a,b,c,d,e,f=0.15,0.5,0.1,0.2,0.02,0.3;return ((x*(a*x+c*b)+d*e)/(x*(a*x+b)+d*f))-e/f
WN=hable(11.2)
code=np.arange(65536,dtype=np.float32)/65535
hlg=np.where(code<=0.5,(code**2)/3,(np.exp((code-C)/A)+B)/12).astype(np.float32)
lin=np.linspace(0,4,8192,dtype=np.float32)
y=hable(lin*8)/WN;y=np.clip(y,0,1);y=np.where(y<=0.0031308,12.92*y,1.055*y**(1/2.4)-0.055)
tone=(np.clip(y,0,1)*255+0.5).astype(np.uint8)
n_frames=round((b-a)*30)
dec=subprocess.Popen([FF,'-v','error','-ss',str(a),'-i',src,'-t',str(b-a+0.2),'-vf',f'fps=30,scale={W}:{H}:in_color_matrix=bt2020:in_range=tv:flags=bicubic,format=rgb48le','-f','rawvideo','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
n=W*H*6;k=0
while k<n_frames:
    buf=dec.stdout.read(n)
    if len(buf)<n: break
    l=np.clip(hlg[np.frombuffer(buf,dtype='<u2')].reshape(-1,3)@M.T,0,4)
    enc.stdin.write(tone[(l*(8191/4)).astype(np.int32)].tobytes());k+=1
enc.stdin.close();enc.wait();dec.kill();print(k,'of',n_frames,'frames ->',out)
