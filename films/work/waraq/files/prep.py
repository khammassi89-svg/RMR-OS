"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={i:(1,None) for i in open('artifacts/clips.txt').read().split()}
C|={'114864': (1, (0.05, 0.3, 0.66)), '118590': (1, (0.0, 0.0, 0.8)), '126368': (1, (0.15, 0.1, 0.7)), '172496': (1, None, 14), '367916': (1, (0.0, 0.12, 0.86), 14), '94003': (1, None), '28690': (1, None, 18)}
G={'suq': ('suq', (0.0, 0.0, 1)), 'dukkan': ('dukkan', (0.0, 0.0, 1)), 'diwan': ('diwan', (0.0, 0.0, 1)), 'maktaba': ('maktaba', (0.0, 0.0, 1)), 'bardi': ('bardi', (0.02, 0.02, 0.955)), 'samarqand': ('samarqand', (0.02, 0.02, 0.955)), 'mitraqa': ('mitraqa', (0.02, 0.02, 0.955)), 'khiraq': ('khiraq', (0.02, 0.02, 0.955)), 'ajin': ('ajin', (0.02, 0.02, 0.955)), 'munkhal': ('munkhal', (0.02, 0.02, 0.955)), 'jidar': ('jidar', (0.02, 0.02, 0.955)), 'saqil': ('saqil', (0.02, 0.02, 0.955)), 'mushaf': ('mushaf', (0.02, 0.02, 0.955)), 'shatiba': ('shatiba', (0.02, 0.02, 0.955)), 'riqq': ('riqq', (0.2, 0.1, 0.78)), 'riqq2': ('riqq', (0.62, 0.15, 0.36)), 'riqq3': ('riqq', (0.15, 0.15, 0.5)), 'matbaa': ('matbaa', (0.02, 0.05, 0.66)), 'matbaa2': ('matbaa', (0.25, 0.4, 0.55)), 'mushaf2': ('mushaf', (0.25, 0.05, 0.55)), 'mushaf3': ('mushaf', (0.1, 0.1, 0.7)), 'maktaba5': ('maktaba', (0.0, 0.1, 0.45)), 'bardi2': ('bardi', (0.12, 0.3, 0.5)), 'samarqand2': ('samarqand', (0.25, 0.1, 0.6)), 'samarqand3': ('samarqand', (0.1, 0.35, 0.6)), 'mitraqa2': ('mitraqa', (0.1, 0.1, 0.5)), 'khiraq2': ('khiraq', (0.15, 0.05, 0.6)), 'khiraq3': ('khiraq', (0.3, 0.0, 0.45)), 'ajin2': ('ajin', (0.15, 0.2, 0.55)), 'munkhal2': ('munkhal', (0.2, 0.05, 0.6)), 'munkhal3': ('munkhal', (0.1, 0.35, 0.6)), 'jidar2': ('jidar', (0.05, 0.1, 0.5)), 'jidar3': ('jidar', (0.3, 0.05, 0.45)), 'suq2': ('suq', (0.0, 0.15, 0.5)), 'suq3': ('suq', (0.45, 0.2, 0.53)), 'dukkan2': ('dukkan', (0.25, 0.35, 0.5)), 'dukkan3': ('dukkan', (0.5, 0.2, 0.48)), 'diwan2': ('diwan', (0.2, 0.35, 0.55)), 'diwan3': ('diwan', (0.05, 0.1, 0.5)), 'maktaba2': ('maktaba', (0.2, 0.25, 0.55)), 'maktaba3': ('maktaba', (0.0, 0.4, 0.5)), 'maktaba4': ('maktaba', (0.5, 0.35, 0.5)), 'saqil2': ('saqil', (0.15, 0.2, 0.55)), 'saqil3': ('saqil', (0.3, 0.1, 0.6)), 'saqil4': ('saqil', (0.3, 0.35, 0.42)), 'shatiba2': ('shatiba', (0.35, 0.3, 0.6))}
Q={n:(None,[]) for n in G}
PH={}
D=['in','right','out','left']
K=[(n+x,D[(i+2*(x!='')+(x=='_c'))%4]) for i,n in enumerate(Q) for x in ('','_b')]
KP=[(n+x,D[(i+2*(x!='')+(x in('_c','_d'))+2*(x=='_d'))%4]) for i,n in enumerate(PH) for x in ('','_b','_c','_d')]
LEN=__import__('json').load(open('artifacts/lens.json'))
def grade(i):
    if 'p'+i not in LEN:return
    o=f'hf/assets/video/p{i}.mp4'
    if os.path.exists(o):return
    s,c,*L=C[i];L=f'{min(L[0] if L else 10,LEN.get("p"+i,0)+1.2):.1f}';src=next(f for f in (f'assets/pixabay/{i}.mp4',f'assets/freepik/{i}.mp4') if os.path.exists(f))
    if c:
        t=f'raw/c_{i}.mp4';x,y,w=c
        subprocess.run(['ffmpeg','-y','-v','error','-ss',str(s),'-i',src,'-t',str(float(L)+.2),'-an','-vf',f'crop=iw*{w}:iw*{w}*9/16:iw*{x}:min(ih*{y}\\,ih-iw*{w}*9/16),scale=1920:1080','-c:v','libx264','-crf','14','-preset','veryfast',t],check=True);src,s=t,0
    subprocess.run(['bash','media_prep.sh','grade',src,o+'.t.mp4',str(s),L],check=True);os.rename(o+'.t.mp4',o)
