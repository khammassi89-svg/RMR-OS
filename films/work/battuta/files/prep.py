"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={i:(1,None) for i in "65560 28261 110942 262911 2950 249245 364250 232594 367723 204699 54081 223551 86456 264963 223801 213039 144310 158075 140035 237574 270940 28224 90027 205743 205740 72566 263254 111179".split()}
C|={'65560':(1,(.1,0,.72),15),'2950':(.2,(.01,0,.97)),'144310':(.1,None),'28261':(1,(.1,.47,.52)),'264963':(1,(0,0,.8)),'140035':(1,(0,0,.78),15),'205740':(1,(.33,0,.62)),'90027':(1,(0,0,.78),15),'262911':(0,None,14),'158075':(3,None),'28224':(1,(0,0,.9)),'54081':(1,None,12),'270940':(.3,None),'111179':(.2,None)}
G={'qurs':(1,0,0,(.03,.12,.94)),'qurs2':(1,0,0,(.2,.2,.5)),'naqsh':(1,1,0,(.03,.03,.94)),'naqsh2':(1,1,0,(.24,.3,.52)),'qaa':(1,0,1,(.02,.04,.94)),'qaa2':(1,0,1,(.28,.4,.44)),'balarm':(1,1,1,(.3,.04,.56)),'balarm2':(1,1,1,(.14,.52,.46)),
 'sabta':(2,0,0,(.14,.04,.8)),'sabta2':(2,0,0,(.28,.36,.42)),'murjan':(2,1,0,(.03,.12,.9)),'murjan2':(2,1,0,(.42,.36,.48)),'sarj':(2,0,1,(.03,.06,.92)),'sarj2':(2,0,1,(.25,.2,.6)),'mataa':(2,1,1,(.04,.06,.92)),'mataa2':(2,1,1,(.15,.24,.55)),
 'lawh':(3,0,0,(.02,.08,.96)),'lawh2':(3,0,0,(.28,.36,.56)),'firjar':(3,1,0,(.03,.03,.94)),'firjar2':(3,1,0,(.3,.3,.5)),'kutub':(3,0,1,(.02,.08,.94)),'kutub2':(3,0,1,(.24,.4,.46)),'halqa':(3,1,1,(.02,.04,.96)),'halqa2':(3,1,1,(.25,.28,.55)),
 'alwan':(4,0,0,(.18,.02,.62)),'alwan2':(4,0,0,(.27,.24,.44)),'kharita':(4,1,0,(.04,.04,.92)),'kharita2':(4,1,0,(.34,.26,.52)),'saigh':(4,0,1,(.03,.04,.92)),'saigh2':(4,0,1,(.4,.42,.52)),'fidda':(4,1,1,(.05,.36,.42)),'fidda2':(4,1,1,(.12,.42,.34)),
 'majlis':(5,0,0,(.08,.06,.84)),'majlis2':(5,0,0,(.45,.12,.46)),'tariq':(5,1,0,(.02,.04,.96)),'tariq2':(5,1,0,(.3,.1,.5)),'nahb':(5,0,1,(.02,.04,.94)),'nahb2':(5,0,1,(.2,.3,.5)),'khizana':(5,1,1,(.04,.04,.92)),'khizana2':(5,1,1,(.2,.44,.42))}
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
