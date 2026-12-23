"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
C={ # id: (start, crop)
'234016':(1,None),'381543':(2,None),'275871':(1,None),'58844':(1,None),'42565':(3,None),'88560':(8,None),'367099':(0,None),'232267':(2,None),'230033':(5,None),
'126449':(5,(.1,0,.85)),'201424':(5,None),'182970':(3,None),'31629':(0,None),'140111':(2,None),'145260':(3,None),'171879':(3,None),'112058':(1,None),'188912':(2,None),
'8876':(2,(0,0,.6)),'4710':(3,None),'211302':(12,(0,0,.78)),'117628':(6,None),'47173':(20,None),'199374':(4,(.12,.05,.75)),'215021':(0,None),'386858':(0,None),
'65097':(4,(.25,0,.75)),'70899':(4,(.52,.1,.48)),'93527':(14,None),'122706':(3,(.45,.25,.55)),'53127':(8,None),'181916':(5,None),'164360':(14,(.38,.24,.62))}
Q={'letter':('gridA',0,0,(.23,.2,.76)),'helmet':('gridA',1,0,None),'akka':('gridA',0,1,None),'dimashq':('gridA',1,1,None),
'hall':('gridB',0,0,None),'street':('gridB',1,0,None),'baghdad':('gridB',0,1,None),'tent':('gridB',1,1,(.03,.1,.52)),
'gate':('gate',None,None,(.21,0,.55)),'spring':('spring',None,None,None),'citadel':('citadel',None,None,(0,.05,.82)),'camp':('camp',None,None,None)}
K=[('letter','in'),('letter2','right'),('helmet','in'),('helmet2','left'),('akka','right'),('akka2','in'),('dimashq','in'),('dimashq2','left'),('hall','in'),('hall2','right'),('street','in'),('street2','out'),
('baghdad','left'),('tent','in'),('gate','out'),('gate2','right'),('spring','in'),('spring2','left'),('citadel','in'),('citadel2','left'),('camp','right'),('camp2','in')]
def grade(i):
    o=f'hf/assets/video/p{i}.mp4'
    if os.path.exists(o):return
    s,c=C[i];src=f'assets/pixabay/{i}.mp4'
    if c:
        t=f'raw/c_{i}.mp4';x,y,w=c
        subprocess.run(['ffmpeg','-y','-v','error','-ss',str(s),'-i',src,'-t','10.2','-an','-vf',f'crop=iw*{w}:iw*{w}*9/16:iw*{x}:ih*{y}','-c:v','libx264','-crf','14','-preset','fast',t],check=True);src,s=t,0
    subprocess.run(['bash','media_prep.sh','grade',src,o,str(s)],check=True)
def still(k):
    n,d=k;b=n.rstrip('23');o=f'hf/assets/video/ai_{n}.mp4'
    if not os.path.exists(o): subprocess.run(['/home/user/OpenMontage/.venv/bin/python','kenburns.py',f'assets/stills/{b}.png',o,d],check=True)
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
