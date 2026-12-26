"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={i:(1,None) for i in "134302 172183 348656 167457 123895 201016 130226 21299 107130 26637 132543 90573".split()}
C|={'3742':(6,None),'15138':(0,None),'12659':(19,(.18,.22,.64)),'95608':(1,(.22,.22,.42)),'306':(3,None),'10339':(1,None),'208314':(0,None,15),'223659':(2,None,20),'238448':(2,None),'139777':(2,None,20)}
# AI stills: grid number, quadrant, crop
G={'attar':(1,0,0,(.03,.03,.92)),'attar2':(1,0,0,(.2,.0,.55)),'waraq':(1,1,0,(.04,.03,.92)),'waraq2':(1,1,0,(.46,.26,.5)),'dawa':(1,0,1,(0,.07,.9)),'hawun':(1,0,1,(.33,.4,.56)),'kursi':(1,1,1,(.1,.29,.68)),
 'khizana':(2,0,0,(.03,.03,.92)),'abwab':(2,1,0,(.03,.03,.92)),'haraq':(2,0,1,(.03,.05,.92)),'haraq2':(2,0,1,(.45,.45,.5)),'sanduq':(2,1,1,(.05,.06,.9)),'sanduq2':(2,1,1,(.3,.3,.55)),
 'bukhara':(3,0,0,(.33,.04,.64)),'baqqal':(3,1,0,(.06,.04,.92)),'mizan':(3,1,0,(.52,.5,.46)),'warraqin':(3,0,1,(.05,.05,.92)),'warraq2':(3,0,1,(.52,.4,.46)),'jami':(3,1,1,(.06,.06,.88)),'jami2':(3,1,1,(.3,.2,.5)),
 'qala':(4,0,0,(.04,.04,.92)),'zinzana':(4,1,0,(.05,.04,.9)),'bab':(4,0,1,(.05,.03,.92)),'isfahan':(4,1,1,(.02,.15,.57)),
 'dirham':(5,0,0,(.06,.04,.88)),'majlis':(5,0,1,(.05,.38,.57)),'marad':(5,1,1,(.05,.05,.9)),'marad2':(5,1,1,(.08,.38,.45)),
 'hamadan':(6,0,0,(.03,.04,.92)),'dars':(6,1,0,(.04,.03,.92)),'matba':(6,0,1,(.04,.04,.92)),'qabr':(6,1,1,(.04,.04,.92))}
Q={n:(None,[]) for n in G}
PH={'alvand':('6734031',(0,.02,1,1)),'shuaa':('5329932',(0,.02,1,1)),'damavand':('6049209',(0,.02,1,1)),'tilal':('2735357',(0,.12,1,1)),'sahl':('9992334',(.02,.12,.78,1)),'shita':('7614751',(0,.08,1,1)),
 'layl':('4516601',(.0,.2,1,1)),'layl2':('4519442',(0,.22,1,1)),'khan':('9883781',(0,.2,1,1)),'sur':('6753756',(0,.05,1,1)),'qibab':('4923164',(0,.08,1,1)),'nujum':('4519435',(0,.1,1,1)),
 'raml':('6753742',(0,.1,1,1)),'raml2':('6753729',(0,.08,1,1)),'uruq':('898567',(0,.1,1,1)),'hawun2':('2055130',(0,.15,1,1)),'bizr':('307555',(0,.08,1,1)),'shamar':('3434874',(0,.05,1,1)),
 'fahm':('84670',(0,.1,1,1)),'tariq':('1845933',(0,.1,1,1)),'jabal':('1588654',(0,.1,1,1)),'qamar':('1869753',(0,.1,1,1)),'qamar2':('460314',(0,.12,1,1)),'khashkhash':('8135058',(0,.05,1,1)),
 'latin':('436498',(0,.1,1,1)),'mushaf':('4178711',(0,.05,1,1)),'mushaf2':('1283468',(0,.02,1,1))}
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
APAT={n:[(.398,.6,.47,.692,0,-.11),(.565,.6,.655,.665,-.05,-.11)] for n in ('attar',)}
COINS=[(.372,.565,.456,.645),(.44,.503,.522,.577),(.463,.612,.552,.69)]
def stills():
    os.makedirs('assets/stills',exist_ok=True)
    for n,(g,qx,qy,(x,y,w)) in G.items():
        im=Image.open(f'raw/g{g}.png').convert('RGB');W,H=im.size[0]//2,im.size[1]//2;im=im.crop((qx*W+8,qy*H+8,qx*W+W-8,qy*H+H-8));W,H=im.size;im=inpaint(im,AFIX[n],6) if n in AFIX else im
        for b in COINS if n=='dirham' else []:im=coin(im,b)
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
