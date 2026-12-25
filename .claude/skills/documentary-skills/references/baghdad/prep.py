"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={'105026': (1, None), '114737': (1, None), '114825': (1, None), '116457': (1, None), '120998': (1,(.2,.1,.6)), '12591': (4, (0, 0, 0.85)), '130293': (1, (0, 0, 0.75)), '130455': (1, None), '136481': (1, None), '136482': (1, None), '143858': (1, None), '146173': (1, (0.4, 0.2, 0.6)), '148680': (1, None), '150531': (1, None), '151179': (0.5, (0.05, 0.05, 0.9)), '154744': (0.3, (0, 0, 0.75)), '16278': (5, (.1, .42, .6)), '16288': (1, None), '167924': (1, None), '17150': (1, None), '17746': (1, None), '185092': (1, None), '18534': (1, None), '186391': (1, None), '187070': (1, None, 17.5), '206138': (1, None), '209108': (1, None), '216442': (1, (0, 0, 0.8)), '216578': (1, (0.2, 0, 0.56), 17.5), '22070': (1, (0.1, 0.05, 0.85)), '223788': (1, None), '22672': (1, None), '229521': (1, None), '231806': (1,(0,.05,.42)), '235177': (1, (0.1, 0, 0.8)), '241933': (1, None), '242415': (1, None), '244872': (1, None), '26760': (1, (0.42, 0.1, 0.58)), '283431': (0.3, (0.1, 0, 0.6)), '30033': (1, None), '30218': (1, None), '326743': (1, None), '335491': (1, None), '344960': (0.5, (0.3, 0, 0.7)), '349990': (1, (0, 0.1, 0.8)), '363': (3, None), '369739': (1, None), '374808': (1, None), '37655': (1, None), '38460': (1, (0.45, 0.2, 0.55)), '43015': (1, (0.05, 0, 0.9)), '50746': (1, None), '60730': (1, (0, 0, 0.8)), '65932': (0.3, (0, 0, 0.92)), '65935': (1, None), '68405': (1, None), '72596': (1, None), '74233': (1, None), '77340': (5,None), '84015': (1, None), '8625': (1, None)}
Q={'city':(None,[]),'fireplan':(None,[]),'ash':(None,[]),'gate':(None,[]),'palace':(None,[]),'library':(None,[]),'bricks':(None,[]),'bazaar':(None,[(.61,.70,.69,.785)]),'desk':((0.05,.18,.82),[]),'madrasa':(None,[(.422,.842,.446,.870)]),'street':(None,[]),'channel':(None,[])}
PH={'bagsun':('2137848',(.5,.29,.5,1)),'wall':('4587651',(.25,.05,.68,1)),'arches':('6741596',(0,.05,1,1)),'carved':('4580778',(0,.05,1,1)),'book2':('8405721',(0,.1,1,1)),'books':('1866844',(0,.1,1,1)),'astro':('2630491',(0,.1,1,1)),'dark':('4516614',(0,.2,1,1)),'court':('1717190',(0,.1,1,1)),'court2':('484481',(0,.2,1,1)),'books3':('4515917',(0,.1,1,1))}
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
        cw=w*W;ch=min(H,cw*9/16);cw=ch*16/9;y0=min(y*H,H-ch);im.crop((int(x*W),int(y0),int(x*W+cw),int(y0+ch))).resize((1920,1080),Image.LANCZOS).point(lambda v:int(255*(v/255)**(.55 if n=='court' else 1))).save(f'assets/stills/ph_{n}.png')
if __name__=='__main__':
    '--skip' in sys.argv or stills()
    if 1 or len(sys.argv)<2:
        with ThreadPoolExecutor(4) as ex: list(ex.map(still,[(a,b,'ai') for a,b in K]+[(a,b,'ph') for a,b in KP])); list(ex.map(grade,C))
        print('PREP DONE')
