"""Writes the SCENES dict of tactics.py for the Alhambra film."""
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
# fifteen boats at night, the searchlight
R=[(-470,150),(-300,110),(-120,130),(60,60),(240,40),(470,-60)]
def ry(x):
    for (x0,y0),(x1,y1) in zip(R,R[1:]):
        if x0<=x<=x1: return y0+(y1-y0)*(x-x0)/(x1-x0)
e={'rv':('zone',line(R,150),'b')};a=[(0.0,'show','rv')]
for i in range(15):
    x=-150+i*38;y=ry(x)+(-34,0,34)[i%3];e[f'b{i}']=('unit',*ll(x,y),'a','sq',2);a+=[(0.0,'show',f'b{i}'),(round(.04+.012*i,3),'move',f'b{i}',*ll(x-130,ry(x-130)+(-34,0,34)[i%3]))]
e['li']=('zone',circ(60,60,150),'n');e['he']=('unit',*ll(60,-190),'c','tri',3);e['lh']=lab('المروحية',60,-240)
a+=[(.02,'show','he'),(.02,'show','lh'),('@وسلّطت','show','li')]
S['daw']=dict(clay,title='خمسة عشر قاربًا',year='يناير ٢٠١٣م',legend=[('a','قوارب الصناديق'),('b','نهر النيجر'),('c','المروحية')],els=e,acts=a)
# twenty-eight volumes
e={};a=[]
for i in range(28):
    x=-330+(i%7)*110;y=-165+(i//7)*105;e[f'mj{i}']=('zone',rect(x-34,y-40,x+34,y+40),'a');a.append((round(.12+.018*i,3),'show',f'mj{i}'))
e['lv']=lab('٢٨ مجلدًا',0,245);a.append((.6,'show','lv'))
S['mujallad']=dict(clay,title='معجمٌ نُسخ في تنبكتو',year='القرن العاشر الهجري',legend=[('a','مجلدات النسخة')],els=e,acts=a)
# goods run to the jurists' houses
e={};a=[];H=[(x,y) for x in (-400,-290,-180) for y in (-150,-40,70,180)]
for i,(x,y) in enumerate(H): e[f'h{i}']=('zone',box(x,y,36),'n');a.append((0.0,'show',f'h{i}'))
F=[(290,-130),(400,0),(290,130)]
for i,(x,y) in enumerate(F): e[f'f{i}']=('zone',box(x,y,52),'a');a.append((.06,'show',f'f{i}'))
for i,(x,y) in enumerate(H):
    fx,fy=F[i%3];e[f'g{i}']=('unit',*ll(x,y),'a','sq',1);a+=[('@فأسرع','show',f'g{i}'),(f'@فأسرع+{.5+.12*i:.2f}','move',f'g{i}',*ll(fx-30+20*(i//3),fy))]
e['l1']=lab('بيوت الناس',-290,-225);e['l2']=lab('بيوت الفقهاء',330,-215);a+=[(0.0,'show','l1'),(.06,'show','l2')]
for i in range(3): a.append(('@وكان','side',f'f{i}','b'))
S['wadai']=dict(clay,title='ودائع الناس',year='المحرّم ١٠٠٢هـ',legend=[('n','بيوت المدينة'),('a','بيوت الفقهاء')],els=e,acts=a)
# the mosque door closes on the third day
e={'ms':('walls',[ll(*p) for p in ((-230,-190),(230,-190),(230,170),(60,170),(60,110),(-60,110),(-60,170),(-230,170))],'n'),'lm':lab('جامع سنكري',0,-225)};a=[(0.0,'show','ms'),(0.0,'show','lm')]
for i,(x,y) in enumerate(((-360,-80),(-360,60),(360,-80),(360,60))):
    e[f'p{i}']=('unit',*ll(x,y),'n','dia',9);a+=[(0.0,'show',f'p{i}'),(round(.05+.03*i,2),'move',f'p{i}',*ll((-110,-110,110,110)[i],(-110,20,-110,20)[i])),(round(.30+.02*i,2),'move',f'p{i}',*ll(x,y))]
e['al']=('unit',*ll(0,262),'a','sq',9);a+=[('@جاء','show','al'),('@فلما','move','al',*ll(0,-30))]
e['dr']=('zone',rect(-62,118,62,166),'b');a.append(('@أُغلقت','show','dr'))
S['bab']=dict(clay,title='اليوم الثالث',year='٢٤ محرّم ١٠٠٢هـ',legend=[('n','أهل المدينة'),('a','العلماء'),('b','الباب المغلق')],els=e,acts=a)
# trunks spread over the boats
R=[(-470,60),(470,60)];e={'rv':('zone',rect(-470,-10,470,230),'b')};a=[(0.0,'show','rv')]
P=[(-380+i*190,60) for i in range(5)]+[(-285+i*190,170) for i in range(4)]
for i,(x,y) in enumerate(P):
    e[f'b{i}']=('zone',[ll(x-70,y-22),ll(x+70,y-22),ll(x+48,y+26),ll(x-48,y+26)],'n');a.append((0.0,'show',f'b{i}'))
for i in range(18):
    x,y=P[i%9];e[f't{i}']=('unit',*ll(-190+(i%9)*48,-190+(i//9)*50),'a','sq',1);a+=[(0.0,'show',f't{i}'),(round(.10+.02*i,2),'move',f't{i}',*ll(x-16+32*(i//9),y))]
a+=[('@غرق','fade','b2',.12),('@غرق','fade','t2',.12),('@غرق','fade','t11',.12)]
S['tawzi']=dict(clay,title='صندوقان في كل قارب',year='شتاء ٢٠١٣م',legend=[('a','الصناديق'),('n','القوارب'),('b','النهر')],els=e,acts=a)
CL=list(S)
t=open('ref/tactics.py').read();i=t.index('SCENES = {');j=t.index('\n}\n',i)+3
t=t[:i]+'SCENES = {\n'+''.join(f'    "{k}": {v!r},\n' for k,v in S.items())+'}\n'+t[j:]
t=re.sub(r'name in \([^)]*\) else "Imagery',f'name in {tuple(CL)!r} else "Imagery',t)
open('tactics.py','w').write(t)
