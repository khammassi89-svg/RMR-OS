"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={i:(1,None) for i in "34623 377554 86267 134649 229608 72937 138566 107839 208837 4753 300694 33453 135388 318060 48552".split()}
C|={'161392':(1,None),'46260':(10,None),'80954':(5,None),'21723':(5,None),'76681':(1,(0,0,.72)),'118514':(0,None,12),'266741':(1,None,12)}
# AI stills: grid number, quadrant, crop
G={'sijn':(1,0,0,(.04,.03,.92)),'sijn2':(1,0,0,(.38,.4,.58)),'suruj':(1,1,0,(.04,.03,.92)),'suruj2':(1,1,0,(.1,.45,.54)),'maktab':(1,0,1,(.03,.05,.94)),'maktab2':(1,0,1,(.2,.12,.6)),'hait':(1,1,1,(.06,.05,.88)),
 'shaqq':(2,0,0,(.04,.04,.92)),'shaqq2':(2,0,0,(.25,.08,.5)),'siraj':(2,1,0,(.04,.04,.92)),'siraj2':(2,1,0,(.3,.25,.55)),'ballur':(2,0,1,(.03,.05,.92)),'ballur2':(2,0,1,(.2,.12,.62)),'basra':(2,1,1,(.03,.04,.92)),'basra2':(2,1,1,(.42,.25,.55)),
 'sur':(3,0,0,(.03,.04,.92)),'qasr':(3,1,0,(.04,.03,.92)),'qasr2':(3,1,0,(.3,.2,.5)),'dhahab':(3,0,1,(.04,.05,.92)),'sahn':(3,1,1,(.03,.04,.93)),
 'qubba':(4,0,0,(.03,.03,.94)),'qubba2':(4,0,0,(.06,.35,.55)),'janadil':(4,1,0,(.03,.04,.93)),'janadil2':(4,1,0,(.2,.25,.6)),'nasikh':(4,0,1,(.04,.04,.92)),'nasikh2':(4,0,1,(.1,.3,.58)),'adawat':(4,1,1,(.04,.06,.92)),
 'diwan':(5,0,0,(.06,.03,.9)),'diwan2':(5,0,0,(.33,.4,.4)),'khatm':(5,1,0,(.05,.05,.9)),'zuqaq':(5,0,1,(.04,.04,.92)),'zuqaq2':(5,0,1,(.42,.1,.56)),'markab':(5,1,1,(.04,.04,.92)),'markab2':(5,1,1,(.48,.02,.5)),
 'matbaa':(6,0,0,(.04,.04,.92)),'latin':(6,1,0,(.04,.04,.92)),'latin2':(6,1,0,(.2,.25,.6)),'sunduq':(6,0,1,(.05,.04,.9)),'sunduq2':(6,0,1,(.25,.4,.55)),'maqbara':(6,1,1,(.04,.04,.92))}
Q={n:(None,[]) for n in G}
PH={'aswan':('3344729',(.12,0,1,1)),'shams':('4359904',(0,.1,1,1)),'amida':('1291004',(0,.12,1,1)),'amida2':('3321123',(0,.05,1,1)),'sahl':('495098',(.1,.02,.9,1)),'ghurub':('7259940',(0,.12,1,1)),
 'shabak':('182842',(0,.05,1,1)),'ashia':('2643866',(0,.1,1,1)),'qaws':('1208044',(0,.05,1,1))}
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
COINS=[(.40,.50,.72,.80)]
def stills():
    os.makedirs('assets/stills',exist_ok=True)
    for n,(g,qx,qy,(x,y,w)) in G.items():
        im=Image.open(f'raw/g{g}.png').convert('RGB');W,H=im.size[0]//2,im.size[1]//2;im=im.crop((qx*W+8,qy*H+8,qx*W+W-8,qy*H+H-8));W,H=im.size;im=inpaint(im,AFIX[n],6) if n in AFIX else im
        if n=='dhahab':im=coin(im,(.478,.695,.553,.785))
        if n=='hait':   # soft spots of light on the wall in place of the lamps
            a=np.array(im).astype(np.float32);hh,ww=a.shape[:2];m=np.zeros((hh,ww),np.float32);m[int(.28*hh):int(.63*hh),int(.13*ww):int(.87*ww)]=1;m=cv2.GaussianBlur(m,(0,0),16)[...,None]
            a=a*(1-m)+np.roll(a,int(-.33*hh),0)*m;yy,xx=np.mgrid[0:hh,0:ww]
            for cx in (.19,.345,.5,.655,.81):a+=np.exp(-(((xx-cx*ww)**2+(yy-.44*hh)**2)/(2*(.032*ww)**2))**1.4)[...,None]*a*np.array((3.6,3.1,2.4))+0
            im=Image.fromarray(a.clip(0,255).astype('uint8'))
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
