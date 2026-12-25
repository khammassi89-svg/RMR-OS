"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={i:(1,None) for i in "106448 213836 230698 133111 85754 225766 237672 6952 173056 20773 121877 158384 113407 120219 113004 8837 136545 144675 197226 11722 218870 385408 131162 366136 111281 117745".split()}
C|={'1096':(1,(.1,0,.75)),'36014':(2.8,None),'114722':(1,None),'122542':(1,(0,.1,.78)),'98147':(1,None),'120128':(1,None),'36022':(1,None),'302408':(1,(0,.2,.8),13.6),'250742':(1,None,13.6),'188436':(.3,None,12.2),'197166':(1,None),'111280':(4.8,None),'139047':(1,(0,.4,.6)),'57537':(1,None),'76937':(1,None)}
Q={'palm':(None,[]),'street':(None,[]),'lamps':(None,[]),'site':((0,.26,.68),[]),'zahra':(None,[]),'hall':(None,[]),'columns':(None,[]),'minbar':((.0,.36,.56),[]),'library':(None,[]),'market':(None,[]),'paper':((.27,.385,.6),[]),'ruin':(None,[])}
PH={'bridge':('7771940',(0,.32,.8,1)),'dusk':('5130848',(0,0,1,1)),'piers':('7771934',(.47,.44,.48,1)),'gate':('4976970',(0,.12,1,1)),'gate2':('380136',(0,.08,.94,1)),'arches':('301716',(0,.05,1,1)),'arches2':('756147',(.06,0,.84,1)),'arches3':('2842864',(0,0,.8,1)),'arches4':('2842859',(.32,0,.58,1)),'mihrab':('1835865',(0,0,1,1)),'lattice':('182842',(0,0,1,1)),'carved':('715935',(0,.1,1,1)),'hills':('585945',(.2,.03,.8,1)),'castle':('4547787',(.2,.05,.8,1)),'wheat':('7930871',(0,.12,1,1)),'palms':('4542480',(.25,.1,.75,1)),'corridor':('4259228',(0,.05,1,1)),'cols':('1220665',(0,0,1,1)),'basin':('810430',(0,.2,1,1)),'today':('2009383',(0,.05,.9,1))}
D=['in','right','out','left']
K=[(n+x,D[(i+2*(x!='')+(x=='_c'))%4]) for i,n in enumerate(Q) for x in ('','_b','_c')]
KP=[(n+x,D[(i+2*(x!=''))%4]) for i,n in enumerate(PH) for x in ('','_b')]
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
    n,d,pre=k;b=n.removesuffix('_b').removesuffix('_c');o=f'hf/assets/video/{pre}_{n}.mp4'
    if f'{pre}_{n}' in LEN and not os.path.exists(o): subprocess.run([sys.executable,'kenburns.py',f'assets/stills/{pre}_{b}.png',o+'.t.mp4',d,'13',str(LEN[f'{pre}_{n}']+1.2)],check=True);os.rename(o+'.t.mp4',o)
def inpaint(im,boxes,r=5):
    a=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR);H,W=a.shape[:2];m=np.zeros((H,W),np.uint8)
    for x0,y0,x1,y1 in boxes:m[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=255
    return Image.fromarray(cv2.cvtColor(cv2.inpaint(a,m,r,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB))
def stills():
    os.makedirs('assets/stills',exist_ok=True)
    for n,(c,bx) in Q.items():
        im=Image.open(f'assets/hf_images/{n}.png').convert('RGB');im=inpaint(im,bx) if bx else im;W,H=im.size
        x,y,w=c or (.0,.0,1);im.crop((int(x*W),int(y*H),int((x+w)*W),int(min(H,y*H+w*W*9/16)))).resize((1920,1080),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)).save(f'assets/stills/ai_{n}.png')
    for n,(i,(x,y,w,h)) in PH.items():
        im=Image.open(f'assets/photos/{i}.jpg').convert('RGB');W,H=im.size
        cw=w*W;ch=min(H,cw*9/16);cw=ch*16/9;y0=min(y*H,H-ch);im.crop((int(x*W),int(y0),int(x*W+cw),int(y0+ch))).resize((1920,1080),Image.LANCZOS).point(lambda v:int(255*(v/255)**(.7 if n=='arches4' else 1))).save(f'assets/stills/ph_{n}.png')
if __name__=='__main__':
    '--skip' in sys.argv or stills()
    if 1 or len(sys.argv)<2:
        with ThreadPoolExecutor(4) as ex: list(ex.map(still,[(a,b,'ai') for a,b in K]+[(a,b,'ph') for a,b in KP])); list(ex.map(grade,C))
        print('PREP DONE')
