"""Writes the SCENES dict of tactics.py for the al-Zahrawi film."""
import math,re,sys
sys.path.insert(0,'.')
from make_map import world_px
C=(-3.0,16.77);Z=13;CX,CY=world_px(*C,Z);N=256*2**Z
def ll(x,y):
    X,Y=CX+x*1.15,CY+y*1.15-60;return (round(X/N*360-180,5),round(math.degrees(math.atan(math.sinh(math.pi*(1-2*Y/N)))),5))
def rect(x0,y0,x1,y1): return [ll(x0,y0),ll(x1,y0),ll(x1,y1),ll(x0,y1)]
box=lambda x,y,r:rect(x-r,y-r,x+r,y+r)
def line(ps,w):
    L=[];R=[]
    for i,(x,y) in enumerate(ps):
        a,b=ps[max(0,i-1)],ps[min(len(ps)-1,i+1)];l=math.hypot(b[0]-a[0],b[1]-a[1]);nx,ny=-(b[1]-a[1])/l*w/2,(b[0]-a[0])/l*w/2
        L.append(ll(x+nx,y+ny));R.append(ll(x-nx,y-ny))
    return L+R[::-1]
clay=dict(center=C,zoom=Z,vcenter=C,vzoom=Z-.436)
circ=lambda x,y,r:[ll(x+r*math.cos(k/36*2*math.pi),y+r*math.sin(k/36*2*math.pi)) for k in range(36)]
lab=lambda t,x,y:('label',*ll(x,y),t,'plain')
S={}
ray=lambda x0,y0,x1,y1,w=6:line([(x0,y0),((x0+x1)/2,(y0+y1)/2),(x1,y1)],w)
def seg(e,a,k,x0,y0,x1,y1,n,side,t0,dt,cue=None):   # a ray drawn piece by piece
    for i in range(n):
        f,g=(i+.08)/n,(i+.92)/n;q=f'{k}{i}';e[q]=('zone',ray(x0+(x1-x0)*f,y0+(y1-y0)*f,x0+(x1-x0)*g,y0+(y1-y0)*g),side)
        a.append((f'{cue}+{round(t0+dt*i,2)}' if cue else round(t0+dt*i,3),'show',q))
el=lambda x,y,rx,ry:[ll(x+rx*math.cos(k/36*2*math.pi),y+ry*math.sin(k/36*2*math.pi)) for k in range(36)]
# the Earth like the yolk in the middle of the egg
e={'eg':('zone',el(0,10,300,205),'n'),'yo':('zone',el(0,10,112,112),'a'),'lb':lab('الأرض',0,10),'lw':lab('الفلك المحيط',0,-150)}
a=[('@مدوّرةٌ','show','yo'),('@مدوّرةٌ','show','lb'),('@وشبّهها','show','eg'),('@البيض','show','lw')]
S['bayda']=dict(clay,title='كصفرة البيض',year='تشبيه الإدريسي للأرض',legend=[('a','الأرض'),('n','الفلك من حولها')],els={k:e[k] for k in('eg','yo','lb','lw')},acts=a)
# seven climates by ten parts: seventy sheets
e={};a=[]
for r in range(7):
    e[f'rw{r}']=('zone',rect(-450,176-52*r-20,450,176-52*r+20),'n');a.append((f'@سبعة+{.12*r:.2f}','show',f'rw{r}'))
    for c in range(10):
        q=f'mc{r}x{c}';e[q]=('zone',rect(-448+90*c,176-52*r-20,-448+90*c+82,176-52*r+20),'a' if (r+c)%2 else 'b');a.append((f'@عشرة+{.05*c+.09*r:.2f}','show',q))
e['l7']=lab('٧ أقاليم × ١٠ أجزاء = ٧٠',0,-205);a.append(('@سبعين','show','l7'))
S['aqalim']=dict(clay,title='سبعون خريطة',year='سبعة أقاليم في عشرة أجزاء',legend=[('a','خرائط الكتاب، جزءًا بعد جزء')],els=e,acts=a)
# south at the top
arrow=lambda:[ll(-26,60),ll(-26,-70),ll(-62,-70),ll(0,-150),ll(62,-70),ll(26,-70),ll(26,60)]
e={'ci':('zone',circ(0,-10,205),'c'),'ar':('zone',arrow(),'a'),'ls':lab('الجنوب',0,-180),'ln':lab('الشمال',0,160),'le':lab('المشرق',-150,-10),'lm':lab('المغرب',150,-10)}
a=[(0.0,'show','ci'),(0.0,'show','ar'),(0.0,'show','ls'),('@والشمال','show','ln'),('@كما','show','le'),('@كما','show','lm')]
S['janub']=dict(clay,title='الجنوب في الأعلى',year='اتجاه الخريطة عند الإدريسي',legend=[('a','أعلى الخريطة')],els=e,acts=a)
CL=list(S)
t=open('ref/tactics.py').read();i=t.index('SCENES = {');j=t.index('\n}\n',i)+3
t=t[:i]+'SCENES = {\n'+''.join(f'    "{k}": {v!r},\n' for k,v in S.items())+'}\n'+t[j:]
t=re.sub(r'name in \([^)]*\) else "Imagery',f'name in {tuple(CL)!r} else "Imagery',t)
open('tactics.py','w').write(t)
# strong shapes on a dark clay plate (the template is kept in the skill)
from PIL import Image
t=open('tactics.py').read()
t=t.replace('fill-opacity=".38" stroke="{f}" stroke-width="5" stroke-dasharray="14 8"','fill-opacity=".72" stroke="{f}" stroke-width="5"').replace('"b": ("#8fa3b8"','"b": ("#7ba7d4"')
open('tactics.py','w').write(t)
im=Image.open('/home/user/RMR-OS/.claude/skills/documentary-skills/templates/clay.jpg').point(lambda v:int(v*.52))
for n in S:
    im.save(f'hf/assets/map/tac_{n}.jpg',quality=93);im.rotate(90,expand=True).save(f'hf/assets/map/tac_{n}_v.jpg',quality=93)
