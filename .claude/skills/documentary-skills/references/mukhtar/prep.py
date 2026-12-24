"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={'5744':(6,None),'7387':(0,(.18,.28,.62)),'16495':(1,None),'16722':(1,None),'30633':(1,None),'3384913':(1,None),'40014':(1,None),'40339':(0,(0,.05,.8)),'48662':(2,None),'65098':(1,None),'70898':(2,None),'79087':(0,(0,.1,.62)),'85356':(1,None),'87641':(0,None),'87642':(3,None),
'88178':(2,None),'113622':(0,None),'114739':(1,None,18),'117391':(3,None),'133215':(1,None),'133218':(1,None),'135122':(1,(.0,.4,.6)),'135623':(4.5,(0,.08,.8)),'150207':(2,None),'181178':(1,(.45,.08,.55)),'186245':(6,None),'189291':(1,None),'191985':(1,(.1,.1,.6)),'197911':(1,None),'197996':(0,None),
'206995':(10,None),'207702':(1,None),'213766':(1,None),'214392':(1,None,18),'218833':(1,None),'22658':(3,(.3,.3,.7)),'228699':(1,None),'231493':(1,None),'239234':(0,None),'241922':(0,None),'245580':(1,None),'284562':(1,None),'285356':(1,None),'299153':(1,None),
'344326':(0,None),'348116':(0,None),'370881':(1,None),'381510':(0,(0,.1,.8)),'46144':(1,None),'105021':(1,None),'105031':(1,None),'161939':(0,None)}
Q={'school':(1,0,0,None),'book':(1,1,0,None),'camp':(1,0,1,None),'cell':(1,1,1,None),'glasses':(2,0,0,None),'wire':(2,1,0,None),'court':(2,0,1,None),'chain':(2,1,1,None),'town':(3,0,0,(.03,.03,.94)),'well':(3,1,0,(.03,.03,.94)),'zawiya':(3,0,1,(.03,.03,.94)),'rifle':(3,1,1,(.03,.03,.94))}
PH={}
K=[(n+x,d) for n,(p,q) in {'school':('in','right'),'book':('in','out'),'camp':('left','in'),'cell':('in','out'),'glasses':('in','left'),'wire':('right','in'),'court':('in','right'),'chain':('left','in'),'town':('right','in'),'well':('in','left'),'zawiya':('in','out'),'rifle':('in','right')}.items() for x,d in (('',p),('_b',q))]
KP=[(n+x,d) for n,(p,q) in {'arrest':('in','right'),'rhuma':('in','left'),'portrait':('in','out')}.items() for x,d in (('',p),('_b',q))]
LEN=__import__('json').load(open('artifacts/lens.json'))
def grade(i):
    if 'p'+i not in LEN:return
    o=f'hf/assets/video/p{i}.mp4'
    if os.path.exists(o):return
    s,c,*L=C[i];L=f'{min(L[0] if L else 10,LEN.get("p"+i,0)+1.2):.1f}';src=next(f for f in (f'assets/pixabay/{i}.mp4',f'assets/freepik/{i}.mp4') if os.path.exists(f))
    if c:
        t=f'raw/c_{i}.mp4';x,y,w=c
        subprocess.run(['ffmpeg','-y','-v','error','-ss',str(s),'-i',src,'-t','10.2','-an','-vf',f'crop=iw*{w}:iw*{w}*9/16:iw*{x}:min(ih*{y}\\,ih-iw*{w}*9/16),scale=1920:1080','-c:v','libx264','-crf','14','-preset','veryfast',t],check=True);src,s=t,0
    subprocess.run(['bash','media_prep.sh','grade',src,o+'.t.mp4',str(s),L],check=True);os.rename(o+'.t.mp4',o)
def still(k):
    n,d,pre=k;b=n.removesuffix('_b');o=f'hf/assets/video/{pre}_{n}.mp4'
    if f'{pre}_{n}' in LEN and not os.path.exists(o): subprocess.run([sys.executable,'kenburns.py',f'assets/stills/{pre}_{b}.png',o+'.t.mp4',d,'10',str(LEN[f'{pre}_{n}']+1.2)],check=True);os.rename(o+'.t.mp4',o)
def inpaint(im,boxes,r=5):
    a=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR);H,W=a.shape[:2];m=np.zeros((H,W),np.uint8)
    for x0,y0,x1,y1 in boxes:m[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=255
    return Image.fromarray(cv2.cvtColor(cv2.inpaint(a,m,r,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB))
def stills():
    os.makedirs('assets/stills',exist_ok=True)
    for n,(g,cx,cy,c) in Q.items():
        im=Image.open(f'raw/g{g}.png').convert('RGB');W,H=im.size;im=im.crop((cx*(W//2+8)+4,cy*(H//2+8)+4,W//2-12+cx*(W//2+8),H//2-12+cy*(H//2+8)));W,H=im.size
        c=c or (.01,.01,.98)
        x,y,w=c;im=im.crop((int(x*W),int(y*H),int((x+w)*W),int(min(H,y*H+w*W*9/16))))
        im.resize((1920,1080),Image.LANCZOS).save(f'assets/stills/ai_{n}.png')
    for n,(i,(x,y,w,h)) in PH.items():
        im=Image.open(f'assets/photos/{i}.jpg').convert('RGB');W,H=im.size
        cw=w*W;ch=min(H,cw*9/16);cw=ch*16/9;y0=min(y*H,H-ch);im.crop((int(x*W),int(y0),int(x*W+cw),int(y0+ch))).resize((1920,1080),Image.LANCZOS).save(f'assets/stills/ph_{n}.png')
def hist():
    # public-domain photos: soft old scans, so they sit on a blurred copy of themselves and are not blown up to full frame
    for n,(x,y,w,h) in {'arrest':(.02,.02,.96,.86),'rhuma':(0,.0,1,1),'portrait':(0,0,1,1)}.items():
        im=Image.open(f'assets/photos/w_{n}.png').convert('RGB');W,H=im.size;im=im.crop((int(x*W),int(y*H),int((x+w)*W),int((y+h)*H)));W,H=im.size
        k=max(1920/W,1080/H);bg=im.resize((int(W*k)+1,int(H*k)+1)).crop((0,0,1920,1080)).filter(ImageFilter.GaussianBlur(38)).point(lambda v:int(v*.45))
        k=min(1500/W,960/H);f=im.resize((int(W*k),int(H*k)),Image.LANCZOS);bg.paste(f,((1920-f.width)//2,(1080-f.height)//2));bg.save(f'assets/stills/wm_{n}.png')
if __name__=='__main__':
    '--skip' in sys.argv or (stills(),hist())
    if 1 or len(sys.argv)<2:
        with ThreadPoolExecutor(2) as ex: list(ex.map(still,[(a,b,'ai') for a,b in K]+[(a,b,'wm') for a,b in KP])); list(ex.map(grade,C))
        print('PREP DONE')
