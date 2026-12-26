"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={i:(1,None) for i in open('artifacts/clips.txt').read().split()}
C|={'205404':(1,(.44,.2,.55)),'207393':(1,(.28,.1,.72),14),'186389':(.2,None,14),'76607':(1.6,(.12,.06,.86)),'158230':(6,None),'42092':(1,(.05,.04,.8)),'74769':(1,(.22,.02,.78)),'120440':(2,(.12,0,.84)),'236261':(1,(0,.12,.84)),'61936':(12,None),'258653':(.05,None),'70860':(.2,None),'335966':(.2,None),'256168':(.1,None),'218677':(.1,None),'144086':(5,None)}
G={'tanja':(1,0,0,(.1,.1,.72)),'tanja2':(1,0,0,(.24,.26,.42)),'asa':(1,1,0,(.44,.36,.54)),'kaghad':(1,0,1,(.02,.02,.96)),'kaghad2':(1,0,1,(.42,.04,.54)),'bab':(1,1,1,(.24,.28,.72)),'bab2':(1,1,1,(.02,.22,.46)),
 'zawiya':(2,0,0,(.6,.3,.39)),'zawiya2':(2,0,0,(.16,.46,.54)),'khan':(2,1,0,(.03,.03,.94)),'khan2':(2,1,0,(.02,.1,.5)),'khayma':(2,0,1,(.03,.04,.94)),'khayma2':(2,0,1,(.1,.28,.5)),'fira':(2,1,1,(.12,.02,.72)),'ibriq':(2,1,1,(.5,.44,.48)),
 'qasr':(3,0,0,(.03,.04,.94)),'qasr2':(3,0,0,(.36,.3,.56)),'majlis':(3,1,0,(.02,.03,.96)),'majlis2':(3,1,0,(.28,.26,.46)),'mal':(3,0,1,(.02,.3,.62)),'mal2':(3,0,1,(.36,.48,.5)),'thawb':(3,1,1,(.02,.08,.94)),'thawb2':(3,1,1,(.18,.36,.56)),
 'hadaya':(4,0,0,(.03,.05,.94)),'hadaya2':(4,0,0,(.3,.46,.5)),'jarra':(4,1,0,(.03,.04,.86)),'jarra2':(4,1,0,(.14,.4,.46)),'bir':(4,0,1,(.02,.02,.7)),'bir2':(4,0,1,(.18,.1,.44)),'qutn':(4,1,1,(.03,.04,.94)),'qutn2':(4,1,1,(.4,.02,.56)),
 'junk':(5,0,0,(.04,.04,.92)),'junk2':(5,0,0,(.42,.04,.52)),'hutam':(5,1,0,(.04,.05,.92)),'hutam2':(5,1,0,(.12,.5,.48)),'bisat':(5,0,1,(.05,.05,.9)),'bisat2':(5,0,1,(.28,.4,.5)),'jazira':(5,1,1,(.05,.05,.9)),'jazira2':(5,1,1,(.3,.26,.5)),
 'maktab':(6,0,0,(.02,.36,.6)),'maktab2':(6,0,0,(.28,.5,.38)),'qanat':(6,1,0,(.03,.04,.94)),'qanat2':(6,1,0,(.2,.4,.56)),'sahra':(6,0,1,(.03,.04,.94)),'sahra2':(6,0,1,(.5,.2,.48)),'thalj':(6,1,1,(.03,.04,.94)),'thalj2':(6,1,1,(.1,.3,.6))}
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
LAT={}   # no Latin-looking marks
COINS=[(.40,.50,.72,.80)]
def rough(im):   # a pitted brown stone in place of the smooth egg shape
    a=np.array(im).astype(np.float32);H,W=a.shape[:2];hsv=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2HSV);m=np.zeros((H,W),np.float32);cv2.ellipse(m,(int(.53*W),int(.535*H)),(int(.128*W),int(.145*H)),4,0,360,1,-1)
    m=cv2.GaussianBlur(m,(0,0),3)[...,None];r=np.random.default_rng(3);n=sum(k*(lambda g:g/g.std())(cv2.GaussianBlur(r.normal(0,1,(H,W)),(0,0),s)) for s,k in((22,.16),(8,.13),(3,.10),(1.2,.05)))
    b=a*np.array((.74,.62,.46))*(1+n[...,None]).clip(.35,1.5);return Image.fromarray((a*(1-m)+b*m).clip(0,255).astype('uint8'))
def stills():
    os.makedirs('assets/stills',exist_ok=True)
    for n,(g,qx,qy,(x,y,w)) in G.items():
        im=Image.open(f'raw/g{g}.png').convert('RGB');W,H=im.size[0]//2,im.size[1]//2;im=im.crop((qx*W+8,qy*H+8,qx*W+W-8,qy*H+H-8));W,H=im.size;im=inpaint(im,AFIX[n],6) if n in AFIX else im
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
