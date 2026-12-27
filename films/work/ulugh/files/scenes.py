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
# the observatory cut in half: the great arc goes down into the rock
arc=[(150+300*math.cos(math.radians(d)),-170+300*math.sin(math.radians(d))) for d in range(84,164,8)]
low=[(150+300*math.cos(math.radians(d)),-170+300*math.sin(math.radians(d))) for d in range(84,132,8)]
e={'rk':('zone',rect(-330,62,330,240),'n'),'bd':('zone',rect(-205,-190,205,58),'c'),'ar':('zone',line(arc,20),'a'),'lw':('zone',line(low,30),'b'),
 'l1':lab('المرصد',0,-212),'l2':lab('الصخر',-240,150),'l3':lab('القوس',-40,-60)}
a=[(0.0,'show','rk'),(0.0,'show','bd'),(0.0,'show','l1'),('@القوس','show','ar'),('@القوس','show','l3'),('@خندقًا','show','lw'),('@الصخر،','show','l2')]
S['marsad']=dict(clay,title='القوس الهائل',year='نصف قطره نحو أربعين مترًا',legend=[('a','القوس'),('b','الجزء المحفور تحت الأرض')],els=e,acts=a)
# one degree on a hand instrument and on the arc of Samarkand
e={'h1':('zone',rect(296,-110,304,-60),'c'),'t1':lab('درجةٌ على آلةٍ في اليد',170,-140),'b1':('zone',rect(-300,40,300,92),'a'),'t2':lab('درجةٌ على قوس سمرقند · ٧٠ سم',0,150),'mn':('zone',rect(290,28,300,104),'b'),'t3':lab('دقيقةٌ واحدة',250,6)}
a=[('@آلةٍ','show','h1'),('@آلةٍ','show','t1'),('@قوس','show','b1'),('@سبعين','show','t2'),('@والدقيقة','show','mn'),('@والدقيقة','show','t3')]
for k in range(1,12):
    e[f'k{k}']=('zone',rect(-302+k*50,40,-298+k*50,92),'n');a.append((f'@سبعين+{.06*k:.2f}','show',f'k{k}'))
S['daqiqa']=dict(clay,title='كبّر القوس ترَ الدقيقة',year='الرسم للتوضيح',legend=[('c','آلة اليد'),('a','قوس سمرقند'),('b','الدقيقة')],els=e,acts=a)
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
