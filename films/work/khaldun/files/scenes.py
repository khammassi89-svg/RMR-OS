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
# asabiyya: scattered people, then the bonds that hold them together
P=[(265*math.cos(k/9*2*math.pi+.3)*(1 if k%2 else .82),165*math.sin(k/9*2*math.pi+.3)*(1 if k%2 else .8)) for k in range(9)]
e={};a=[]
for k in range(9):
    x,y=P[k];x2,y2=P[(k+1)%9];x3,y3=P[(k+4)%9]
    e[f'lk{k}']=('zone',ray(x,y,x2,y2,9),'a');e[f'lm{k}']=('zone',ray(x,y,x3,y3,4),'n')
for k in range(9):
    x,y=P[k];e[f'pr{k}']=('zone',circ(x,y,30),'b');a.append((round(.08*k,2),'show',f'pr{k}'))
    a+=[(f'@يشدّ+{.1*k:.1f}','show',f'lk{k}'),(f'@بعضهم+{.05*k+.2:.2f}','show',f'lm{k}')]
S['asabiyya']=dict(clay,title='العصبيّة',year='ما يقيم الدولة عند ابن خلدون',legend=[('b','الناس'),('a','ما يشدّ بعضهم إلى بعض')],els=e,acts=a)
# three generations of forty years: built, inherited, crumbling
e={};a=[]
for g,(x,c,cue,n) in enumerate([(300,'a','@جيلٌ','يبني'),(0,'b','@وجيلٌ','يرث'),(-300,'c','@وجيلٌ#1','ينسى')]):
    for k in range(5):
        y=150-62*k;q=f'gb{g}x{k}'
        if g<2 or k<2: e[q]=('zone',rect(x-95,y-26,x+95,y+26),c)
        else:
            dx=[-150,40,150][k-2];e[q]=('zone',[ll(x+dx*.55-70,120+8*k-50),ll(x+dx*.55+60,150-6*k-60),ll(x+dx*.55+72,192-6*k-60),ll(x+dx*.55-58,162+8*k-50)],c)
        a.append((f'{cue}+{.18*k:.2f}','show',q))
    e[f'gl{g}']=lab(n+' · ٤٠ سنة',x,222);a.append((f'{cue}+0.3','show',f'gl{g}'))
S['ajyal']=dict(clay,title='ثلاثة أجيال',year='عمر الدولة في الغالب',legend=[('a','جيلٌ عرف التعب'),('b','جيلٌ عرف الراحة'),('c','جيلٌ نسي')],els=e,acts=a)
# twelve quires about the Maghrib
e={};a=[]
for k in range(12):
    x,y=330-(k%6)*132,-75+(k//6)*170;e[f'kr{k}']=('zone',rect(x-48,y-62,x+48,y+62),'b' if k%2 else 'a');a.append((f'@خلدون+{.16*k:.2f}','show',f'kr{k}'))
S['karras']=dict(clay,title='اثنتا عشرة كرّاسة',year='بلاد المغرب مكتوبةً لتيمورلنك',legend=[('a','كراريس صغيرة في وصف المغرب')],els=e,acts=a)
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
