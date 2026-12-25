"""Grade the chosen clips (in-point, optional crop as fractions x0,y0,w) and cut the Ken Burns stills."""
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter
import cv2,numpy as np
C={'206910':(1,None),'23526':(1,None),'185860':(1,None,17),'237116':(0,None,17),'41646':(1,None,17),'23334':(1,None),'19621':(1,None),'63242':(1,None),'66151':(2,(.08,.05,.85)),'339093':(1,(.02,.0,.95)),'7455':(1,(.33,.32,.4)),
'122689':(1,(0,0,.9)),'337244':(1,(.05,.32,.62)),'20299':(1,(.1,0,.68)),'124059':(1,(0,.05,.62)),'248445':(.5,None),'234450':(1,None),'38106':(1,None),'125113':(1,None),'213398':(1,(.22,.02,.73)),'172472':(4,None),'197912':(1,(.1,0,.78)),
'209004':(0,None),'275640':(1,(0,0,.98)),'213633':(1,None),'161446':(1,None),'118422':(0,(0,0,.62)),'12090':(1,None),'67767':(0,None),'30482':(1,None),'124061':(3,None),'334652':(2,(0,.55,1)),'233770':(1,None),'223274':(1,None),'181817':(1,None),
'233876':(1,None),'221870':(1,None),'234784':(1,None),'155525':(1,None),'296296':(1,None),'114962':(1,None),'29829':(1,None),'178078':(1,(0,.45,1)),'141367':(1,None),'44867':(1,None)}
# still: crop (x,y,w) and areas to inpaint (fractions of the full picture)
Q={'sousse':((.215,.2,.76),[]),'tablet':(None,[]),'study':(None,[]),'tray':(None,[]),'throne':(None,[]),'kufa':(None,[(.457,.43,.476,.45),(.469,.443,.488,.462)]),'books':(None,[]),'qayrawan':(None,[]),'amirhall':((.125,.07,.8),[]),
'syracuse':((.226,.2,.77),[]),'kurrath':(None,[]),'camp':(None,[]),'pen':(None,[]),'palermo':(None,[(.736,.66,.75,.68)]),'fleet':(None,[]),'madina':(None,[]),'council':(None,[]),'qadi':(None,[]),'quay':((.42,.25,.57),[]),'gate':((.19,.24,.62),[])}
PH={}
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
