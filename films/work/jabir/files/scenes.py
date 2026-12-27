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
S={}
shape=[lambda x,y,r:circ(x,y,r),lambda x,y,r:box(x,y,r*.88),lambda x,y,r:[ll(x,y-r),ll(x+r,y+r*.8),ll(x-r,y+r*.8)],lambda x,y,r:[ll(x,y-r*1.1),ll(x+r*.8,y),ll(x,y+r*1.1),ll(x-r*.8,y)],lambda x,y,r:rect(x-r,y-r*.4,x+r,y+r*.4)]
# the lodestone: lifts 100 dirhams, later fails with less than 80
e={'m1':('zone',circ(190,-70,62),'c'),'ml1':lab('الحجر',190,-62),'k1':('zone',ray(190,-6,190,34,10),'a'),'i1':('zone',box(190,92,62),'b'),'t1':lab('١٠٠ درهم',190,100),
 'm2':('zone',circ(-190,-70,62),'c'),'ml2':lab('الحجر',-190,-62),'i2':('zone',box(-190,152,44),'b'),'t2':lab('أقلّ من ٨٠',-190,226)}
a=[(0.02,'show','m1'),(0.02,'show','ml1'),('@قطعة','show','i1'),('@قطعة','show','k1'),('@مئة','show','t1'),('@بقي','show','m2'),('@بقي','show','ml2'),('@أخرى،','show','i2'),('@أخفّ','show','t2')]
S['maghnatis']=dict(clay,title='تجربة المغناطيس',year='كتاب الخواصّ',legend=[('c','حجر المغناطيس'),('b','قطعة الحديد')],els=e,acts=a)
# the still: furnace, cucurbit, alembic head, spout, receiver
e={'fr':('zone',[ll(60,90),ll(250,90),ll(280,190),ll(30,190)],'n'),'fl':lab('النار',155,150),'cu':('zone',circ(155,10,74),'b'),'cl':lab('القرعة',155,18),
 'hd':('zone',[ll(155,-150),ll(215,-66),ll(95,-66)],'c'),'hl':lab('الأنبيق',262,-110),'sp':('zone',line([(110,-92),(0,-80),(-150,20)],16),'c'),
 'rc':('zone',circ(-165,128,58),'b'),'rl':lab('السائل الصافي',-165,226)}
a=[('@النار','show','fr'),('@النار','show','fl'),('@قرعةٌ','show','cu'),('@قرعةٌ','show','cl'),('@الأنبيق','show','hd'),('@الأنبيق','show','hl'),('@فيصعد','show','sp'),('@إناءٍ','show','rc'),('@إناءٍ','show','rl')]
for k in range(3):
    e[f'd{k}']=('zone',circ(-165,34+k*17,6),'b');a.append((f'@قطرةً+{.25*k:.2f}','show',f'd{k}'))
S['taqtir']=dict(clay,title='التقطير',year='يصعد بخارًا وينزل صافيًا',legend=[('b','السائل'),('c','الأنبيق')],els=e,acts=a)
# sulphur and mercury in two metals (heights illustrate, they are no measured numbers)
e={'g1':('zone',rect(100,-40,220,150),'c'),'g2':('zone',rect(100,-110,220,-44),'a'),'gl':lab('الذهب',160,200),
 'p1':('zone',rect(-220,40,-100,150),'c'),'p2':('zone',rect(-220,-110,-100,36),'a'),'pl':lab('الرصاص',-160,200)}
a=[('@الزئبق','show','g1'),('@والكبريت،','show','g2'),('@الذهب','show','gl'),('@الرصاص','show','p1'),('@الرصاص','show','p2'),('@الرصاص','show','pl')]
S['maqadir']=dict(clay,title='المقادير تصنع الفرق',year='رأيٌ قديم في تكوّن المعادن · الأشكال للتوضيح',legend=[('c','الزئبق'),('a','الكبريت')],els=e,acts=a)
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
