"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={'309258':(0,None),'203712':(1,(0,0,.55)),'226496':(1,None),'348144':(1,None),'63342':(1,None),'151744':(1,None),'2780':(1,None),'1701':(1,None),'53126':(1,None),'28245':(1,None),'166439':(1,None),'42084':(0,None),'273317':(.5,None),'203926':(1,None),'232357':(1,None),
'134201':(0,None),'134199':(1,(0,.1,.7)),'231006':(1,None),'212253':(1,None),'231737':(8,None,16),'66506':(3,None,16),'45567':(1,(.33,.1,.65),16),'192011':(1,(.2,.2,.6)),'128121':(1,None),'118033':(3,(.3,0,.7)),'22226':(1,(0,0,.85)),'57400':(1,None),'214855':(1,(.2,.05,.7)),'144674':(1,None),
'182136':(6.3,None),'351544':(3,None),'190120':(1,None),'152483':(1,(.25,.1,.7)),'92330':(1,None),'103447':(1,(.02,.1,.8)),'61146':(1,None),'133093':(1,None),'33893':(5,None),'210305':(1,None),'2219':(1,(0,0,.8))}
Q={'letter':(1,0,0,None),'market':(1,1,0,None),'lane':(1,0,1,(.235,.44,.55)),'camp':(1,1,1,None),'snowtown':(2,0,0,None),'mosque':(2,1,0,None),'ship':(2,0,1,(.03,.06,.88)),'fezhouse':(2,1,1,None),'hall':('hall',0,0,None)}
PH={'alcazaba':('7427510',(0,.12,.98,1)),'comares':('3689538',(0,0,1,1)),'pool':('85214',(0,.02,1,1)),'gate':('182837',(0,0,1,1)),'arch':('182840',(.05,0,.9,.9)),'door':('4517680',(0,.08,1,1)),'muqarnas':('1588842',(.03,0,.95,1)),'columns':('503198',(0,.1,1,1)),
'stucco':('4968922',(0,.1,1,1)),'inscr':('2179526',(0,.25,1,1)),'ghalib':('277781',(0,.2,1,1)),'pattern':('1666991',(0,.1,1,1)),'mirador':('402358',(0,.03,.93,1)),'ceiling':('1437189',(0,.05,1,1)),'towers':('872600',(0,.15,.95,1)),'walk':('4259228',(0,.08,1,1)),'tiles':('4286970',(0,.15,1,1)),'windows':('402359',(.18,0,.82,1)),'alhamra':('1285671',(.14,.16,.52,1)),'shield':('4286970',(.2,.05,.6,1))}
CLONE={'snowtown':(.50,.39,.54,.425,-.05)}  # specks on the wall walk: copy the clean battlement beside them
D=['in','right','out','left']
K=[(n+x,D[(i+2*(x!=''))%4]) for i,n in enumerate(Q) for x in ('','_b')]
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
    n,d,pre=k;b=n.removesuffix('_b');o=f'hf/assets/video/{pre}_{n}.mp4'
    if f'{pre}_{n}' in LEN and not os.path.exists(o): subprocess.run([sys.executable,'kenburns.py',f'assets/stills/{pre}_{b}.png',o+'.t.mp4',d,'13',str(LEN[f'{pre}_{n}']+1.2)],check=True);os.rename(o+'.t.mp4',o)
def inpaint(im,boxes,r=5):
    a=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR);H,W=a.shape[:2];m=np.zeros((H,W),np.uint8)
    for x0,y0,x1,y1 in boxes:m[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=255
    return Image.fromarray(cv2.cvtColor(cv2.inpaint(a,m,r,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB))
def stills():
    os.makedirs('assets/stills',exist_ok=True)
    for n,(g,cx,cy,c) in Q.items():
        im=Image.open(f'raw/{g if g=="hall" else "g%d"%g}.png').convert('RGB');W,H=im.size;im=im if g=='hall' else im.crop((cx*(W//2+8)+4,cy*(H//2+8)+4,W//2-12+cx*(W//2+8),H//2-12+cy*(H//2+8)));W,H=im.size
        c=c or (.01,.01,.98)
        x,y,w=c;im=im.crop((int(x*W),int(y*H),int((x+w)*W),int(min(H,y*H+w*W*9/16))))
        if n in CLONE: x0,y0,x1,y1,d=CLONE[n];W,H=im.size;im.paste(im.crop((int((x0+d)*W),int(y0*H),int((x1+d)*W),int(y1*H))),(int(x0*W),int(y0*H)))
        im.resize((1920,1080),Image.LANCZOS).save(f'assets/stills/ai_{n}.png')
    for n,(i,(x,y,w,h)) in PH.items():
        im=Image.open(f'assets/photos/{i}.jpg').convert('RGB');W,H=im.size
        cw=w*W;ch=min(H,cw*9/16);cw=ch*16/9;y0=min(y*H,H-ch);im.crop((int(x*W),int(y0),int(x*W+cw),int(y0+ch))).resize((1920,1080),Image.LANCZOS).save(f'assets/stills/ph_{n}.png')
if __name__=='__main__':
    '--skip' in sys.argv or stills()
    if 1 or len(sys.argv)<2:
        with ThreadPoolExecutor(4) as ex: list(ex.map(still,[(a,b,'ai') for a,b in K]+[(a,b,'ph') for a,b in KP])); list(ex.map(grade,C))
        print('PREP DONE')
