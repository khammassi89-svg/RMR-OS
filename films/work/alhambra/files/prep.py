"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={i:(1,None) for i in "8884 9783 378038 176171 65900 28417 137900 36002 176798 112021 128638".split()}
C|={'51749':(1,(0,.2,.75)),'42481':(1,None),'216712':(1,None,13),'223244':(.5,None,13),'230882':(2,None,13)}
# AI stills: grid number, quadrant, crop
G={'thawb':(1,0,0,(.2,.21,.62)),'sullam':(1,1,0,(.02,.02,.94)),'waraq':(1,0,1,(.02,.36,.6)),'sijn':(1,1,1,(.05,.02,.92)),
 'kitab':(2,0,0,(.14,.24,.55)),'barud':(2,1,0,(.02,.02,.94)),'saqiya':(2,0,1,(.27,.06,.72)),'naal':(2,1,1,(.16,.3,.66)),
 'jiss':(3,0,0,(.14,.34,.62)),'nujum':(3,1,0,(.14,.22,.74)),'musalla':(3,0,1,(.02,.02,.94)),'fanus':(3,1,1,(.02,.02,.94)),
 'waraq2':(1,0,1,(.28,.4,.4)),'kitab2':(2,0,0,(.22,.3,.42)),'sijn2':(1,1,1,(.5,.02,.45)),'musalla2':(3,0,1,(.2,.12,.6))}
Q={n:(None,[]) for n in G}
PH={'sabah':('7427510',(0,.2,1,1)),'rawd':('2816297',(.02,.1,.98,1)),'hawd':('256330',(.12,.14,.7,1)),'aqwas':('503198',(0,.02,1,1)),'satr':('2179526',(0,.28,1,1)),'qasr':('4296920',(0,.08,1,1)),
 'jabal':('3798451',(0,.0,1,1)),'mihrab':('182837',(.1,0,.8,1)),'sahl':('7645423',(0,.42,.46,1)),'tall':('967024',(0,.3,.5,1)),'qanat':('3111770',(0,.1,1,1)),'janna':('2718155',(0,.05,1,1)),
 'zakhrafa':('4968922',(0,.1,1,1)),'shiar':('1303772',(.18,.25,.66,1)),'shiar2':('1303772',(.0,.04,1,1)),'jiss':('1588842',(0,0,1,1)),'nafidha':('402359',(0,.08,1,1)),'naqsh':('277781',(0,.24,1,1)),'naqsh2':('4286970',(0,.0,1,1)),
 'burj':('3689538',(0,.12,1,1)),'khashab':('1666991',(0,.12,1,1)),'qubba':('255952',(0,.1,1,1)),'saqf':('1437189',(0,.02,1,1)),'muqarnas':('2427378',(0,.1,1,1)),
 'arsh':('402358',(0,.04,.92,1)),'zill':('4259228',(0,.12,1,1)),'nawafidh':('106713',(0,.12,1,1)),'sahat':('2163527',(0,.12,1,1)),'layl':('1856860',(0,.0,1,1)),
 'sur':('2549126',(.4,.2,.55,1)),'arif':('2715759',(0,.12,1,1)),'layl2':('77578',(0,.1,1,1)),'bayazin':('3843777',(0,.05,1,1)),
 'wajiha':('4517678',(.0,.02,1,1)),'usud':('1594119',(0,.12,1,1)),'asad':('4517567',(0,.05,1,1)),'hawd2':('256330',(.28,.2,.42,1)),'ma':('777616',(.2,.48,.6,1)),'usud2':('256330',(0,.16,1,1)),
 'taj':('503208',(.05,.05,.95,1)),'bab2':('338586',(0,.12,1,1)),'rukn':('715935',(0,.1,1,1)),'dilal':('402360',(.05,.1,.95,1)),'rawd2':('2816297',(.4,.15,.6,1)),
 'nesij':('4517566',(0,.0,1,1)),'fisqiya':('810430',(0,.12,1,1)),'kharif':('3865494',(0,.1,1,1)),'karlos':('4262336',(0,.1,1,1)),'qila':('7427510',(.3,.3,.6,1)),'shuruq':('7410423',(.5,.35,.5,1))}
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
def patch(im,b,dx,dy):   # copy the area at offset (dx,dy) over box b, feathered
    a=np.array(im).astype(np.float32);H,W=a.shape[:2];x0,y0,x1,y1=int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H);dx,dy=int(dx*W),int(dy*H)
    m=np.zeros((H,W),np.float32);m[y0:y1,x0:x1]=1;m=cv2.GaussianBlur(m,(0,0),5)[...,None];return Image.fromarray((a*(1-m)+np.roll(a,(-dy,-dx),(0,1))*m).astype('uint8'))
def fixph(i,im):
    return im
FIX={'arif':([],[(.47,.55,.59,.602,6)]),'wajiha':([(.499,.75,.532,.814),(.557,.745,.582,.8)],[]),
 'nafidha':([(.236,.74,.274,.94)],[]),'sur':([(.485,.02,.52,.085),(.56,.02,.595,.085)],[(.705,.44,.82,.74,7)]),'qasr':([(.5,.495,.56,.548)],[])}
PAT={'wajiha':[(.826,.74,.866,.905,-.08,0),(.93,.72,1,.91,-.16,0)],'shuruq':[(.79,.54,.87,.692,-.1,0)]}
def stills():
    os.makedirs('assets/stills',exist_ok=True)
    for n,(g,qx,qy,(x,y,w)) in G.items():
        im=Image.open(f'raw/g{g}.png').convert('RGB');W,H=im.size[0]//2,im.size[1]//2;im=im.crop((qx*W+8,qy*H+8,qx*W+W-8,qy*H+H-8));W,H=im.size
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
