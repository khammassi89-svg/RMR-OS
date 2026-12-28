# build.py ends|clip <name> | mouths : turn the raw clips of one host into web files in out/. Order: see README.md
import sys,json,cv2,numpy as np,subprocess,os
from scipy.ndimage import gaussian_filter1d
from flat import bgfield
TONE=195   # fabric tone every clip is matched to
CL=['idle','greet','talkA','talkB','talkC','talk1'];os.makedirs('out',exist_ok=True)
RIG=[33,133,362,263,6,197,195,5,4,2,98,327,127,356,234,454,93,323,132,361]
P3={n:np.load(n+'.npy') for n in CL};P={n:p[:,:,:2].copy() for n,p in P3.items()}
ref=np.median(P['talkC'],0)                      # canonical face
def aff(src,dst):                                # least-squares affine
    A=np.c_[src,np.ones(len(src))];return np.linalg.lstsq(A,dst,rcond=None)[0].T
def track(n):
    M=np.array([aff(ref[RIG],p[RIG]) for p in P[n]]);return gaussian_filter1d(M,.8,axis=0,mode='nearest')
GX,GY=np.meshgrid(np.arange(1080,dtype=np.float32),np.arange(1920,dtype=np.float32))
def pitch(p): v=p[:,152]-p[:,10];return np.degrees(np.arctan2(v[:,2],v[:,1]))
level=np.median(pitch(P3['idle']))
def frames(path):
    c=cv2.VideoCapture(path)
    while True:
        ok,f=c.read()
        if not ok:return
        yield f
def crown(f,a,bow):
    """the cut-out sometimes misses the white crown inside the black agal: put it back"""
    y,x=np.where(f[:260,330:760].max(2)<60)
    if len(x)<800 or bow>14:return a
    l,r=np.percentile(x,[1,99])+330;top=np.percentile(y,1);w=r-l;e=((GX[:300]-(l+r)/2)/(.335*w))**2+((GY[:300]-(top+.12*w))/(.215*w))**2
    a[:300]=np.maximum(a[:300],np.clip((1.06-e)/.12,0,1)*np.clip((14-bow)/4,0,1));return a
def cleaned(n):
    """cut the person out, put them on pure white with their floor shadow, and give white fabric an even, solid tone"""
    B=np.array([cv2.resize(bgfield(f[::4,::4].astype(np.float32)),(270,480)) for i,f in enumerate(frames(n+'.mp4')) if i%4==0],np.float32)
    B=gaussian_filter1d(B,3,axis=0,mode='nearest');bow=gaussian_filter1d(np.abs(pitch(P3[n])-level),2)
    first=next(frames(n+'.mp4')).astype(np.float32);hi=np.percentile(first[300:900,420:680].mean(2),97);r=np.median(first[700:1500,480:600])/hi*.93;depth=np.log(TONE/255)/np.log(r)
    floor=np.clip((GY-1700)/80,0,1)[...,None]
    for i,(f,a) in enumerate(zip(frames(n+'.mp4'),frames('matte_'+n+'.mkv') if os.path.exists('matte_'+n+'.mkv') else frames(n+'.mp4'))):
        k=min(i/4,len(B)-1);j=int(k);b=B[j]*(1-k+j)+B[min(j+1,len(B)-1)]*(k-j);f=f.astype(np.float32)
        flat=np.clip(f/(cv2.resize(b.astype(np.float32),(1080,1920))*.975),0,1);dark=np.clip((.93-cv2.GaussianBlur(flat.mean(2),(0,0),.8))/.07,0,1)*(1-floor[...,0])   # clearly darker than the backdrop: part of the person
        out=1-(1-flat)*floor        # white, with the shadow under the feet
        a=np.maximum(crown(f,a[...,0].astype(np.float32)/255,bow[i]),dark)[...,None] if os.path.exists('matte_'+n+'.mkv') else 1
        g=f/255;mx=g.max(2);sat=(mx-g.min(2))/np.maximum(mx,.01);w=np.clip((.16-sat)/.08,0,1)*np.clip((mx-.45)/.25,0,1);w=cv2.GaussianBlur(w,(0,0),1.2)[...,None]
        cloth=np.minimum(f.mean(2,keepdims=True)/hi*.93,.95)**depth;man=np.minimum(f*1.0/(hi/.93),1)*(1-w)+cloth*w
        yield (np.clip(man*a+out*(1-a),0,1)*255).astype(np.uint8)
# Every clip must begin and end in exactly the same pose: near its ends, bend the picture onto one shared frame.
def field(a,b):                                  # where each pixel of a is found in b
    g=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in(a,b)];d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setFinestScale(1)
    return cv2.GaussianBlur(np.clip(d.calc(g[0],g[1],None),-30,30),(0,0),5)
def ends(n):
    if not os.path.exists('fields_'+n+'.npy'):
        A=next(cleaned('idle'));L=None
        for i,f in enumerate(cleaned(n)):
            if i==0:F0=field(A,f)
            L=f
        np.save('fields_'+n+'.npy',np.array([F0,field(A,L)],np.float16))
    return np.load('fields_'+n+'.npy').astype(np.float32)
