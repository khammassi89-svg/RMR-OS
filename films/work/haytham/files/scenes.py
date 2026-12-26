"""Writes the SCENES dict of tactics.py for the Ibn al-Haytham film."""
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
# two opinions about sight
e={};a=[]
for r,(y,cue,tx) in enumerate(((-105,'@يخرج','شعاعٌ يخرج من العين'),(135,'@تأتي','صورةٌ تأتي إلى العين'))):
    e[f'ob{r}']=('zone',box(-430,y,42),'c');e[f'ey{r}']=('zone',circ(430,y,48),'n');e[f'pu{r}']=('zone',circ(412,y,18),'b')
    a+=[(round(.02+.02*r,2),'show',q) for q in (f'ob{r}',f'ey{r}',f'pu{r}')]
    e[f'lt{r}']=lab(tx,0,y-72);a.append((cue,'show',f'lt{r}'))
    for j,d in enumerate((-30,0,30)):
        p=((372,y,-380,y+d) if r==0 else (-380,y+d,372,y));seg(e,a,f'ry{r}{j}',*p,7,'b' if r==0 else 'a',.05,.16,cue)
S['raayan']=dict(clay,title='كيف نرى؟ رأيان',year='قبل ابن الهيثم',legend=[('n','العين'),('c','الشيء المرئي')],els=e,acts=a)
# lamps, a door ajar and the wall behind it (seen from above)
e={'wlu':('zone',rect(-14,-235,14,-16),'n'),'wld':('zone',rect(-14,16,14,235),'n'),'hw':('zone',rect(-472,-235,-446,235),'n'),'lb0':lab('الباب',75,-205),'lb1':lab('الحائط',-370,-205),'lb2':lab('السُّرج',330,-205)}
a=[(0.0,'show',q) for q in e]
for j,y in enumerate((-145,-50,50,145)):
    yy=-y*446/440
    e[f'sj{j}']=('zone',circ(440,y,20),'a');a.append((0.0,'show',f'sj{j}'))
    seg(e,a,f'rj{j}',418,y*.95,-442,yy*.99,8,'a',.1+.25*j,.12,'@ستجد')
    e[f'sp{j}']=('zone',circ(-425,yy,24),'a');a.append((f'@ستجد+{round(1.1+.25*j,2)}','show',f'sp{j}'))
for q in ['sp0']+[f'rj0{i}' for i in range(8)]:a+=[('@سراجًا+0.4','fade',q,0),('@الساتر+0.3','fade',q,1)]
e['cv']=('zone',rect(395,-172,410,-112),'b');a+=[('@سراجًا','show','cv'),('@الساتر','fade','cv',0)]
S['siraj']=dict(clay,title='تجربة البيت المظلم',year='كتاب المناظر · المقالة الأولى',legend=[('a','السراج وضوؤه'),('b','الساتر')],els=e,acts=a)
# the eye, layer by layer
arc=lambda x,y,r0,r1,d0,d1:[ll(x+r1*math.cos(math.radians(d0+(d1-d0)*k/24)),y+r1*math.sin(math.radians(d0+(d1-d0)*k/24))) for k in range(25)]+[ll(x+r0*math.cos(math.radians(d1+(d0-d1)*k/24)),y+r0*math.sin(math.radians(d1+(d0-d1)*k/24))) for k in range(25)]
X,Y=170,15
e={'gl':('zone',circ(X,Y,185),'n'),'kr':('zone',arc(X+30,Y,175,197,-38,38),'b'),'iu':('zone',arc(X,Y,140,165,-75,-10),'c'),'il':('zone',arc(X,Y,140,165,10,75),'c'),'ls':('zone',circ(X+70,Y,48),'a')}
a=[(0.02,'show','gl'),('@طبقةً','show','ls'),('@القرنية','show','kr'),('@والعنبية','show','iu'),('@والعنبية','show','il')]
e['lk']=lab('القرنية',X+300,Y-95);a.append(('@القرنية','show','lk'));e['ln']=lab('العنبية',X+20,Y-105);a.append(('@والعنبية','show','ln'))
e['lh']=lab('الثقب',X+290,Y+12);a.append(('@ثقبٌ','show','lh'))
seg(e,a,'nv',X-190,Y,-330,Y,8,'a',.05,.13,'@العصبة');e['lv']=lab('العصبة',-175,Y-35);a.append(('@العصبة','show','lv'))
e['br']=('zone',circ(-410,Y,72),'a');e['lr']=lab('مقدّم الدماغ',-410,Y-95);a+=[('@مقدّم','show','br'),('@مقدّم','show','lr')]
S['ayn']=dict(clay,title='العين كما شرحها',year='كتاب المناظر · المقالة الأولى',legend=[('n','كرة العين'),('a','طريق الصورة')],els=e,acts=a)
# a hand hides a wall
e={'ey':('zone',circ(440,10,42),'n'),'pu':('zone',circ(424,10,16),'b')};a=[(0.0,'show','ey'),(0.0,'show','pu')]
e['yd']=('zone',rect(258,-22,276,42),'a');e['ld']=lab('اليد',267,-52);a+=[(0.05,'show','yd'),(0.05,'show','ld')]
e['jd']=('zone',rect(-440,-215,-410,235),'n');e['lj']=lab('الجدار',-330,-190);a+=[('@جدارٍ','show','jd'),('@جدارٍ','show','lj')]
for j,s in enumerate((-32,32)):seg(e,a,f'rh{j}',424,10,-408,10+s*832/157,8,'a',.05,.13,'@تستر')
e['hd']=('zone',rect(-446,10-170,-404,10+170),'b');e['lq']=lab('القطعة المستترة',-265,10);a+=[('@قطعةً','show','hd'),('@قطعةً','show','lq')]
S['yad']=dict(clay,title='كيف يحسب العقل البعد؟',year='كتاب المناظر',legend=[('a','اليد وخطوط النظر'),('b','ما استتر من الجدار')],els=e,acts=a)
CL=list(S)
t=open('ref/tactics.py').read();i=t.index('SCENES = {');j=t.index('\n}\n',i)+3
t=t[:i]+'SCENES = {\n'+''.join(f'    "{k}": {v!r},\n' for k,v in S.items())+'}\n'+t[j:]
t=re.sub(r'name in \([^)]*\) else "Imagery',f'name in {tuple(CL)!r} else "Imagery',t)
open('tactics.py','w').write(t)
