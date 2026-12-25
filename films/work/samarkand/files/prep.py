"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={i:(1,None) for i in "23860 110249 14534 161519 168740 176610 28268 296971".split()}
C|={'161390':(4,None),'172942':(.2,None),'174534':(1,(0,0,.86)),'179481':(1,(0,.05,.74)),'201766':(.5,(0,.12,.6)),'236232':(.3,(0,.3,1)),'238296':(7,(.28,.02,.72)),'290444':(3,(0,.05,.72)),'33687':(8,None),'373509':(1,None),'373622':(1,(.42,.1,.58)),'380225':(1,(.42,0,.58)),'61995':(.2,None),'80965':(12,None),'86405':(1,(0,0,.8)),'197799':(1,(0,0,.85)),'140025':(.2,None,13.6),'114735':(1,(0,.1,.6),13.6),'83927':(.2,(.3,0,.7),13.6)}
Q={n:(None,[]) for n in 'madina bab qanat khan kutub khudra masjid kharab khandaq nawair sunna'.split()}|{'maktab':((0,.2,.64),[])}
PH={'gumbad':('196898',(0,0,1,1)),'qubba':('196923',(0,.02,1,1)),'zalij1':('196881',(0,.12,1,1)),'zalij2':('196878',(0,.12,1,1)),'zalij3':('196925',(0,.1,1,1)),'khatt':('197019',(0,.2,1,1)),'zanqa':('196892',(0,.04,1,1)),'bibi':('196899',(0,.08,1,1)),'bibi2':('196942',(0,0,1,1)),'jidar':('198601',(0,0,1,1)),'sur':('4587651',(.3,.08,.7,1)),'manara1':('198732',(0,.16,1,1)),'manara2':('4609644',(0,.04,1,1)),'ark':('198805',(0,.3,.68,1)),'samani1':('198816',(.1,0,.8,1)),'samani2':('198819',(.025,.05,.6,1)),'samani3':('4580775',(.27,0,.5,1)),'ghurub1':('2399794',(0,.1,1,1)),'ghurub2':('2399795',(0,.05,.86,1)),'iwan':('4579310',(0,.1,1,1)),'harir1':('4916174',(0,.05,1,1)),'harir2':('2889423',(0,.1,1,1)),'kutub':('4812032',(0,.05,1,1)),'ibl1':('695267',(.12,0,.88,1)),'ibl2':('7733101',(0,.1,1,1)),'fina':('4911018',(0,.02,.62,1)),'shah':('196879',(.42,.05,.58,1))}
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
def clone(im):   # the bench in the courtyard: patch from the bay to the left (photo px)
    a=np.array(im).astype(float);s=a.copy();x0,x1,y0,y1=738,880,560,655;a_=s[y0-4:y1-4,x0-173:x1-173]
    m=np.zeros((y1-y0,x1-x0),np.float32);m[8:-8,8:-8]=1;m=cv2.GaussianBlur(m,(0,0),4)[...,None];a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-m)+a_*m
    return Image.fromarray(a.astype('uint8'))
def stills():
    os.makedirs('assets/stills',exist_ok=True)
    for n,(c,bx) in Q.items():
        im=Image.open(f'assets/hf_images/{n}.png').convert('RGB');im=inpaint(im,bx) if bx else im;W,H=im.size
        x,y,w=c or (.0,.0,1);im.crop((int(x*W),int(y*H),int((x+w)*W),int(min(H,y*H+w*W*9/16)))).resize((1920,1080),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)).save(f'assets/stills/ai_{n}.png')
    for n,(i,(x,y,w,h)) in PH.items():
        im=Image.open(f'assets/photos/{i}.jpg').convert('RGB');W,H=im.size
        cw=w*W;ch=min(H,cw*9/16);cw=ch*16/9;y0=min(y*H,H-ch);im.crop((int(x*W),int(y0),int(x*W+cw),int(y0+ch))).resize((1920,1080),Image.LANCZOS).point(lambda v:int(255*(v/255)**1)).save(f'assets/stills/ph_{n}.png')
if __name__=='__main__':
    '--skip' in sys.argv or stills()
    if 1 or len(sys.argv)<2:
        with ThreadPoolExecutor(4) as ex: list(ex.map(still,[(a,b,'ai') for a,b in K]+[(a,b,'ph') for a,b in KP])); list(ex.map(grade,C))
        print('PREP DONE')
