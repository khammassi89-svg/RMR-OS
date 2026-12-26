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
# the perforated bowl sinking in the tank: three stages, side by side
e={};a=[]
for g,(x,y,cue) in enumerate([(310,-40,'@أخذ'),(0,45,'@يدخل'),(-310,120,'@فيغرق')]):
    e[f'tk{g}']=('zone',rect(x-115,-60,x+115,170),'b');e[f'wl{g}']=('zone',ray(x-125,-60,x+125,-60,8),'n')
    e[f'bw{g}']=('zone',[ll(x-62,y-34),ll(x+62,y-34),ll(x+44,y+10),ll(x+14,y+26),ll(x-14,y+26),ll(x-44,y+10)],'a')
    a+=[(cue,'show',f'tk{g}'),(cue,'show',f'wl{g}'),(cue+'+0.4','show',f'bw{g}')]
    if g: e[f'dr{g}']=('zone',circ(x,y+50,9),'n');a.append((cue+'+0.7','show',f'dr{g}'))
S['tarj']=dict(clay,title='الوعاء المثقوب',year='كيف يقيس الماء الزمن',legend=[('a','وعاءٌ في قاعه ثقب'),('b','حوض الماء')],els=e,acts=a)
# fifty devices in six kinds
e={};a=[]
for r,(n,t) in enumerate([(10,'ساعات'),(10,'أوانٍ'),(10,'أباريق وطِساس'),(10,'نوافير'),(5,'رفع الماء'),(5,'متفرّقات')]):
    y=-160+66*r;e[f'an{r}']=lab(t,330,y);a.append((f'@خمسين+{.35*r:.2f}','show',f'an{r}'))
    for c in range(n):
        q=f'sh{r}x{c}';e[q]=('zone',box(160-58*c,y,21),'a' if r%2 else 'b');a.append((f'@خمسين+{.35*r+.05*c:.2f}','show',q))
S['anwaa']=dict(clay,title='خمسون شكلًا',year='ستّة أنواع في كتاب واحد',legend=[('a','كل مربّع آلةٌ مرسومة')],els=e,acts=a)
# the pump: a wheel, a rod and two opposed cylinders
e={'wh':('zone',circ(0,-105,88),'b'),'cr':('zone',circ(0,-105,14),'n'),'rd':('zone',ray(0,-105,0,75,12),'n'),
 'c1':('zone',rect(120,40,390,120),'c'),'c2':('zone',rect(-390,40,-120,120),'c'),'p1':('zone',rect(196,48,226,112),'a'),'p2':('zone',rect(-346,48,-316,112),'a'),
 'r1':('zone',ray(0,80,196,80,12),'a'),'r2':('zone',ray(-316,80,0,80,12),'a'),'lw':lab('دولاب يديره النهر',0,-222),'l1':lab('يسحب',255,160),'l2':lab('يدفع',-255,160)}
a=[('@دولابٌ','show','wh'),('@دولابٌ','show','cr'),('@دولابٌ','show','lw'),('@تتحوّل','show','rd'),('@ذهابٍ','show','r1'),('@ذهابٍ','show','r2'),('@مكبسين','show','c1'),('@مكبسين','show','c2'),('@مكبسين','show','p1'),('@مكبسين','show','p2'),('@يسحب','show','l1'),('@يدفعه','show','l2')]
S['madakh']=dict(clay,title='مضخّة الجزري',year='مكبسان متقابلان',legend=[('a','المكبسان'),('c','الأسطوانتان')],els=e,acts=a)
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
