"""Writes the SCENES dict of tactics.py for the Samarkand film."""
import math,random,re,sys
sys.path.insert(0,'.')
from make_map import world_px
C=(31.25,30.03);Z=13;CX,CY=world_px(*C,Z);N=256*2**Z
def ll(x,y):
    X,Y=CX+x*.85,CY+y*.85-112;return (round(X/N*360-180,5),round(math.degrees(math.atan(math.sinh(math.pi*(1-2*Y/N)))),5))
def rect(x0,y0,x1,y1): return [ll(x0,y0),ll(x1,y0),ll(x1,y1),ll(x0,y1)]
box=lambda x,y,r:rect(x-r,y-r,x+r,y+r)
clay=dict(center=C,zoom=Z,vcenter=C,vzoom=Z)
lab=lambda t,x,y:('label',*ll(x,y),t,'plain')
def river(x,w=62):
    a=[ll(x+22*math.sin(y/210),y) for y in range(-900,901,90)]
    return a+[ll(x+w+22*math.sin(y/210),y) for y in range(900,-901,-90)]
S={}
SQ=dict(center=(35.0,32.05),zoom=8.6,vcenter=(35.0,32.0),vzoom=8.6)
Q=(35.23,31.78)
e={'cq':('castle',*Q,'a'),'lq':('label',*Q,'القدس','above'),'lb':('label',33.0,32.3,'البحر المتوسط','plain'),'lm':('label',36.25,31.35,'البحر الميت','plain')}
S['hadaba']=dict(SQ,title='بين بحرين',year='القدس على هضبتها',legend=[('a','القدس')],els=e,acts=[(0.0,'show','cq'),(0.0,'show','lq'),('@المتوسط','show','lb'),('@والبحر','show','lm')])
e={'cq':('castle',*Q,'a'),'lq':('label',*Q,'القدس','right'),'u1':('unit',35.55,33.75,'b','ci',12),'ar':('arrow',[(35.5,33.7),(34.7,32.8),(35.12,31.98)],'b'),'lt':('label',36.3,33.75,'من جهة أنطاكية','plain')}
S['zahf']=dict(SQ,title='الصليبيون على الأسوار',year='٤٩٢هـ',legend=[('a','أهل القدس'),('b','الصليبيون')],els=e,acts=[(0.0,'show','cq'),(0.0,'show','lq'),(0.0,'show','u1'),(0.03,'show','lt'),(0.05,'show','ar'),(0.08,'move','u1',35.0,32.12),('@دخلوها','side','cq','b')])
e={'zn':('zone',[(34.72,32.12),(35.0,31.98),(35.3,31.9),(35.33,31.62),(35.1,31.62),(34.95,31.85),(34.7,31.98)],'b'),'cq':('castle',*Q,'a'),'lq':('label',*Q,'القدس','below'),'rg':('ring',*Q,46,'a'),'lm':('label',36.2,31.78,'المسجد للمسلمين','plain'),'cy':('castle',34.75,32.05,'b'),'ly':('label',34.75,32.05,'يافا','above')}
S['hudna']=dict(SQ,title='معاهدةٌ بلا قتال',year='٦٢٦هـ',legend=[('a','المسلمون'),('b','الفرنج')],els=e,acts=[(0.0,'show','cq'),(0.0,'show','lq'),(0.0,'show','cy'),(0.0,'show','ly'),('@للإمبراطور','show','zn'),('@في','side','cq','b'),('@وبقي','show','rg'),('@المسجد','show','lm')])
NW,NE,SE,SW=(-330,-215),(290,-255),(330,215),(-250,235)
city=lambda:{'wl':('walls',[ll(*p) for p in (NW,NE,SE,SW)],'a')}
haram=lambda:{'hm':('zone',[ll(*p) for p in ((95,-200),(262,-215),(290,170),(120,180))],'c'),'dm':('ring',*ll(195,-45),30,'a'),'lh':lab('المسجد الأقصى',198,60)}
e={**city(),**haram()}
G=[('العمود',-60,-233,0,-42),('الساهرة',130,-245,0,-42),('الأسباط',300,-140,88,0),('المغاربة',70,226,0,40),('الخليل',-292,10,-78,0)]
a=[(0.0,'show',k) for k in('wl','hm','dm','lh')]
for i,(n,x,y,dx,dy) in enumerate(G): e[f'g{i}']=('zone',box(x,y,15),'n');e[f'l{i}']=lab(n,x+dx,y+dy);a+=[(round(.12+.13*i,2),'show',f'g{i}'),(round(.12+.13*i,2),'show',f'l{i}')]
S['abwab']=dict(clay,title='مجير الدين يعدّ الأبواب',year='من أبواب القدس',legend=[('a','سور المدينة'),('c','المسجد')],els=e,acts=a)
e=haram();a=[(0.0,'show',k) for k in e]
P4=[NW,NE,SE,SW]
for i in range(4):
    p,q=P4[i],P4[(i+1)%4];L=math.hypot(q[0]-p[0],q[1]-p[1]);nx,ny=(q[1]-p[1])/L*7,-(q[0]-p[0])/L*7
    e[f'w{i}']=('zone',[ll(p[0]+nx,p[1]+ny),ll(q[0]+nx,q[1]+ny),ll(q[0]-nx,q[1]-ny),ll(p[0]-nx,p[1]-ny)],'a');a.append((round(.02+.17*i,2),'show',f'w{i}'))
    for k in range(6 if i%2==0 else 5):
        f=k/(6 if i%2==0 else 5);e[f't{i}{k}']=('zone',box(p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f,13),'a');a.append((round(.04+.17*i+.025*k,3),'show',f't{i}{k}'))
