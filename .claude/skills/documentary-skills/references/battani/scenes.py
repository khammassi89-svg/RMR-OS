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
# noon sun and the shadow of a gnomon, summer against winter
e={'gr':('zone',rect(-330,150,330,162),'n'),'gn':('zone',rect(148,0,160,150),'n'),'s1':('zone',circ(60,-190,34),'a'),'r1':('zone',ray(76,-160,150,0,5),'a'),'h1':('zone',rect(160,162,222,180),'b'),'n1':lab('الصيف',154,226),
 'g2':('zone',rect(-112,0,-100,150),'n'),'s2':('zone',circ(-300,-70,34),'c'),'r2':('zone',ray(-268,-60,-112,0,5),'c'),'h2':('zone',rect(-100,162,110,180),'b'),'n2':lab('الشتاء',-106,226)}
a=[(0.0,'show','gr'),(0.0,'show','gn'),('@الصيف','show','s1'),('@الصيف','show','r1'),('@الصيف','show','h1'),('@الصيف','show','n1'),('@ويطول','show','g2'),('@ويطول','show','h2'),('@الشتاء','show','n2'),('@الشتاء','show','s2'),('@الشتاء','show','r2')]
S['zill']=dict(clay,title='ظلّ الظهيرة',year='يقصر صيفًا ويطول شتاءً',legend=[('a','شمس الصيف'),('c','شمس الشتاء'),('b','الظلّ')],els=e,acts=a)
# two observations seven centuries apart
e={'ln':('zone',rect(-250,-4,250,4),'n'),'p1':('zone',circ(250,0,30),'c'),'l1':lab('رصد بطليموس',240,-62),'p2':('zone',circ(-250,0,30),'a'),'l2':lab('رصد البتّانيّ',-240,-62),'l3':lab('أكثر من ٧٠٠ سنة',0,120)}
a=[('@رصد','show','p2'),('@رصد','show','l2'),('@لبطليموس،','show','p1'),('@لبطليموس،','show','l1'),('@قبله','show','ln'),('@سبعمئة','show','l3')]
for k in range(11):
    e[f'k{k}']=('zone',rect(-203+k*40,-16,-197+k*40,16),'n');a.append((f'@قبله+{.1*k:.1f}','show',f'k{k}'))
S['sana']=dict(clay,title='طول السنة',year='فرق الزمن مقسومًا على عدد السنين',legend=[('c','اعتدالٌ قديم'),('a','اعتدالٌ رصده البتّانيّ')],els=e,acts=a)
# the solar disc is smaller far away and larger close by, the moon covers it or leaves a ring
e={'f1':('zone',circ(180,-10,74),'a'),'t1':lab('شمسٌ أبعد',180,126),'f2':('zone',circ(-180,-10,112),'a'),'t2':lab('شمسٌ أقرب',-180,160),'m1':('zone',circ(180,-10,86),'c'),'m2':('zone',circ(-180,-10,86),'c'),'q2':lab('حلقةٌ مضيئة',-180,-150),'q1':lab('تُغطّى كلّها',180,-122)}
a=[('@يصغر','show','f1'),('@تبتعد،','show','t1'),('@ويكبر','show','f2'),('@تقترب.','show','t2'),('@القمر','show','m1'),('@القمر+.4','show','q1'),('@يغطّيها','show','m2'),('@حلقةٌ','show','q2')]
S['halqa']=dict(clay,title='لماذا تبقى حلقة؟',year='الفرق مكبَّرٌ للتوضيح',legend=[('a','الشمس'),('c','القمر')],els=e,acts=a)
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
