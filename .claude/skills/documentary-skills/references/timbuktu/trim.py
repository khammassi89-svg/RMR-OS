"""Shorten every inner silence longer than MAX s in the narration WAVs (keeps <sid>.full.wav)."""
import json,os,shutil,numpy as np,soundfile as sf
from sil import sil
MAX=.36;T=0
for s in json.load(open('artifacts/script.json')):
    if s.get('kind'):continue
    p=f"hf/assets/audio/{s['id']}.wav";b=p.replace('.wav','.full.wav')
    if not os.path.exists(b):shutil.copy(p,b)
    S,d=sil(b);a,r=sf.read(b);keep=[];pos=0
    for x,y in S:
        if y-x>MAX:
            m=(x+y)/2;c=(y-x-MAX)/2;keep.append(a[int(pos*r):int((m-c)*r)]);pos=m+c;T+=2*c
    keep.append(a[int(pos*r):]);sf.write(p,np.concatenate(keep),r)
print('cut',round(T,1))
