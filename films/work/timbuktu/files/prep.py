"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={i:(1,None) for i in "3065 7612 25780 69306 108222 110727 126545 128114 154639 209626 283737".split()}
C|={'20288':(1,(0,0,.84)),'26994':(1,(.04,0,.88)),'38378':(0,None),'56261':(.3,(.08,0,.84),13),'130989':(3,None,13),'285736':(8,None,13),'174523':(1,(.2,.05,.78)),'208922':(1,(0,.3,.68)),
 '258056':(1,(0,.28,.72)),'303369':(0,(.2,.46,.52)),'87223':(1,(0,0,.85))}
# AI stills: grid number, quadrant, crop
G={'sanadiq':(1,0,0,(.04,.06,.9)),'sunduq':(1,1,0,(.05,.05,.9)),'makhzan':(1,0,1,(.05,.08,.9)),'makhzan2':(1,0,1,(.28,.38,.46)),'milh':(1,1,1,(.05,.08,.9)),'sunduq2':(1,1,0,(.25,.2,.62)),
 'rufuf':(2,0,0,(.05,.05,.88)),'maktab':(2,1,0,(.05,.05,.9)),'bab':(2,0,1,(.05,.05,.9)),'qayd':(2,1,1,(.05,.08,.9)),'mizan':(2,1,0,(.5,.06,.45)),'qalam':(2,1,0,(.1,.05,.55)),'rufuf2':(2,0,0,(.42,.3,.4)),
 'sitar':(3,0,0,(.05,.05,.9)),'hufra':(3,1,0,(.05,.08,.9)),'araba':(3,0,1,(.04,.05,.92)),'ramad':(3,1,1,(.04,.06,.9)),'sitar2':(3,0,0,(.29,.1,.27)),'ramad2':(3,1,1,(.45,.4,.5)),
 'madina':(4,0,0,(.08,.06,.84)),'zuqaq':(4,1,0,(.06,.06,.86)),'jami':(4,0,1,(.08,.06,.84)),'akwakh':(4,1,1,(.07,.06,.85)),'midhana':(4,0,0,(.27,.08,.5)),'tariq':(4,1,0,(.12,.15,.45))}
Q={n:(None,[]) for n in G}
PH={'qarib':('230320',(0,.14,1,1)),'qarib2':('164977',(.2,.25,.8,1)),'qarib3':('7453508',(0,.2,.8,1)),'nahr':('436253',(0,.12,.72,1)),'raml':('2435404',(0,.05,.6,1)),'raml2':('3436700',(0,.15,1,1)),'raml3':('9019840',(0,.12,1,1)),'raml4':('9985132',(0,.12,1,1)),
 'jamal':('4134934',(.1,.2,.85,1)),'qafila':('4483792',(.1,.2,.9,1)),'rakib':('3223302',(.3,.05,.7,1)),'khizana':('4222848',(.2,.12,.8,1)),
 'kutub':('4812032',(0,.1,1,1)),'kutub2':('1157904',(0,.1,1,1)),'kutub3':('1157913',(0,.08,1,1)),'kutub4':('8405721',(0,.08,1,1)),'makhtut':('3348945',(0,.05,1,1)),'makhtut2':('3348945',(.1,.12,.45,1)),'khatt':('2477164',(0,.05,1,1)),'nasikh':('7832776',(0,.28,.72,1)),
 'tibr':('3831869',(0,.05,1,1)),'dhahab':('4333047',(0,.05,1,1)),'dhahab2':('2269846',(0,.1,1,1)),'qasr':('1542831',(0,.02,1,1)),'sur':('2809965',(.5,.02,.5,1)),'atlas':('4030733',(0,.05,1,1)),'qasaba':('1188570',(0,.05,1,1)),'jabal':('4927555',(0,.02,1,1)),
 'masjid':('4918753',(0,.02,1,1)),'qufl':('1587863',(0,.05,1,1)),'silsila':('109302',(0,.1,1,1)),'misbah':('2903830',(0,.12,1,1)),'kukh':('80758',(0,.1,1,1))}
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
FIX={}
PAT={}
AFIX={'akwakh':[(.425,.6,.455,.66)]}
APAT={'bab':[(.455,.445,.585,.585,0,.148)]}
def stills():
    os.makedirs('assets/stills',exist_ok=True)
    for n,(g,qx,qy,(x,y,w)) in G.items():
        im=Image.open(f'raw/g{g}.png').convert('RGB');W,H=im.size[0]//2,im.size[1]//2;im=im.crop((qx*W+8,qy*H+8,qx*W+W-8,qy*H+H-8));W,H=im.size;im=inpaint(im,AFIX[n],6) if n in AFIX else im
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
