"""Drop s10, two sentences, and cap pauses at 0.45 s; remap word_times. Always works from raw/orig."""
import json,re,soundfile as sf,numpy as np
from sil import sil
WT=json.load(open('raw/orig/word_times.json'));SC=json.load(open('raw/orig/script.json'))
DROP={'s04':'نقلها المقريزي وصدّرها بكلمة: يُقال.','s11':'ومن مات منهم ولا وارث له، ورثه رفاقه في الجامع، ونُقش ذلك على حجرٍ عند الباب.'}
CAP=.45;out=[];W={}
for s in SC:
    i=s['id']
    if i=='s10':continue
    if s.get('kind'):out.append(s);continue
    p=f'raw/orig/{i}.wav';a,r=sf.read(p);d=len(a)/r;S,_=sil(p);w=WT[i];cut=[]
    if i in DROP:
        t=s['text'].split();q=DROP[i].split();k=next(k for k in range(len(t)) if t[k:k+len(q)]==q);assert len(t)==len(w),(len(t),len(w))
        def gap(k):  # middle of the silence closest to word k's start
            c=w[k][1];return min(((x+y)/2 for x,y in S),key=lambda m:abs(m-c))
        cut.append((gap(k),gap(k+len(q))));print(i,'cut',cut,w[k][0],w[k+len(q)][0],w[k][1],w[k+len(q)][1])
        s=dict(s,text=' '.join(t[:k]+t[k+len(q):]));w=w[:k]+w[k+len(q):]
    for x,y in S:
        cap=.12 if x<.05 or y>d-.05 else CAP
        if y-x>cap and not any(c0<=x<=c1 or c0<=y<=c1 for c0,c1 in cut):
            m=(x+y)/2;e=(y-x-cap)/2;cut.append((0,y-cap) if x<.05 else (x+cap,d) if y>d-.05 else (m-e,m+e))
    cut.sort();keep=[];t0=0
    for c0,c1 in cut:keep.append((t0,c0));t0=c1
    keep.append((t0,d));f=int(.008*r);P=[]
    for x,y in keep:
        z=a[int(x*r):int(y*r)].copy()
        if len(z)<2*f:continue
        g=np.linspace(0,1,f);z[:f]=(z[:f].T*g).T;z[-f:]=(z[-f:].T*g[::-1]).T;P.append(z)
    b=np.concatenate(P);sf.write(f'hf/assets/audio/{i}.wav',b,r)
    mp=lambda t:t-sum(min(max(t-c0,0),c1-c0) for c0,c1 in cut)
    W[i]=[[q0,round(mp(x),3),round(mp(y),3)] for q0,x,y in w];out.append(s);print(i,round(d,1),round(len(b)/r,1),W[i][-1])
json.dump(out,open('artifacts/script.json','w'),ensure_ascii=False,indent=0);json.dump(W,open('artifacts/word_times.json','w'),ensure_ascii=False)
