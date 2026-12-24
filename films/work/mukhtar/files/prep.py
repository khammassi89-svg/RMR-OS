"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={'515':(0,None),'2166':(6,None),'2686':(2,None),'5748':(0,None),'9451':(0,None),'15544':(2,None),'26296':(1,None),'30217':(2,None),'30338':(1,None),'30343':(1,None),'37305':(3,None),'38971':(10,None),
'51240':(14,(.15,.42,.58)),'68706':(12,None),'71631':(4,None),'84017':(0,None),'85160':(0,None),'91747':(0,(.12,.2,.72)),'110618':(0,None),'123536':(2,None),'123661':(3,None),'129350':(0,(.35,0,.65)),'133581':(0,(.18,.1,.82)),'138120':(0,(.15,.2,.6)),
'138276':(2,(.3,.3,.7)),'140246':(3,None),'142584':(2,None),'145093':(5,None),'172185':(1,(0,.45,1)),'172756':(2.5,None),'172940':(3,None),'184067':(1,(0,.2,1)),'186518':(1,None),'203678':(1,None),'204990':(2,None),'206294':(8.5,(0,.555,1)),
'212993':(1,(.1,0,.55)),'217516':(1,None),'218958':(1,None),'234685':(3,None),'236740':(0,(.15,0,.65)),'237366':(0,None),'238405':(8,None),'260661':(3,None,16),'175492':(8,None,16),'238431':(3,None,16),'278374':(1,None),'314643':(0,None)}
Q={'camp':(1,0,0,None),'door':(1,1,0,(.0,.0,.62)),'lane':(1,1,0,(.4,0,.6)),'desk':(1,0,1,None),'citadel':(1,1,1,None),'tree':(2,0,0,None),'fort':(2,1,0,None),'coins':(2,0,1,None),'study':(2,1,1,None)}
PH={'umayyad':('3120492',(0,.1,1,None)),'amboise':('1122154',(.05,.32,.5,None)),'rock':('4492751',(0,.12,1,None)),'dune':('5568253',(0,.12,1,None)),'sands':('2797462',(0,.1,1,None)),'sun':('4492753',(0,.1,1,None)),
'hoggar':('673777',(.25,0,.75,None)),'hall':('1680993',(0,.1,1,None)),'madrasa':('1717190',(0,.1,1,None))}
K=[(n+x,d) for n,(p,q) in {'camp':('in','right'),'door':('in','out'),'lane':('in','left'),'desk':('in','left'),'citadel':('right','in'),'tree':('in','left'),'fort':('left','in'),'coins':('in','right'),'study':('in','left')}.items() for x,d in (('',p),('_b',q))]
KP=[(n+x,d) for n,(p,q) in {'umayyad':('right','in'),'amboise':('in','left'),'rock':('in','right'),'dune':('left','in'),'sands':('right','out'),'sun':('in','left'),'hoggar':('left','in'),'hall':('in','out'),'madrasa':('in','out')}.items() for x,d in (('',p),('_b',q))]
LEN=__import__('json').load(open('artifacts/lens.json'))
def grade(i):
    if 'p'+i not in LEN:return
    o=f'hf/assets/video/p{i}.mp4'
    if os.path.exists(o):return
    s,c,*L=C[i];L=f'{min(L[0] if L else 10,LEN.get("p"+i,0)+1.2):.1f}';src=f'assets/pixabay/{i}.mp4'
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
if __name__=='__main__':
    '--skip' in sys.argv or stills()
    if 1 or len(sys.argv)<2:
        with ThreadPoolExecutor(2) as ex: list(ex.map(still,[(a,b,'ai') for a,b in K]+[(a,b,'ph') for a,b in KP])); list(ex.map(grade,C))
        print('PREP DONE')
