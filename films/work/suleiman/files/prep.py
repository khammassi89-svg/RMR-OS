"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={'87050':(3,None),'177223':(20,None),'107239':(1,None),'236738':(18,None),'231494':(8,None),'144866':(5,None),'216017':(6,None),'53580':(12,None),'368693':(20,None),'33592':(5,None),
'107240':(6,(.12,.2,.7)),'314356':(5,None),'316045':(3,None),'360833':(0,None),'322964':(20,None),'8623':(6,None),'170268':(2,(.3,0,.55)),'226711':(1,(.2,0,.55)),'172860':(1,(.1,.02,.5)),'238543':(5,(.36,.3,.5)),
'328178':(3,None),'134202':(1,None),'111263':(9,None),'222229':(9,None),'136182':(0,None),'101852':(3,None),'85516':(3,(0,.4,.5)),'219164':(1,(0,0,.85)),'56326':(0,(0,0,.75)),'28664':(2,None),'307036':(3,None),
'222226':(0,(0,.2,.8)),'198358':(5,None),'186115':(5,None),'119252':(3,None),'161385':(5,None),'88747':(0,None),'144680':(0,None),'218508':(3,None),'168313':(3,None),'128306':(20,(0,.3,.45)),
'11168':(1,None),'16135':(0,(0,.05,.72)),'203196':(5,None),'91128':(2,None),'286552':(10,None),'127129':(1,(.42,0,.58)),'199526':(5,None),'229465':(1,(.28,0,.42))}
Q={'desk':(1,0,0,None),'divan':(1,1,0,(.05,.08,.92)),'belgrad':(1,0,1,None),'rodos':(1,1,1,(.13,.3,.5)),'cannon':(2,0,0,(.02,.02,.96)),'keys':(2,1,0,(.02,.03,.95)),'fleet':(2,0,1,(.02,.02,.96)),'book':(2,1,1,(.02,.02,.95)),
'site':(3,1,0,(.02,.02,.95)),'kitchen':(3,0,1,(.02,.02,.96)),'court':(3,1,1,(.02,.02,.95))}
PH={'hill':('889640',(.0,0,.95,.585)),'front':('9939688',(0,.16,1,None)),'side':('3995634',(.02,.1,.96,None)),'in':('4930644',(.12,.0,.76,None)),'dusk':('4076048',(0,.12,1,None)),'dome2':('4184691',(.03,.12,.9,None))}
K=[('desk','in'),('desk_b','left'),('divan','out'),('divan_b','right'),('belgrad','in'),('belgrad_b','right'),('rodos','in'),('rodos_b','left'),('cannon','right'),('cannon_b','in'),('keys','in'),('keys_b','left'),('fleet','in'),('fleet_b','right'),
('book','in'),('book_b','right'),('site','right'),('kitchen','in'),('court','in'),('court_b','right')]
KP=[('hill','in'),('hill_b','right'),('front','in'),('front_b','out'),('side','left'),('side_b','in'),('in','out'),('in_b','in'),('dusk','right'),('dusk_b','in'),('dome2','in'),('dome2_b','left')]
def grade(i):
    o=f'hf/assets/video/p{i}.mp4'
    if os.path.exists(o):return
    s,c=C[i];src=f'assets/pixabay/{i}.mp4'
    if c:
        t=f'raw/c_{i}.mp4';x,y,w=c
        subprocess.run(['ffmpeg','-y','-v','error','-ss',str(s),'-i',src,'-t','10.2','-an','-vf',f'crop=iw*{w}:iw*{w}*9/16:iw*{x}:min(ih*{y}\\,ih-iw*{w}*9/16),scale=1920:1080','-c:v','libx264','-crf','14','-preset','veryfast',t],check=True);src,s=t,0
    subprocess.run(['bash','media_prep.sh','grade',src,o,str(s),'10'],check=True)
def still(k):
    n,d,pre=k;b=n.removesuffix('_b');o=f'hf/assets/video/{pre}_{n}.mp4'
    if not os.path.exists(o): subprocess.run(['bash','media_prep.sh','still',f'assets/stills/{pre}_{b}.png',o,d,'10'],check=True)
def inpaint(im,boxes,r=5):
    a=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR);H,W=a.shape[:2];m=np.zeros((H,W),np.uint8)
    for x0,y0,x1,y1 in boxes:m[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=255
    return Image.fromarray(cv2.cvtColor(cv2.inpaint(a,m,r,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB))
def stills():
    os.makedirs('assets/stills',exist_ok=True)
    for n,(g,cx,cy,c) in Q.items():
        im=Image.open(f'raw/g{g}.png').convert('RGB');W,H=im.size;im=im.crop((cx*(W//2+7),cy*(H//2+7),W//2-7+cx*(W//2+7),H//2-7+cy*(H//2+7)))
        if n in FIX: im=inpaint(im,FIX[n])
        if n=='book':   # the page lines are only texture: soften them so no script can be read
            a=np.array(im);b=cv2.GaussianBlur(a,(0,0),3.2);H,W=a.shape[:2];m=np.zeros((H,W),np.float32)
            cv2.fillPoly(m,[np.array([[.2,.24],[.41,.24],[.77,.61],[.75,.66],[.36,.73],[.18,.32]])*[W,H]][0].astype(np.int32)[None],1);m=cv2.GaussianBlur(m,(0,0),8)[...,None]
            im=Image.fromarray((a*(1-m)+b*m).astype(np.uint8))
        W,H=im.size
        if c: x,y,w=c;im=im.crop((int(x*W),int(y*H),int((x+w)*W),int(min(H,y*H+w*W*9/16))))
        im.resize((1920,1080),Image.LANCZOS).save(f'assets/stills/ai_{n}.png')
    for n,(i,(x,y,w,h)) in PH.items():
        im=Image.open(f'assets/photos/{i}.jpg').convert('RGB');W,H=im.size
        cw=w*W;ch=cw*9/16
        if h: ch=h*H;cw=min(cw,ch*16/9)
        y0=min(y*H,H-ch);im.crop((int(x*W),int(y0),int(x*W+cw),int(y0+ch))).resize((1920,1080),Image.LANCZOS).save(f'assets/stills/ph_{n}.png')
FIX={'fleet':[(.783,.655,.803,.735),(.7,.61,.72,.66)],'rodos':[(.24,.69,.265,.79)],'belgrad':[(.51,.19,.535,.235),(.115,.505,.15,.535)]}
if __name__=='__main__':
    import sys
    stills()
    if len(sys.argv)<2:
        with ThreadPoolExecutor(4) as ex: list(ex.map(grade,C)); list(ex.map(still,[(a,b,'ai') for a,b in K]+[(a,b,'ph') for a,b in KP]))
        print('PREP DONE')