def still(k):
    n,d,pre=k;b=n.removesuffix('_b').removesuffix('_c').removesuffix('_d');o=f'hf/assets/video/{pre}_{n}.mp4'
    if f'{pre}_{n}' in LEN and not os.path.exists(o): subprocess.run([sys.executable,'kenburns.py',f'assets/stills/{pre}_{b}.png',o+'.t.mp4',d,'13',str(LEN[f'{pre}_{n}']+1.2)],check=True);os.rename(o+'.t.mp4',o)
def inpaint(im,boxes,r=5):
    a=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR);H,W=a.shape[:2];m=np.zeros((H,W),np.uint8)
    for x0,y0,x1,y1 in boxes:m[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=255
    return Image.fromarray(cv2.cvtColor(cv2.inpaint(a,m,r,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB))
def soft(im,b,s):   # blur a box with feathered edges (fractions)
    a=np.array(im).astype(np.float32);H,W=a.shape[:2];m=np.zeros((H,W),np.float32);m[int(b[1]*H):int(b[3]*H),int(b[0]*W):int(b[2]*W)]=1
    m=cv2.GaussianBlur(m,(0,0),4)[...,None];return Image.fromarray((a*(1-m)+cv2.GaussianBlur(a,(0,0),s)*m).astype('uint8'))
def coin(im,b):   # wear the face of a coin smooth, keep its rim
    a=np.array(im).astype(np.float32);H,W=a.shape[:2];m=np.zeros((H,W),np.float32);cv2.ellipse(m,(int((b[0]+b[2])/2*W),int((b[1]+b[3])/2*H)),(int((b[2]-b[0])*W*.36),int((b[3]-b[1])*H*.34)),0,0,360,1,-1)
    m=cv2.GaussianBlur(m,(0,0),2)[...,None];g=cv2.GaussianBlur(a,(0,0),6)+np.random.default_rng(1).normal(0,5,(H,W,1));return Image.fromarray(np.clip(a*(1-m)+g*m,0,255).astype('uint8'))
def patch(im,b,dx,dy):   # copy the area at offset (dx,dy) over box b, feathered
    a=np.array(im).astype(np.float32);H,W=a.shape[:2];x0,y0,x1,y1=int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H);dx,dy=int(dx*W),int(dy*H)
    m=np.zeros((H,W),np.float32);m[y0:y1,x0:x1]=1;m=cv2.GaussianBlur(m,(0,0),5)[...,None];return Image.fromarray((a*(1-m)+np.roll(a,(-dy,-dx),(0,1))*m).astype('uint8'))
def fixph(i,im):
    return im
FIX={}
PAT={}
AFIX={}
APAT={}
LAT={}
COINS=[(.40,.50,.72,.80)]
def rough(im):   # a pitted brown stone in place of the smooth egg shape
    a=np.array(im).astype(np.float32);H,W=a.shape[:2];hsv=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2HSV);m=np.zeros((H,W),np.float32);cv2.ellipse(m,(int(.53*W),int(.535*H)),(int(.128*W),int(.145*H)),4,0,360,1,-1)
    m=cv2.GaussianBlur(m,(0,0),3)[...,None];r=np.random.default_rng(3);n=sum(k*(lambda g:g/g.std())(cv2.GaussianBlur(r.normal(0,1,(H,W)),(0,0),s)) for s,k in((22,.16),(8,.13),(3,.10),(1.2,.05)))
    b=a*np.array((.74,.62,.46))*(1+n[...,None]).clip(.35,1.5);return Image.fromarray((a*(1-m)+b*m).clip(0,255).astype('uint8'))
def stills():
    os.makedirs('assets/stills',exist_ok=True)
    for n,(g,(x,y,w)) in G.items():
        im=Image.open(f'assets/hf_images/mg_{g}.png').convert('RGB')
        if 0:im=im.transpose(Image.FLIP_LEFT_RIGHT);x=1-x-w   # the page must not read as Latin
        for q in APAT.get(n,[]):im=patch(im,q[:4],*q[4:])
        if 0:im=soft(soft(im,(0,0,.24,.56),9),(.425,0,1,.57),9)
        W,H=im.size
        y=min(y*H,H-w*W*9/16);im.crop((int(x*W),int(y),int((x+w)*W),int(y+w*W*9/16))).resize((1920,1080),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)).save(f'assets/stills/ai_{n}.png')
        for q in LAT.get(n,[]):soft(Image.open(f'assets/stills/ai_{n}.png'),q,5).save(f'assets/stills/ai_{n}.png')
    for n,(i,(x,y,w,h)) in PH.items():
        im=Image.open(f'assets/photos/{i}.jpg').convert('RGB');W,H=im.size;im=fixph(i,im)
        cw=w*W;ch=min(H,cw*9/16);cw=ch*16/9;y0=min(y*H,H-ch);im=im.crop((int(x*W),int(y0),int(x*W+cw),int(y0+ch))).resize((1920,1080),Image.LANCZOS)
        a,b=FIX.get(n,([],[]));im=inpaint(im,a,6) if a else im
        for q in b:im=soft(im,q[:4],q[4])
        for q in PAT.get(n,[]):im=patch(im,q[:4],*q[4:])
        im.save(f'assets/stills/ph_{n}.png')
if __name__=='__main__':
    '--skip' in sys.argv or stills()
    if 1 or len(sys.argv)<2:
        with ThreadPoolExecutor(2) as ex: list(ex.map(still,[(a,b,'ai') for a,b in K]+[(a,b,'ph') for a,b in KP])); list(ex.map(grade,C))
        print('PREP DONE')
