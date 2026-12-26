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
# a bird seen from above: wings, body, tail; then the man's machine without a tail
wing=lambda cx,d,y0:[ll(cx+d*24,y0-14),ll(cx+d*120,y0-70),ll(cx+d*215,y0-38),ll(cx+d*205,y0+6),ll(cx+d*150,y0+18),ll(cx+d*90,y0+40),ll(cx+d*24,y0+46)]
body=lambda cx,y0:[ll(cx+30*math.cos(k/36*2*math.pi),y0+20+88*math.sin(k/36*2*math.pi)) for k in range(36)]
tail=lambda cx,y0:[ll(cx-14,y0+92),ll(cx+14,y0+92),ll(cx+62,y0+178),ll(cx,y0+160),ll(cx-62,y0+178)]
e={'bw1':('zone',wing(235,1,-40),'b'),'bw2':('zone',wing(235,-1,-40),'b'),'bb':('zone',body(235,-40),'b'),'bt':('zone',tail(235,-40),'a'),
 'mw1':('zone',wing(-235,1,-40),'b'),'mw2':('zone',wing(-235,-1,-40),'b'),'mb':('zone',body(-235,-40),'b'),'mt':('zone',circ(-235,95,52),'c'),
 'l1':lab('الطائر',235,-160),'l2':lab('جناحا ابن فرناس',-235,-160),'l3':lab('الذيل',235,165),'l4':lab('لا ذيل',-235,172)}
a=[(f'@فالطائر','show',x) for x in('bw1','bw2','bb','l1')]+[('@بذيله','show','bt'),('@بذيله','show','l3')]+[('@وابن','show',x) for x in('mw1','mw2','mb','l2')]+[('@ذنبًا','show','mt'),('@ذنبًا','show','l4')]
S['dhayl']=dict(clay,title='نقص شيءٌ واحد',year='لماذا كان النزول عنيفًا',legend=[('b','الجناحان والجسم'),('a','الذيل')],els=e,acts=a)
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
