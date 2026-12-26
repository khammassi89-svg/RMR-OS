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
heart=lambda:{'ho':('walls' if 0 else 'zone',[ll(235*math.cos(k/40*2*math.pi)*(1-.28*max(0,math.sin(k/40*2*math.pi))),75+165*math.sin(k/40*2*math.pi)) for k in range(40)],'n'),'rv':('zone',el(-108,70,78,96),'b'),'lv':('zone',el(108,70,78,96),'a'),'lr':lab('الأيمن',-108,70),'ll':lab('الأيسر',108,70)}
# Galen: hidden pores in the wall between the two sides
e=heart();a=[(0.0,'show',q) for q in e]
for k in range(4): e[f'po{k}']=('zone',rect(-24,8+38*k,24,18+38*k),'c');a.append((f'@مسامّ+{.15*k:.2f}','show',f'po{k}'))
seg(e,a,'pt',-85,100,85,100,6,'c',.7,.07,'@مسامّ')
e['lj']=lab('الجدار بينهما',0,-125);a.append(('@الجدار','show','lj'))
S['jalinus']=dict(clay,title='قول جالينوس',year='رسمٌ توضيحي للقلب',legend=[('b','الجانب الأيمن'),('a','الجانب الأيسر'),('c','المسامّ التي ظنّها')],els=e,acts=a)
# two chambers, not three
e=heart();a=[(0.0,'show',q) for q in e]
e['bt']=('zone',el(0,-10,26,58),'c');a+=[(0.0,'show','bt'),('@بطنان','fade','bt',0)]
e['wa']=('zone',rect(-12,-30,12,175),'c');a.append(('@الجدار','show','wa'))
e['l2']=lab('بطنان فقط',0,-125);a.append(('@بطنان','show','l2'))
S['bitnan']=dict(clay,title='بطنان لا ثلاثة',year='رسمٌ توضيحي للقلب',legend=[('b','البطن الأيمن'),('a','البطن الأيسر')],els=e,acts=a)
# the way of the blood: right side, lung, left side
e=heart();a=[(0.0,'show',q) for q in e]
e['wa']=('zone',rect(-12,-20,12,170),'c');a.append((0.0,'show','wa'))
e['g1']=('zone',el(-190,-165,120,52),'c');e['g2']=('zone',el(190,-165,120,52),'c');e['lg']=lab('الرئة',0,-165);a+=[('@الرئة','show',q) for q in('g1','g2','lg')]
seg(e,a,'u',-120,30,-190,-160,7,'b',-.3,.09,'@يصعد')
seg(e,a,'h',-95,-165,-45,-165,2,'b',.0,.1,'@فيخالط');seg(e,a,'i',45,-165,95,-165,2,'a',.3,.1,'@فيخالط')
seg(e,a,'d',190,-160,120,30,7,'a',.0,.09,'@ينفذ')
S['dawra']=dict(clay,title='طريق الدم عند ابن النفيس',year='الدورة الدموية الصغرى',legend=[('b','دمٌ خارج إلى الرئة'),('a','دمٌ عائد مع الهواء')],els=e,acts=a)
# three hundred volumes planned, eighty finished
e={};a=[]
for k in range(30):
    x,y=-405+90*(k%10),-90+95*(k//10);e[f'mj{k}']=('zone',box(x,y,33),'n');a.append((0.0,'show',f'mj{k}'))
    if k<8: e[f'mg{k}']=('zone',box(x,y,33),'a');a.append((f'@ثمانين+{.09*k-.3:.2f}','show',f'mg{k}'))
S['shamil']=dict(clay,title='الشامل في الطبّ',year='كلّ مربّع عشرة مجلّدات',legend=[('n','ما دلّ عليه الفهرس: ٣٠٠'),('a','ما أتمّه: ٨٠')],els=e,acts=a)
# the time line
e={'ln':('zone',rect(-530,46,530,54),'n')};a=[(0.0,'show','ln')]
X=lambda y:-480+(y-1250)/(1950-1250)*960
for q,y,n,yy,s,c in(('na',1288,'ابن النفيس',-40,'a',0.0),('sr',1553,'سرفيتوس',-40,'b','@سرفيتوس'),('ko',1559,'كولومبو',140,'b','@كولومبو'),('hv',1628,'هارفي',-40,'b','@هارفي')):
    e[q]=('zone',circ(X(y),50,17),s);e['l'+q]=lab(n,X(y),yy);a+=[(c,'show',q),(c,'show','l'+q)]
S['zaman']=dict(clay,title='قرونٌ بينهم',year='على خطّ الزمن',legend=[('a','القاهرة، القرن السابع الهجري'),('b','أوروبا')],els=e,acts=a)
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
