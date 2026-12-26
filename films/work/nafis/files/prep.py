"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={i:(3,None) for i in "226572 134738 285511 200449 199958 47615 134822 302807 140469 139312 122640 259359 155558 201392 236234 395065".split()}
C|={'138917':(2,None),'203406':(.3,None),'181014':(8.5,(.45,.08,.52)),'338880':(1,None),'146629':(.3,None),'206370':(1,(0,.2,.58)),'303014':(.5,(.16,.0,.7)),'225544':(1,(.12,.1,.88)),'219323':(.4,(0,.1,.9)),'122640':(.3,None),'395065':(.5,None),'119242':(5,None,15),'199956':(3,(.2,0,.64),14)}
G={'qimma':(1,0,0,(.02,.03,.95)),'qimma2':(1,0,0,(.34,.52,.44)),'kath':(1,1,0,(.02,.03,.95)),'kath2':(1,1,0,(.05,.22,.6)),'ghazna':(1,0,1,(.02,.03,.95)),'ghazna2':(1,0,1,(.1,.2,.6)),'nandana':(1,1,1,(.02,.03,.95)),'nandana2':(1,1,1,(.4,.26,.58)),
 'usturlab':(2,0,0,(.03,.04,.94)),'usturlab2':(2,0,0,(.2,.12,.52)),'suds':(2,1,0,(.03,.04,.94)),'suds2':(2,1,0,(.2,.28,.6)),'layl':(2,0,1,(.05,.14,.82)),'layl2':(2,0,1,(.5,.36,.44)),'kutub':(2,1,1,(.03,.04,.94)),'kutub2':(2,1,1,(.32,.14,.52)),
 'qasr':(3,0,0,(.04,.04,.92)),'qasr2':(3,0,0,(.24,.34,.52)),'kusuf':(3,1,0,(.03,.04,.94)),'kusuf2':(3,1,0,(.38,.02,.56)),'kabul':(3,0,1,(.03,.04,.94)),'kabul2':(3,0,1,(.1,.2,.5)),'diwan':(3,1,1,(.2,.02,.62)),'diwan2':(3,1,1,(.42,.02,.5)),
 'nakhl':(4,0,0,(.03,.04,.94)),'nakhl2':(4,0,0,(.18,.24,.56)),'fina':(4,1,0,(.03,.04,.94)),'fina2':(4,1,0,(.14,.38,.6)),'biir':(4,0,1,(.03,.04,.94)),'biir2':(4,0,1,(.5,.44,.45)),'mizan':(4,1,1,(.03,.04,.94)),'mizan2':(4,1,1,(.14,.14,.5)),
 'fidda':(5,0,0,(.08,.06,.9)),'fidda2':(5,0,0,(.28,.46,.5)),'ghurfa':(5,1,0,(.03,.04,.94)),'ghurfa2':(5,1,0,(.5,.36,.46)),'fajr':(5,0,1,(.08,.04,.88)),'fajr2':(5,0,1,(.26,.46,.5)),'zuqaq':(5,1,1,(.03,.04,.94)),'zuqaq2':(5,1,1,(.28,.2,.55)),
 'habl':(6,0,0,(.03,.04,.94)),'habl2':(6,0,0,(.14,.42,.52)),'kura':(6,1,0,(.05,.03,.7)),'kura2':(6,1,0,(.12,.1,.5)),'khizana':(6,0,1,(.02,.02,.96)),'jurjan':(6,1,1,(.03,.04,.94)),'jurjan2':(6,1,1,(.05,.28,.6))}
Q={n:(None,[]) for n in G}
PH={'khiva':('198601',(.07,0,.93,1)),'skardu':('10389998',(0,.08,.98,1)),'afghan':('4606064',(0,.12,1,1)),'qimam':('4305430',(0,.12,1,1)),'fossil':('3235509',(0,.12,1,1))}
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
APAT={'zuqaq':[(.295,.34,.355,.42,.0,.1)],'zuqaq2':[(.295,.34,.355,.42,.0,.1)],'khizana':[(.375,.46,.425,.575,.055,0)]}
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
        W,H=im.size
        y=min(y*H,H-w*W*9/16);im.crop((int(x*W),int(y),int((x+w)*W),int(y+w*W*9/16))).resize((1920,1080),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)).save(f'assets/stills/ai_{n}.png')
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
        with ThreadPoolExecutor(4) as ex: list(ex.map(still,[(a,b,'ai') for a,b in K]+[(a,b,'ph') for a,b in KP])); list(ex.map(grade,C))
        print('PREP DONE')
