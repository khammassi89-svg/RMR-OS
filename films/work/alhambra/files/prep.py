"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={i:(1,None) for i in "165947 80292 201359 67722 287510 216134 210602 31440 246486".split()}
C|={'176665':(1,(0,0,.5)),'179344':(1,(.1,0,.62)),'190335':(.5,(.05,.2,.52)),'220945':(1,None),'36098':(5,None),'62545':(.3,None),'140026':(1,(.2,0,.62),15.5),'103396':(1,(0,0,.62),15.5),'160472':(.1,None,11.6),'243399':(2,None,15.5)}
Q={n:(None,[]) for n in 'sahn zuqaq ghouta bab fusayfisa karma ifriz rasas mismar harik ramad mujallad saa saalayl mizwala araba jadid bina hammam manara sahnlayl qubbad shubbak bayt alwah naqqash sanduq'.split()}|{
 'manara':((.02,0,.55),[]),'qubbad':((.15,.0,.7),[]),'jami':((.4,.08,.6),[]),'sahn2':((.38,.38,.55),[]),'zuqaq2':((.42,.38,.58),[]),'bab2':((.22,.1,.58),[]),'fusayfisa2':((.0,.02,.56),[]),'ifriz2':((.42,.22,.56),[]),'karma2':((.3,.05,.62),[]),'rasas2':((.45,.3,.55),[]),'mizan':((.1,.35,.55),[]),'mismar2':((.25,.2,.55),[]),
 'harik2':((.0,.0,.5),[]),'ramad2':((.25,.15,.5),[]),'mujallad2':((.38,.28,.55),[]),'saa2':((.05,.45,.5),[]),'saalayl2':((.14,.04,.5),[]),'mizwala2':((.18,.42,.58),[]),'jadid2':((.25,.4,.55),[]),'bina2':((.0,.42,.55),[])}
PH={'jami':('3120492',(0,.12,1,1)),'jami2':('4033529',(0,.04,.8,1)),'qubba':('4033529',(0,0,.5,1)),'qubba2':('4033529',(.03,0,.66,1)),'saqf':('4033529',(0,.2,.5,1)),'wudu':('1886421',(.08,0,.84,1)),'wudu2':('1886421',(.22,.08,.56,1)),'shajara':('1886421',(.46,0,.5,1)),'riwaq':('4033533',(.42,.05,.58,1)),'riwaq2':('4033533',(.45,.35,.55,1)),'khazna':('3120492',(.05,.17,.5,1)),'khazna2':('3120492',(0,.3,.62,1)),'shaqf':('5141532',(.49,.56,.51,1)),'masamir':('1314070',(0,.1,1,1)),'rufuf':('1157904',(0,.08,1,1))}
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
def fixai(n):
    im=Image.open(f'assets/hf_images/{n}.png').convert('RGB')
    if n=='harik':im=patch(im,(.315,.735,.42,.865),.13,.06);im=inpaint(im,[(.485,.455,.56,.485),(.52,.52,.56,.545)],4)
    if n=='mizwala':im=soft(im,(0,.44,1,.505),2.2);im=inpaint(im,[(.555,.255,.62,.31)],4)
    if n=='ghouta':im=inpaint(im,[(.56,0,.74,.10)],4)
    if n=='karma':im=patch(im,(.615,.85,.70,.93),-.12,.0)
    if n=='manara':im=soft(im,(0,.51,.24,.6),2);im=soft(im,(.385,.44,1,.7),2.5)
    if n=='qubbad':im=soft(im,(.44,.17,.555,.32),3)
    if n=='zuqaq':im=soft(im,(.40,.43,.52,.60),1.5)
    return im
def fixph(i,im):
    if i=='4033529':im=soft(im,(.259,.230,.276,.257),2.5);im=soft(im,(.300,.254,.318,.281),2.5)
    return im
def stills():
    os.makedirs('assets/stills',exist_ok=True)
    for n,(c,bx) in Q.items():
        im=fixai('rasas' if n=='mizan' else n.rstrip('2'));W,H=im.size
        x,y,w=c or (.0,.0,1);im.crop((int(x*W),int(y*H),int((x+w)*W),int(min(H,y*H+w*W*9/16)))).resize((1920,1080),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)).save(f'assets/stills/ai_{n}.png')
    for n,(i,(x,y,w,h)) in PH.items():
        im=Image.open(f'assets/photos/{i}.jpg').convert('RGB');W,H=im.size;im=fixph(i,im)
        cw=w*W;ch=min(H,cw*9/16);cw=ch*16/9;y0=min(y*H,H-ch);im.crop((int(x*W),int(y0),int(x*W+cw),int(y0+ch))).resize((1920,1080),Image.LANCZOS).point(lambda v:int(255*(v/255)**1)).save(f'assets/stills/ph_{n}.png')
if __name__=='__main__':
    '--skip' in sys.argv or stills()
    if 1 or len(sys.argv)<2:
        with ThreadPoolExecutor(4) as ex: list(ex.map(still,[(a,b,'ai') for a,b in K]+[(a,b,'ph') for a,b in KP])); list(ex.map(grade,C))
        print('PREP DONE')
