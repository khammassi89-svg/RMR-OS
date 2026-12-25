"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={i:(1,None) for i in "302963 83527 2629 144208 135659 105427 156380 16504 27780 230060 85373 143419 21791 189813 203449 2336 253486 135524 191999 102693 133134".split()}
C|={'54338':(1,(.33,0,.67)),'105408':(1,(0,0,.75)),'31460':(3,(.1,0,.76)),'3742':(5,None),'45595':(4,None),'3068':(3,None),'48049':(1,None),'105673':(1,(0,.25,.62)),'226957':(6,(.15,.15,.85)),'145286':(.8,None),'236235':(1,None,13.6),'219269':(.2,None,13.6),'215451':(.2,None,13.6)}
Q={n:(None,[]) for n in 'tent nest fustat bells hall capital dome desk burn'.split()}|{'riwaq':((0,.27,.72),[])}
PH={'azhar':('3574221',(0,.02,.8,1)),'azhar2':('2292512',(0,.08,1,1)),'azhar3':('2292512',(.38,.1,.62,1)),'azhar4':('3574221',(.3,.08,.5,1)),'skyline':('1980350',(.05,.12,.95,1)),'skyline2':('6879990',(0,.2,.62,1)),'tulun':('2292514',(0,.12,1,1)),'tulun2':('2292515',(.12,.24,.88,1)),'tulun3':('3088057',(0,.08,1,1)),'tulun4':('476',(.2,.4,.74,1)),'court':('2292515',(.44,.22,.56,1)),'dusk':('4359904',(0,.1,1,1)),'nile':('378495',(.1,.05,.9,1)),'sail':('2637992',(0,.1,1,1)),'sand':('3344729',(.1,0,.9,1)),'lamp':('3434919',(0,.12,1,1)),'sunset':('7259940',(0,.1,1,1)),'sail2':('4369903',(.2,0,.8,1)),'manu':('2477164',(0,0,1,1)),'door':('677194',(0,0,1,1)),'aswan':('495098',(0,.12,1,1)),'night':('1635289',(0,.05,1,1)),'write':('7832776',(.12,.32,.66,1)),'sail3':('5692036',(.1,0,.9,1)),'lanterns':('4269151',(0,.1,1,1)),'quran':('586569',(.12,.2,.88,1))}
BX=[(.582,.602,.683,.642),(.580,.643,.684,.674)]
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
        im=Image.open(f'assets/photos/{i}.jpg').convert('RGB');im=clone(im) if n=='azhar2' else im;W,H=im.size
        cw=w*W;ch=min(H,cw*9/16);cw=ch*16/9;y0=min(y*H,H-ch);im.crop((int(x*W),int(y0),int(x*W+cw),int(y0+ch))).resize((1920,1080),Image.LANCZOS).point(lambda v:int(255*(v/255)**1)).save(f'assets/stills/ph_{n}.png')
if __name__=='__main__':
    '--skip' in sys.argv or stills()
    if 1 or len(sys.argv)<2:
        with ThreadPoolExecutor(4) as ex: list(ex.map(still,[(a,b,'ai') for a,b in K]+[(a,b,'ph') for a,b in KP])); list(ex.map(grade,C))
        print('PREP DONE')
