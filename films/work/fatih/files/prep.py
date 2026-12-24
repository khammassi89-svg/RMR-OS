"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import cv2,numpy as np
C={'186070':(3,None),'365737':(10,None),'228447':(0,None),'4754':(5,None),'155554':(9.5,(0,.42,.7)),'306154':(6,None),'273362':(8,None),'260435':(3,None),'244491':(2,None),
'217519':(2,(0,0,.74)),'245202':(2,None),'50784':(12,None),'175913':(10,(.1,0,.7)),'328176':(3,None),'201015':(0,None),'58480':(22,(.17,0,.8)),'292575':(5,None),'99385':(12,None),'136783':(0,None),
'86629':(0,(.1,.05,.9)),'240051':(14,None),'1911':(3,None),'33599':(13,None),'220133':(0,(0,0,.86)),'211721':(0,(0,0,.86)),'100256':(8,(0,0,.9)),'200450':(14,(.1,.28,.7)),'35264':(0,(0,.28,.72)),
'228691':(5,None),'50986':(0,None),'217491':(0,None),'54097':(1,None),'104192':(2,(.04,.035,.93)),'41284':(3,(0,.3,.7)),'88467':(2,None),'220121':(2,(0,0,.9)),'136688':(6,None),'123043':(1,None),'140113':(8,None)}
LONG=('33599','1911','245202')   # verse background: 3 long shots
Q={'walls':('walls2',None),'walls2':('walls1',(.42,.42,.58)),'fort':('fort2',None),'cannon':('cannon1',None),'cannon2':('cannon2',None),'chain':('chain1',None),'chain2':('chain2',None),'track':('track1',(.03,0,.9)),
'track2':('track2',(0,.25,.75)),'ship':('ship2',None),'ship2':('ship1',(.1,0,.75)),'camp':('camp2',None),'lib':('lib2',None),'lib2':('lib1',(.2,.42,.58)),'sofia':('sofia1',(.18,.1,.52)),'mosque':('mosque',None),'fleet':('fleet',None)}
K=[('walls','right'),('walls_b','in'),('walls2','in'),('fort','in'),('cannon','in'),('cannon2','left'),('chain','right'),('chain2','in'),('track','in'),('track2','in'),('ship','left'),('ship2','in'),('camp','in'),('lib','in'),('lib2','left'),('sofia','in'),('mosque','left'),('mosque_b','in'),('fleet','right'),('fort_b','left'),('chain_b','in'),('track_b','right'),('walls2_b','left')]
def grade(i):
    o=f'hf/assets/video/p{i}.mp4'
    if os.path.exists(o):return
    s,c=C[i];src=f'assets/pixabay/{i}.mp4';L='20' if i in LONG else '10'
    if c:
        t=f'raw/c_{i}.mp4';x,y,w=c
        subprocess.run(['ffmpeg','-y','-v','error','-ss',str(s),'-i',src,'-t','10.2','-an','-vf',f'crop=iw*{w}:iw*{w}*9/16:iw*{x}:ih*{y}','-c:v','libx264','-crf','14','-preset','veryfast',t],check=True);src,s=t,0
    subprocess.run(['bash','media_prep.sh','grade',src,o,str(s),L],check=True)
def still(k):
    n,d=k;b=n.removesuffix('_b');o=f'hf/assets/video/ai_{n}.mp4'
    if not os.path.exists(o): subprocess.run(['bash','media_prep.sh','still',f'assets/stills/{b}.png',o,d,'10'],check=True)
def stills():
    os.makedirs('assets/stills',exist_ok=True)
    for n,(f,c) in Q.items():
        im=Image.open(f'assets/hf_images/{f}.png').convert('RGB');W,H=im.size
        if n=='sofia':   # a leftover minaret tip
            a=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR);m=np.zeros((H,W),np.uint8);m[int(.215*H):int(.355*H),int(.628*W):int(.65*W)]=255
            im=Image.fromarray(cv2.cvtColor(cv2.inpaint(a,m,7,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB))
        SP={'ship2':(.57,.6,1,.7),'track':(0,.18,1,.25)}   # town lights on the horizon: spot inpaint
        if n in SP:
            a=np.array(im);x0,y0,x1,y1=[int(v*k) for v,k in zip(SP[n],(W,H,W,H))];g=a.max(2).astype(np.uint8);d=g.astype(int)-cv2.medianBlur(g,15)
            m=np.zeros((H,W),np.uint8);m[y0:y1,x0:x1]=(d[y0:y1,x0:x1]>14)*255
            if n=='track': m[:,int(.36*W):int(.5*W)]=0   # keep the moon's reflection
            im=Image.fromarray(cv2.inpaint(a,cv2.dilate(m,np.ones((5,5),np.uint8)),5,cv2.INPAINT_TELEA))
        if c: x,y,w=c;im=im.crop((int(x*W),int(y*H),int((x+w)*W),int(y*H+w*W*9/16)))
        im.resize((1920,1080),Image.LANCZOS).save(f'assets/stills/{n}.png')
if __name__=='__main__':
    stills()
    with ThreadPoolExecutor(4) as ex: list(ex.map(grade,C)); list(ex.map(still,K))
    print('PREP DONE')
