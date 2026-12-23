"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
C={ # id: (start, crop)
'197492':(8,None),'146323':(5,(0,.2,.8)),'83880':(4,None),'139355':(4,(.303,.3,.47)),'280932':(0,None),'16453':(4,None),'184475':(6,None),'184481':(5,None),
'98150':(2,None),'120441':(3,None),'31925':(10,None),'129822':(2,None),'184008':(1,None),'178722':(3,None),'178710':(10,None),'130877':(8,None),'172597':(0,None),'273289':(0,(.14,.06,.86)),
'225519':(0,(0,.05,.75)),'201779':(3,(.05,.07,.86)),'37724':(0,None),'7612':(4,None),'69307':(2,None),'16138':(0,None),'178707':(20,None),'169436':(1,None),'111508':(3,None),
'214576':(8,None),'258799':(5,None),'201308':(10,(0,.05,.49)),'141825':(4,(0,.06,.78)),'3927':(1,None),'182190':(1,(0,0,.72)),'91064':(1,None)}
Q={'palace':('gridA',0,0,None),'paper':('gridA',1,0,None),'marrakush':('gridA',0,1,None),'strait':('gridA',1,1,None),
'seville':('gridB',0,0,None),'camp':('gridB',1,0,None),'courtyard':('gridB',0,1,None),'cell':('gridB',1,1,None)}
K=[('palace','in'),('palace2','left'),('paper','in'),('paper2','right'),('marrakush','right'),('marrakush2','in'),('strait','left'),('strait2','in'),('seville','right'),('seville2','in'),
('camp','in'),('camp2','left'),('courtyard','in'),('courtyard2','out'),('cell','in'),('cell2','left')]
def grade(i):
    o=f'hf/assets/video/p{i}.mp4'
    if os.path.exists(o):return
    s,c=C[i];src=f'assets/pixabay/{i}.mp4'
    if c:
        t=f'raw/c_{i}.mp4';x,y,w=c
        subprocess.run(['ffmpeg','-y','-v','error','-ss',str(s),'-i',src,'-t','13.2','-an','-vf',f'crop=iw*{w}:iw*{w}*9/16:iw*{x}:ih*{y}','-c:v','libx264','-crf','14','-preset','fast',t],check=True);src,s=t,0
    subprocess.run(['bash','media_prep.sh','grade',src,o,str(s)]+(['13'] if i in ('184481','129822','98150','182190') else []),check=True)   # verse background: 3 long shots
def still(k):
    n,d=k;b=n.rstrip('23');o=f'hf/assets/video/ai_{n}.mp4'
    if not os.path.exists(o): subprocess.run(['bash','media_prep.sh','still',f'assets/stills/{b}.png',o,d,'12' if n=='palace2' else '10'],check=True)
os.makedirs('assets/stills',exist_ok=True)
for n,(f,gx,gy,c) in Q.items():
    im=Image.open(f'assets/hf_images/{f}.png').convert('RGB');W,H=im.size
    if gx is not None: im=im.crop((gx*W//2+8*gx+(0 if gx else 0),gy*H//2+6*gy,(gx+1)*W//2-8*(1-gx),(gy+1)*H//2-6*(1-gy)))
    W,H=im.size
    if c: x,y,w=c; im=im.crop((int(x*W),int(y*H),int((x+w)*W),min(H,int(y*H+w*W*9/16))))
    im.resize((1920,1080),Image.LANCZOS).save(f'assets/stills/{n}.png')
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex: list(ex.map(grade,C)); list(ex.map(still,K))
    print('PREP DONE')
