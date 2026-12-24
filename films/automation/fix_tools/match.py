"""match.py <slug> <old.json> <film.mp4> shotIdx... : rebuild the graded clips of those shots with the in-point used in the old render.
Writes hf/assets/video/<name>.mp4 and prints corr per shot."""
import sys,os,json,re,subprocess,numpy as np,concurrent.futures as cf
s,oj,film=sys.argv[1:4]; P=f'/home/user/OpenMontage/projects/{s}-doc'; D=json.load(open(oj)); V={}
idx=[int(x) for x in sys.argv[4:]]
W,H=96,54
NEED={}
try:
    for z in json.load(open(f'/home/user/fix/{s}.fin.json'))['vids']: n_=os.path.basename(z['file'])[:-4]; NEED[n_]=max(NEED.get(n_,0),z['ms']+z['en']-z['st']+.3)
except FileNotFoundError: pass
def raw(cmd,n=None):
    b=subprocess.run(cmd,capture_output=True).stdout; return np.frombuffer(b,np.uint8)[:len(b)//(W*H)*W*H].reshape(-1,H,W).astype(np.float32)
def hp(a):
    a=a[:, 3:34, 14:94]   # above subtitles, right of the watermark
    from numpy.lib.stride_tricks import sliding_window_view as sw
    p=np.pad(a,((0,0),(4,4),(4,4)),mode='edge'); c=np.cumsum(np.cumsum(np.pad(p,((0,0),(1,0),(1,0))),1),2)
    m=(c[:,9:,9:]-c[:,:-9,9:]-c[:,9:,:-9]+c[:,:-9,:-9])/81
    a=(a-m).reshape(len(a),-1); a=a-a.mean(1,keepdims=True); return a/(np.linalg.norm(a,axis=1,keepdims=True)+1e-3)
def frame(t): return raw(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',film,'-frames:v','1','-vf',f'scale={W}:{H}','-pix_fmt','gray','-f','rawvideo','-'])
def src(f,fps,ss=0,dur=None):
    c=['ffmpeg','-v','error']+(['-ss',f'{ss:.3f}'] if ss else [])+(['-t',str(dur)] if dur else [])+['-i',f,'-vf',f'fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}','-pix_fmt','gray','-f','rawvideo','-']; return raw(c)
vid=[v for v in D['vids']]
def shot2v(i):
    x=D['shots'][i]; c=[v for v in vid if v['file']==x['file'] and v['key']==x['key'] and v['st']<=x['start']+.05 and v['en']>=x['end']-.05]; return c[0]
def one(i):
    x=D['shots'][i]
    if x['kind']!='v': return f'{i} {x["kind"]}'
    v=shot2v(i); name=os.path.basename(v['file'])[:-4]; out=f'{P}/hf/assets/video/{name}.mp4'
    if os.path.exists(out) and os.path.getsize(out)>50000: return f'{i} {name} have'
    a,b=x['start']+.35,x['end']-.75; ts=[a+(b-a)*q for q in(.25,.5,.85)]; F=np.concatenate([hp(frame(t)) for t in ts]); off=[v['ms']+t-v['st'] for t in ts]; need=max(v['ms']+v['en']-v['st']+.3, NEED.get(name,0))
    m=re.match(r'p(\d+)',name)
    if m:
        f=f'{P}/assets/pixabay/{m.group(1)}.mp4'; S=hp(src(f,5)); best=(-9,0)
        for k in range(len(S)):
            j=[k+round(o*5) for o in off]
            if j[-1]>=len(S) or (k and k+(need-.3)*5>len(S)): break
            c=float(np.mean([F[q]@S[j[q]] for q in range(3)]));
            if c>best[0]: best=(c,k/5)
        if best[0]<0: return f'{i} {name} FAIL'
        s0=max(0,best[1]-.4); R=hp(src(f,30,s0,need+1.2)); b2=(-9,0)
        for k in range(0,26):
            j=[k+round(o*30) for o in off]
            if j[-1]>=len(R): break
            c=float(np.mean([F[q]@R[j[q]] for q in range(3)]))
            if c>b2[0]: b2=(c,s0+k/30)
        subprocess.run(['bash','media_prep.sh','grade',f,out,f'{b2[1]:.3f}',f'{max(10,need+.2):.2f}'],cwd=P,check=True); return f'{i} {name} in={b2[1]:.2f} corr={b2[0]:.2f}'
    png=None
    base=re.sub(r'^(ai|mg|fp|wm|ph)_','',name)
    for q in (name,base,re.sub(r'\d$','',base),re.sub(r'\d$','',name),'mg_'+base):
        for d in('assets/stills','assets/hf_images','assets/freepik','assets/photos','assets/wikimedia','assets/images'):
            for e in('.png','.jpg','.jpeg'):
                if os.path.exists(f'{P}/{d}/{q}{e}'): png=png or f'{P}/{d}/{q}{e}'
    if not png: return f'{i} {name} NO SOURCE'
    import cv2
    im=cv2.imread(png); h,w=im.shape[:2]; kk=max(1920/w,1080/h); sm=min(1,480/w); im2=cv2.cvtColor(cv2.resize(im,None,fx=sm,fy=sm,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    best=(-9,)
    for d in('in','out','left','right'):
        for sec in(9,10,12):
            if sec<need-.25: continue
            fr=[]
            for o in off:
                e=min(1,o/sec); z=kk*{'in':1+.12*e,'out':1.12-.12*e}.get(d,1.12); x=(w-1920/z)*{'left':1-e,'right':e}.get(d,.5); y=(h-1080/z)/2
                q=im2[int(y*sm):max(int(y*sm)+2,round((y+1080/z)*sm)),int(x*sm):round((x+1920/z)*sm)]; fr.append(cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA))
            R=hp(np.array(fr,np.float32)); c=float(np.mean([F[q]@R[q] for q in range(3)]))
            if c>best[0]: best=(c,None,d,sec)
    subprocess.run(['python','/home/user/OpenMontage/projects/zallaqa-doc/kenburns.py',png,out,best[2],str(best[3])],check=True)
    return f'{i} {name} {os.path.basename(png)} {best[2]}{best[3]} corr={best[0]:.2f}'
with cf.ThreadPoolExecutor(2) as ex:
    for r in ex.map(one,idx): print(s,r,flush=True)