S['sur']=dict(clay,title='سور السلطان سليمان',year='نحو خمس سنين',legend=[('a','السور وأبراجه'),('c','المسجد')],els=e,acts=a)
def hara(extra,acts,**k):
    e={'hm':('zone',[ll(*p) for p in ((60,-260),(330,-260),(330,250),(60,250))],'c'),'dm':('ring',*ll(200,-90),44,'a'),'lh':lab('المسجد الأقصى',200,60),'lx':lab('حارة المغاربة',-140,-170)}
    a=[(0.0,'show',x) for x in e]
    r=[(x,y) for y in range(-110,221,55) for x in range(-280,31,52) if not (y==0 and x<-150)]
    for i,(x,y) in enumerate(r): e[f'h{i}']=('zone',box(x,y,17),'n')
    return e,a,r
e,a,r=hara(0,0)
a+=[(round(.03+.6*i/len(r),3),'show',f'h{i}') for i in range(len(r))]
S['hara']=dict(clay,title='وقفٌ على أهل المغرب',year='الملك الأفضل',legend=[('n','بيوت الحارة'),('c','المسجد')],els=e,acts=a)
e,a,r=hara(0,0);R=random.Random(3);o=list(range(len(r)));R.shuffle(o)
a+=[(0.0,'show',f'h{i}') for i in range(len(r))]+[(f'@هُدمت+{round(2.4*k/len(o),2)}','fade',f'h{i}',0.07) for k,i in enumerate(o)]
S['hadm']=dict(clay,title='حارةٌ أُزيلت',year='حزيران ١٩٦٧م',legend=[('n','بيوت الحارة'),('c','المسجد')],els=e,acts=a)
CL=[k for k,s in S.items() if s['zoom']==13]
t=open('ref/tactics.py').read();i=t.index('SCENES = {');j=t.index('\n}\n',i)+3
t=t[:i]+'SCENES = {\n'+''.join(f'    "{k}": {v!r},\n' for k,v in S.items())+'}\n'+t[j:]
t=re.sub(r'name in \([^)]*\) else "Imagery',f'name in {tuple(CL)!r} else "Imagery',t)
open('tactics.py','w').write(t)
