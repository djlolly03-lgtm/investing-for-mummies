"""Pieces of the edit (take seconds) -> pw/<id>.wav + words per piece (faster-whisper on the slice) -> pieces.json"""
import json,subprocess,os
from faster_whisper import WhisperModel
FF='/opt/homebrew/bin/ffmpeg'
P=[("p1","a","9682",4.25,5.36),("p1b","a","9682",6.00,8.12),("p2","a","9682",8.35,9.40),("p3a","a","9682",9.87,10.50),("p3","a","9682",10.74,13.56),("p3c","a","9682",13.98,15.60),("p4","a","9682",16.52,17.65),("p5","b","9684",14.45,17.15),("p5b","b","9684",17.37,18.35),
   ("p6","c","9686",30.65,33.12),("p7","c","9686",33.56,34.73),("p7b","c","9686",35.03,36.09),("p7c","c","9686",36.33,37.88),("p7d","c","9686",38.34,40.36),("p8","d","9687",1.6,4.92),("p9","e","9688",17.70,21.40),
   ("p10","f","9689",2.85,8.98),("p11","g","9691",24.18,29.30)]
os.makedirs('pw',exist_ok=True); m=WhisperModel("medium.en",device="cpu",compute_type="int8"); out=[]
for k,seg,take,a,b in P:
    subprocess.run([FF,'-nostdin','-v','error','-y','-ss',str(a),'-t',str(b-a),'-i',f'../raw/IMG_{take}.MOV','-vn','-ac','1','-ar','48000',f'pw/{k}.wav'],check=True)
    segs,_=m.transcribe(f'pw/{k}.wav',language='en',beam_size=5,word_timestamps=True,initial_prompt="New Year's resolutions, diving, mahjong, Canva, overthinker.")
    w=[[x.word.strip(),round(x.start,2),round(x.end,2)] for s in segs for x in s.words]
    out.append(dict(k=k,seg=seg,take=take,a=a,b=b,words=w)); print(k,b-a,' '.join(f"{t}@{s}" for t,s,e in w),flush=True)
json.dump(out,open('pieces.json','w'),indent=1)
