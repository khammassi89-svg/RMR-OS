"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={i:(1,None) for i in "65093 35785 178693 159778 144557 132655 41699 25301 14866 304838".split()}
C|={'3728':(7.6,None),'45914':(.2,None),'126788':(.3,None),'131292':(10,None),'331030':(12,(.28,0,.72)),'241694':(6,None),'199813':(.5,None,12.6),'103394':(16.5,None,12.6),'59037':(1,None,12.6)}
Q={n:(None,[]) for n in 'madina raqq sakhra namudhaj khizana dhahab bakhur bab minbar layl maktab bina'.split()}
PH={'qiyama':('3911083',(.4,.47,.6,1)),'mafatih':('846706',(0,.1,1,1)),'qufl':('4990755',(0,.08,.98,1)),'miftah':('3195032k',(0,.2,1,1)),'bab_n':('94321',(.08,.06,.84,1)),'sur2':('556055',(0,.12,.98,1)),'zuqaq2':('7829509',(.12,.17,.66,1)),'zaytun1':('333973',(0,.1,1,1)),'zaytun2':('3687482',(0,.1,1,1)),'zaytun3':('3465274',(0,.1,1,1)),'aqsa1':('3911093',(0,.12,1,1)),'aqsa2':('4258930',(.08,.16,.78,1)),'aqsa3':('3911095',(.12,.2,.86,1)),'qubab':('1226973',(0,0,.95,1)),'qubba1':('4657867',(0,.1,1,1)),'qubba2':('4945844',(0,.12,1,1)),'aqwas':('6481240',(.05,.02,.9,1)),'zafaran1':('2835249',(0,.12,1,1)),'zuqaq1':('7033163',(.34,.1,.66,1)),'hajar':('1328645',(0,.1,1,1)),'dhahabi':('108849',(0,.1,1,1)),'ghurub':('3241421',(.1,.12,.9,1)),'zalij':('3147104',(0,.1,1,1)),'sur1':('3146450',(0,.1,1,1)),'janub':('107946',(0,.08,.94,1)),'babd':('1044637',(.1,.02,.76,1)),'bab_gh':('676492',(.1,.02,.74,1))}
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
        im=Image.open(f'assets/photos/{i}.jpg').convert('RGB');W,H=im.size;im=inpaint(im,[(.4735,.633,.4862,.655),(.5885,.6185,.6012,.6405)],4) if n=='bab_n' else inpaint(im,[(.368,.36,.386,.397),(.404,.37,.413,.398),(.4795,.304,.4865,.327)],5) if n=='aqsa2' else im
        cw=w*W;ch=min(H,cw*9/16);cw=ch*16/9;y0=min(y*H,H-ch);im.crop((int(x*W),int(y0),int(x*W+cw),int(y0+ch))).resize((1920,1080),Image.LANCZOS).point(lambda v:int(255*(v/255)**1)).save(f'assets/stills/ph_{n}.png')
if __name__=='__main__':
    '--skip' in sys.argv or stills()
    if 1 or len(sys.argv)<2:
        with ThreadPoolExecutor(4) as ex: list(ex.map(still,[(a,b,'ai') for a,b in K]+[(a,b,'ph') for a,b in KP])); list(ex.map(grade,C))
        print('PREP DONE')
