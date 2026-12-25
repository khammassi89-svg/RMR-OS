"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={'174472':(1,None),'213936':(.5,None),'35119':(1,None),'8813':(2,None),'167920':(1,None),'7217':(1,None),'27400':(1,None),'204172':(1,None),'92843':(.5,None),'62390':(1,None),'217908':(1,None),'128689':(.5,None),'134115':(1,None),'201613':(1,None),
'146644':(1,None),'44414':(1,None),'83830':(3,None),'132996':(1,None),'59540':(1,None),'47163':(1,None),'381413':(1,None),'172609':(1,None),'34488':(1,None),'106248':(1,None),'342104':(1,None),'81447':(.5,None),'325186':(1,None),'7454':(1,None),
'137113':(1,None),'100593':(1,None),'49981':(1,None),'111633':(1,None),'31569':(1,(0,0,.72)),'319751':(1,None),'368458':(1,None),'128192':(1,None),'185219':(1,(.45,.4,.55)),'108554':(1,None),'205011':(1,(.2,.12,.8)),'25649':(1,(0,.1,.85)),'128271':(1,(0,.3,.7)),
'300774':(1,None),'58475':(1,(0,0,.7)),'10809':(1,(0,0,.55)),'27840':(1,None),'211997':(1,(.1,.32,.68)),'50531':(1,None),'49053':(1,(.14,0,.86)),'214592':(5,None),'174999':(1,None,17.5),'213970':(1,(0,.06,.84),17.5),'85159':(.5,None),'135360':(.5,(0,0,.93)),'214942':(1,None),
'156962':(6,None),'71122':(1,None),'17013':(1,None),'127216':(1,None),'348909':(1,None),'49671':(1,None),'119154':(1,None),'88683':(1,None),'197439':(1,None),'91545':(1,None)}
# still: crop (x,y,w) and areas to inpaint (fractions of the full picture)
Q={'town':(None,[]),'mosque':(None,[]),'site':(None,[]),'banner':(None,[]),'shackles':(None,[]),'fort':(None,[]),'camp':(None,[]),'hall':((.0,.0,1),[]),'pits':(None,[]),'spring':(None,[]),'prayer':(None,[]),'thicket':(None,[])}
PH={'minaret':('251183',(0,0,1,1)),'mosque':('411451',(0,.38,.72,1)),'hall':('999149',(0,.2,1,1)),'court':('5559720',(.05,.1,.9,1)),'dune1':('2095287',(0,.3,1,1)),'dune2':('7150369',(0,.25,1,1)),'dune3':('2499011',(0,.49,.6,1))}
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
        cw=w*W;ch=min(H,cw*9/16);cw=ch*16/9;y0=min(y*H,H-ch);im.crop((int(x*W),int(y0),int(x*W+cw),int(y0+ch))).resize((1920,1080),Image.LANCZOS).save(f'assets/stills/ph_{n}.png')
if __name__=='__main__':
    '--skip' in sys.argv or stills()
    if 1 or len(sys.argv)<2:
        with ThreadPoolExecutor(4) as ex: list(ex.map(still,[(a,b,'ai') for a,b in K]+[(a,b,'ph') for a,b in KP])); list(ex.map(grade,C))
        print('PREP DONE')
