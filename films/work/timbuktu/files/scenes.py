"""Writes the SCENES dict of tactics.py for the Alhambra film."""
import math,re,sys
sys.path.insert(0,'.')
from make_map import world_px
C=(-3.59,37.18);Z=13;CX,CY=world_px(*C,Z);N=256*2**Z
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
# the canal
e={'rv':('zone',line([(440,-260),(300,-150),(170,-60),(40,60),(-140,150),(-420,210)],26),'b'),'lr':lab('نهر حدرّه',-300,275),
 'hl':('zone',[ll(*p) for p in ((-330,-20),(-250,-150),(-90,-200),(40,-150),(20,-30),(-110,60),(-260,80))],'n'),'cs':('castle',*ll(-170,-70),'a'),'lh':lab('الحمراء',-170,-185)}
c=[(420,-285),(330,-245),(240,-215),(150,-190),(60,-150),(-20,-110),(-90,-85)]
a=[(0.0,'show',k) for k in ('rv','lr','hl','cs','lh')]
for i in range(len(c)-1): e[f'c{i}']=('zone',line(c[i:i+2],13),'a');a.append((round(.34+.1*i,2),'show',f'c{i}'))
e['lc']=lab('الساقية',240,-275);a.append((.5,'show','lc'))
S['saqiya']=dict(clay,title='الماء يصعد إلى القلعة',year='نحو ٦ كم',legend=[('b','النهر في الوادي'),('a','الساقية')],els=e,acts=a)
# the night of the ladder
wl=[(-430,-60),(-300,-190),(60,-210),(200,-120),(190,60),(-60,130),(-360,110)]
e={'wl':('walls',[ll(*p) for p in wl],'n'),'qs':('zone',rect(-120,-90,70,20),'a'),'lq':lab('القصر',-25,-120),'ga':('zone',box(370,-150,62),'c'),'lg':lab('جنة العريف',360,-245),
 'su':('unit',*ll(370,-150),'a','sq',1),'u1':('unit',*ll(-330,260),'b','ci',9),'br':('zone',box(-215,122,24),'b')}
a=[(0.0,'show',k) for k in e]+[(.06,'move','u1',*ll(-215,122)),(.34,'move','u1',*ll(-90,-20)),('@وأخرجوا','side','qs','b')]
S['laylat']=dict(clay,title='ليلة السلّم',year='رمضان ٧٦٠هـ',legend=[('a','السلطان محمد'),('b','المهاجمون'),('c','البستان خارج السور')],els=e,acts=a)
# the court: 124 columns (59 pairs or singles are not shown one by one), 12 lions, four channels
e={'ct':('zone',rect(-400,-190,400,190),'n')};a=[(0.0,'show','ct')]
P=[(-330+660*i/37,y) for y in (-140,140) for i in range(38)]+[(x,-140+280*(i+1)/13) for x in (-330,330) for i in range(12)]+[(x+sx,y) for x,sx in ((-330,45),(330,-45)) for y in (-60,-36,-12,12,36,60)]+[(x+sx,y) for x,sx in ((-330,90),(330,-90)) for y in (-60,-36,-12,12,36,60)]
assert len(P)==124
for k in range(8):
    for i,(x,y) in enumerate(P[k::8]): e[f'p{k}_{i}']=('zone',box(x,y,5.5),'a');a.append((round(.06+.05*k,2),'show',f'p{k}_{i}'))
for i,ps in enumerate(([(-215,0),(-62,0)],[(62,0),(215,0)],[(0,-110),(0,-62)],[(0,62),(0,110)])): e[f'w{i}']=('zone',line(ps,10),'b');a.append((.62,'show',f'w{i}'))
e['hw']=('zone',circ(0,0,30),'b');a.append((.6,'show','hw'))
for i in range(12): t=i*math.pi/6;e[f's{i}']=('zone',circ(48*math.cos(t),48*math.sin(t),8),'c');a.append((round(.62+.015*i,3),'show',f's{i}'))
e['lb']=lab('١٢٤ عمودًا',0,250);a.append((.3,'show','lb'))
S['bahw']=dict(clay,title='بهو السباع',year='من فوق',legend=[('a','الأعمدة'),('b','الماء'),('c','الأسود')],els=e,acts=a)
# powder under the towers
T=[(-400,120),(-300,-60),(-190,-170),(-50,-215),(100,-200),(230,-130),(330,-20),(400,110)]
e={'wl':('zone',line(T,14),'n')};a=[(0.0,'show','wl')]
for i,(x,y) in enumerate(T): e[f't{i}']=('zone',box(x,y,32),'a');a.append((0.0,'show',f't{i}'))
F=[(x*.86,y*.8+70) for x,y in T]
for i in range(7): e[f'f{i}']=('zone',line(F[i:i+2],8),'b');a.append((0.0,'show',f'f{i}'))
for i in range(4): a+=[(round(.03+.055*i,3),'fade',f't{i}',.12),(round(.02+.055*i,3),'fade',f'f{i}',0)]
e['lg']=lab('هنا انقطع الفتيل',60,190);a+=[('@قطع','fade','f4',0),('@قطع','show','lg')]
S['abraj']=dict(clay,title='الأبراج والبارود',year='١٨١٢م',legend=[('a','أبراج الحمراء'),('b','الفتيل')],els=e,acts=a)
CL=list(S)
t=open('ref/tactics.py').read();i=t.index('SCENES = {');j=t.index('\n}\n',i)+3
t=t[:i]+'SCENES = {\n'+''.join(f'    "{k}": {v!r},\n' for k,v in S.items())+'}\n'+t[j:]
t=re.sub(r'name in \([^)]*\) else "Imagery',f'name in {tuple(CL)!r} else "Imagery',t)
open('tactics.py','w').write(t)
