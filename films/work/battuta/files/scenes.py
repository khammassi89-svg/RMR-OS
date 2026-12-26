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
# the eight lost days: one mark per day, the last one is the meeting at the well
D=['النبق','الشوك','القطن','المطر','الجرّة','الفجل','العطش','البئر']
e={'ln':('zone',ray(-430,20,430,20,8),'n')};a=[(0.0,'show','ln')]
for k in range(8):
    x=430-k*123;e[f'dy{k}']=('zone',circ(x,20,44 if k<7 else 58),'b' if k<7 else 'a');e[f'dn{k}']=lab('١٢٣٤٥٦٧٨'[k],x,20)
    q=f'@ثمانية+{.18*k:.2f}';a+=[(q,'show',f'dy{k}'),(q,'show',f'dn{k}')]
S['ayyam']=dict(clay,title='ثمانية أيام',year='تائهًا في أرض الهند',legend=[('b','أيام التيه'),('a','يوم النجاة')],els=e,acts=a)
# 120 thousand km: three times round the Earth
e={'er':('zone',circ(0,0,105),'c'),'le':lab('الأرض',0,0)};a=[(0.0,'show','er'),(0.0,'show','le')]
for r in range(3):
    R=140+r*34
    for k in range(24):
        p,q0=[-math.pi/2-(k+f)/24*2*math.pi for f in(.06,.94)];q=f'or{r}x{k}'
        e[q]=('zone',line([(R*math.cos(p+(q0-p)*m/4),R*math.sin(p+(q0-p)*m/4)) for m in range(5)],15),'a');a.append((f'@بنحو+{.055*(k+24*r):.2f}','show',q))
e['l3']=lab('نحو ثلاث دورات حول الأرض',0,-245);a.append(('@ألف+0.3','show','l3'))
S['dawra']=dict(clay,title='١٢٠ ألف كيلومتر',year='تقدير الباحثين لرحلته',legend=[('a','كل حلقة ٤٠ ألف كيلومتر')],els=e,acts=a)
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