def share(i,N): e=lambda k:.5+.5*np.cos(np.pi*min(k/18,1));return e(i),e(N-1-i)
def moved(f,E,i,N):
    a,b=share(i,N)
    if a+b<.002:return f
    D=(E[0]*a+E[1]*b).astype(np.float32);return cv2.remap(f,GX+D[...,0],GY+D[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
if sys.argv[1]=='ends': ends(sys.argv[2]);sys.exit()
for n in CL:
    E=ends(n);N=len(P[n])
    for i in range(N):
        a,b=share(i,N)
        if a+b>.002: y,x=P[n][i,:,1].astype(int),P[n][i,:,0].astype(int);P[n][i]-=E[0][y,x]*a+E[1][y,x]*b
eye=np.linalg.norm(ref[33]-ref[263])
SC=2;c=(ref[13]+ref[14])/2;BW,BH=int(eye*1.55),int(eye*1.35);ox,oy=c[0]-BW/2,c[1]-BH*.44
cell=(BW*SC,BH*SC)
def feats(n):
    p=P[n];e=np.linalg.norm(p[:,33]-p[:,263],axis=1);return np.c_[np.linalg.norm(p[:,13]-p[:,14],axis=1)/e,np.linalg.norm(p[:,61]-p[:,291],axis=1)/e]
if sys.argv[1]=='clip':
    n=sys.argv[2];k=0;m=[]
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-an','-c:v','libx264','-preset','slow','-crf','20','-profile:v','high','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-g','24','-movflags','+faststart','out/'+n+'.mp4'],stdin=subprocess.PIPE)
    E=ends(n);N=len(P[n])
    for i,f in enumerate(cleaned(n)): f=moved(f,E,i,N);q.stdin.write(f.tobytes());k+=1;m.append(np.median(f[700:1500,480:600]))
    q.stdin.close();q.wait();print(n,k,os.path.getsize('out/'+n+'.mp4')//1024,'KB fabric',m[0],m[-1],'corner',f[1500,5])
if sys.argv[1]=='mouths':
    C=[]
    for n in ['talkA','talkB','talkC','talk1','idle']:
        f=feats(n);M=track(n)
        for i in range(2,len(f)-2):
            # only near-frontal frames, little residual motion blur
            dev=np.abs(M[i][:,:2]-np.eye(2)).sum();sp=np.linalg.norm(P[n][i+1,14]-P[n][i-1,14])/eye
            if dev<.16 and (n!='idle' or f[i,0]<.02): C.append((n,i,f[i,0],f[i,1],dev+sp*.6))
    X=np.array([[a[2]/.20,(a[3]-.50)/.24*.8] for a in C]);cost=np.array([a[4] for a in C])
    # closed mouth first, then spread over the space, preferring steady frontal frames
    cl=[i for i,a in enumerate(C) if a[2]<.008 and .60<a[3]<.68];pick=[min(cl,key=lambda i:cost[i])]
    while len(pick)<40:
        d=np.min(np.linalg.norm(X[:,None]-X[pick][None],axis=2),1);cand=np.where(d>.72*d.max())[0];pick.append(cand[np.argmin(cost[cand])])
    pick=pick[:1]+sorted(pick[1:],key=lambda i:C[i][2]);cols=8
    AT=np.zeros((cell[1]*5,cell[0]*cols,4),np.uint8);info=[]
    yy,xx=np.mgrid[0:cell[1],0:cell[0]];u=(xx/cell[0]-.5)*2;v=(yy/cell[1]-.44)
    v=np.where(v<0,v/.40,v/.50);r=(np.abs(u)**2.6+np.abs(v)**2.6)**(1/2.6);m=np.clip((1-r)/.30,0,1);m=m*m*(3-2*m)
    need={(C[i][0],C[i][1]) for i in pick};got={(n,j):f for n in {x[0] for x in need} for j,f in enumerate(frames('out/'+n+'.mp4')) if (n,j) in need}
    for k,i in enumerate(pick):
        n,j,op,wd,_=C[i];f=got[n,j];M=track(n)[j]
        S=np.array([[1/SC,0,ox],[0,1/SC,oy],[0,0,1]]);W=(np.vstack([M,[0,0,1]])@S)[:2]
        p=cv2.warpAffine(np.asarray(f),W,cell,flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP);y,x=divmod(k,cols)
        AT[y*cell[1]:(y+1)*cell[1],x*cell[0]:(x+1)*cell[0]]=np.dstack([p,(m*255).astype(np.uint8)]);info.append([round(float(op),3),round(float(wd),3)])
    cv2.imwrite('atlas.png',AT);cv2.imwrite('out/mouths.webp',AT,[cv2.IMWRITE_WEBP_QUALITY,92])
    J={'width':1080,'height':1920,'fps':24,'mouth':{'x':round(ox,2),'y':round(oy,2),'w':BW,'h':BH,'cellW':cell[0],'cellH':cell[1],'cols':cols,'shapes':info},'clips':{}}
    for n in CL[:-1]:   # the last clip only lends its mouth shapes
        M=track(n);bow=np.abs(pitch(P3[n])-level);w=gaussian_filter1d(np.clip((17-bow)/7,0,1),2)
        J['clips'][n]=[[round(float(v),5) for v in (*m[:,0],*m[:,1],*m[:,2],q)] for m,q in zip(M,w)]
        print(n,'dev',bow.max().round(2),'min weight',w.min().round(2))
    json.dump(J,open('out/host.json','w'),separators=(',',':'));print(len(C),'cands',info[:3],info[-3:],{f:os.path.getsize('out/'+f)//1024 for f in os.listdir('out')},cell)
