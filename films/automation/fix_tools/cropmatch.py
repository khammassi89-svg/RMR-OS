"""cropmatch.py slug idx : find in-point AND crop of a clip in the old render, then regrade it."""
import sys,json,os,re,subprocess,numpy as np,cv2
s,i=sys.argv[1],int(sys.argv[2]); P=f'/home/user/OpenMontage/projects/{s}-doc'; D=json.load(open(s+'.old.json')); F=json.load(open(s+'.fin.json')); x=D['shots'][i]
v=[v for v in D['vids'] if v['file']==x['file'] and v['key']==x['key'] and v['st']<=x['start']+.05 and v['en']>=x['end']-.05][0]; nm=os.path.basename(v['file'])[:-4]; pid=re.match(r'p(\d+)',nm)[1]
need=max([v['ms']+v['en']-v['st']]+[z['ms']+z['en']-z['st'] for z in F['vids'] if z['file']==v['file']])+.3; src=f'{P}/assets/pixabay/{pid}.mp4'
W,H=96,54; BW,BH=384,216
def rd(c,w,h): b=subprocess.run(c,capture_output=True).stdout; return np.frombuffer(b,np.uint8)[:len(b)//(w*h)*w*h].reshape(-1,h,w).astype(np.float32)
def hp(a):
    a=a-cv2.blur(a,(15,15)); a=a[3:32,14:94].ravel(); a=a-a.mean(); return a/(np.linalg.norm(a)+1e-3)
a,b=x['start']+.35,x['end']-.75; ts=[a+(b-a)*q for q in(.15,.5,.9)]; off=[v['ms']+t-v['st'] for t in ts]
old=[hp(rd(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',f'/home/user/old/{s}.mp4','-frames:v','1','-vf',f'scale={W}:{H}','-pix_fmt','gray','-f','rawvideo','-'],W,H)[0]) for t in ts]
S=rd(['ffmpeg','-v','error','-i',src,'-vf',f'fps=4,scale={BW}:{BH}:force_original_aspect_ratio=increase,crop={BW}:{BH}','-pix_fmt','gray','-f','rawvideo','-'],BW,BH); best=(-9,)
def sc(x0,y0,w):
    X,Y=int(x0*BW),int(y0*BH); R=[hp(cv2.resize(f[Y:Y+int(w*BH),X:X+int(w*BW)],(W,H),interpolation=cv2.INTER_AREA)) for f in S]
    r=(-9,)
    for k in range(len(R)):
        j=[k+round(o*4) for o in off]
        if j[-1]>=len(R): break
        c=float(np.mean([old[q]@R[j[q]] for q in range(3)])); r=max(r,(c,k/4))
    return r
for w in(1,.9,.8,.7,.6,.5):
    for gx in ((0,) if w==1 else (0,.25,.5,.75,1)):
        for gy in ((0,) if w==1 else (0,.25,.5,.75,1)):
            r=sc(gx*(1-w),gy*(1-w),w); best=max(best,(*r,gx*(1-w),gy*(1-w),w))
c,ss,x0,y0,w=best; b0=best
for w2 in(w-.05,w-.025,w,w+.025,w+.05):
    if not .4<w2<=1: continue
    for dx in(-.06,-.03,0,.03,.06):
        for dy in(-.06,-.03,0,.03,.06):
            X,Y=min(max(0,x0+dx),1-w2),min(max(0,y0+dy),1-w2); r=sc(X,Y,w2); best=max(best,(*r,X,Y,w2))
c,ss,x0,y0,w=best; print(s,i,nm,'corr %.2f in %.2f crop %.2f %.2f %.2f'%best,'need %.1f'%need,flush=True)
G="eq=saturation=0.88:contrast=1.04,colorbalance=rs=0.05:gs=0.01:bs=-0.06:rm=0.04:bm=-0.04,vignette=PI/5"; o=f'{P}/hf/assets/video/{nm}.mp4'
if c>.3: subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-ss',str(ss),'-i',src,'-t',f'{max(10,need+.3):.2f}','-an','-vf',f'fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,crop=iw*{w:.4f}:ih*{w:.4f}:iw*{x0:.4f}:ih*{y0:.4f},scale=1920:1080,{G}','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',o+'.t.mp4'],check=True); os.replace(o+'.t.mp4',o)
