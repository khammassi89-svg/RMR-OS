"""flick.py slug[,slug] : single- or double-frame flickers at every joint of a finished cut (frame far from both neighbours, neighbours close)"""
import json,subprocess,sys,os,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
def fr(f,t0,n):
    b=subprocess.run(['ffmpeg','-v','error','-ss',f'{max(0,t0):.3f}','-i',f,'-frames:v',str(n),'-vf','scale=160:90','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout; return np.frombuffer(b,np.uint8).reshape(-1,90,160).astype(float)
def job(a):
    s,y=a; f=f'/home/user/OpenMontage/projects/{s}-doc/renders/{s}{y}.mp4'
    if not os.path.exists(f): return f'{s}{y} missing'
    js=set()
    for g in(f'{s}.segs.json',f'{s}.segs1.json'):
        if os.path.exists(g): js|={round(x[2]*30)/30 for x in json.load(open(g))[:-1]}
    o=[]
    for t in sorted(js):
        x=fr(f,t-14/30,28); d=lambda i,j:np.abs(x[i]-x[j]).mean(); best=(0,)
        for k in(1,2,3):
            for i in range(1,len(x)-k):
                v=min(d(i-1,i),d(i+k-1,i+k))-d(i-1,i+k)
                if v>best[0]: best=(round(float(v),1),k,round(t-14/30+i/30,2))
        if best[0]>1: o.append((round(t,2),best))
    return f'{s}{y} joints {len(js)} flickers {o}'
if __name__=='__main__':
    with T(3) as e:
        for r in e.map(job,[(s,y) for s in sys.argv[1].split(',') for y in('','_tiktok')]): print(r,flush=True)
