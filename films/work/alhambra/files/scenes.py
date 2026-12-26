"""Writes the SCENES dict of tactics.py for the Damascus film."""
import math,re,sys
sys.path.insert(0,'.')
from make_map import world_px
C=(31.25,30.03);Z=13;CX,CY=world_px(*C,Z);N=256*2**Z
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
# the river and its branches
e={'mt':('zone',[ll(*p) for p in ((-450,-120),(-370,-250),(-300,-170),(-210,-290),(-120,-180),(-40,-250),(40,-120))],'n'),'lm':lab('جبل قاسيون',-210,-150),
 'gh':('zone',[ll(*p) for p in ((-60,-40),(200,-90),(420,0),(440,170),(300,290),(40,290),(-80,150))],'c'),'rv':('zone',line([(-440,60),(-330,40),(-230,70),(-140,55)],22),'b'),'lr':lab('بردى',-320,110)}
a=[(0.0,'show','mt'),(0.0,'show','lm'),(0.0,'show','rv'),(0.04,'show','lr')]
for i,p in enumerate(([(-140,50),(0,-20),(180,-60),(360,-30)],[(-140,54),(20,30),(200,10),(410,50)],[(-140,58),(30,80),(220,80),(420,120)],[(-140,62),(10,130),(200,160),(390,190)],[(-140,66),(-30,170),(120,230),(290,260)])):
    e[f'b{i}']=('zone',line(p,11),'b');a.append((round(.12+.09*i,2),'show',f'b{i}'))
e['ct']=('zone',box(60,55,42),'a');e['lc']=lab('دمشق',60,125);e['lg']=lab('الغوطة',270,-125)
a+=[(0.0,'show','ct'),(0.0,'show','lc'),(.62,'show','gh'),(.66,'show','lg')]
S['barada']=dict(clay,title='نهرٌ يتفرّع',year='بردى والغوطة',legend=[('b','النهر وسواقيه'),('c','البساتين')],els=e,acts=a)
# one door
def temple(ea,wa):
    return {'wl':('walls',rect(-360,-190,360,190),'n'),'wh':('zone',rect(-345,-175,-6,175),wa),'eh':('zone',rect(6,-175,345,175),ea),'dr':('zone',box(0,196,26),'a'),'ld':lab('الباب',0,262)}
e=temple('a','b')|{'le':lab('المسجد',180,-10),'lw':lab('الكنيسة',-180,-10)}
S['nisfan']=dict(clay,title='المعبد القديم نصفان',year='١٤هـ',legend=[('a','للمسلمين'),('b','للنصارى')],els=e,acts=[(0.0,'show','wl'),(0.05,'show','eh'),(0.08,'show','le'),('@وبقي','show','wh'),('@النصف','show','lw'),(.8,'show','dr'),(.8,'show','ld')])
e=temple('a','b')|{'u1':('unit',*ll(40,330),'a','sq',9),'u2':('unit',*ll(-40,330),'b','ci',9),'le':lab('المسجد',210,-110),'lw':lab('الكنيسة',-210,-110)}
del e['ld']
S['bab']=dict(clay,title='يدخلون من بابٍ واحد',year='ثم يفترقون',legend=[('a','المسلمون'),('b','النصارى')],els=e,acts=[(0.0,'show',k) for k in ('wl','eh','wh','dr','le','lw','u1','u2')]+[(.10,'move','u1',*ll(24,175)),(.10,'move','u2',*ll(-24,175)),('@أخذ','move','u1',*ll(190,20)),('@ومضى','move','u2',*ll(-190,20))])
# the churches that stayed
city=[(-430,-170),(-60,-230),(420,-190),(440,180),(0,240),(-420,200)]
e={'cw':('walls',[ll(*p) for p in city],'n'),'eh':('zone',rect(0,-90,130,70),'a'),'wh':('zone',rect(-130,-90,0,70),'b'),'lm':lab('المسجد',0,-125)}
a=[(0.0,'show',k) for k in ('cw','eh','wh')]
for i,(x,y) in enumerate(((-300,-60),(280,-90),(300,80),(-250,110))): e[f'k{i}']=('zone',box(x,y,30),'b');a.append((round(.5+.06*i,2),'show',f'k{i}'))
e['lk']=lab('كنائس باقية',-20,165);a+=[('@تركوه','side','wh','a'),('@تركوه','show','lm'),('@وبقيت','show','lk')]
S['kanais']=dict(clay,title='اتفاقٌ على النصف الثاني',year='٨٦هـ',legend=[('a','المسجد'),('b','كنائس النصارى')],els=e,acts=a)
# lead from the provinces
D=(36.3,33.51)
SQ=dict(center=(38.0,33.2),zoom=7.0,vcenter=(38.0,33.4),vzoom=6.75)
e={'cd':('castle',*D,'a'),'ld':('label',*D,'دمشق','below')}
a=[(0.0,'show','cd'),(0.0,'show','ld')]
for i,(p,q,t,lx,ly) in enumerate((((37.16,36.2),(36.2,35.0),'حلب',38.1,36.6),((44.0,33.6),(40.5,35.0),'العراق',44.0,32.7),((31.6,30.3),(33.2,32.6),'مصر',31.9,29.6),((39.4,27.4),(38.6,30.6),'الحجاز',39.8,26.9))):
    ex,ey=p[0]+(D[0]-p[0])*.88,p[1]+(D[1]-p[1])*.88;e[f'r{i}']=('arrow',[p,q,(ex,ey)],'n');e[f'l{i}']=('label',lx,ly,t,'plain');a+=[(round(.06+.15*i,2),'show',f'l{i}'),(round(.08+.15*i,2),'show',f'r{i}')]
S['rasas']=dict(SQ,title='رصاصٌ من كل إقليم',year='سقف الجامع',legend=[('n','طرق الرصاص')],els=e,acts=a)
# the fire of 461
e={'jm':('walls',rect(-260,-170,260,40),'a'),'lj':lab('الجامع',0,-60),'kh':('zone',rect(-110,110,110,210),'n'),'lk':lab('دار الإمارة',0,262),'f1':('fire',*ll(0,160),1.7),'f2':('fire',*ll(-60,10),1.5),'f3':('fire',*ll(110,-30),1.6),'f4':('fire',*ll(-170,-90),1.6),'f5':('fire',*ll(200,-120),1.5),
 'u1':('unit',*ll(-380,150),'b','ci',7),'u2':('unit',*ll(380,150),'n','tri',7)}
S['harik']=dict(clay,title='النار تنتقل إلى الجامع',year='شعبان ٤٦١هـ',legend=[('a','الجامع'),('n','الدار المجاورة')],els=e,acts=[(0.0,'show',k) for k in ('jm','lj','kh','lk','u1','u2')]+[(.05,'move','u1',*ll(-230,150)),(.05,'move','u2',*ll(230,150)),('@وأُلقيت','show','f1'),('@فوصلت','show','f2'),('@فوصلت+0.2','show','f3'),('@فوصلت+0.4','show','f4'),('@فوصلت+0.6','show','f5')])
# the water clock: twelve doors, two bowls
e={};a=[]
for i in range(12):
    t=math.pi*(1-i/11);x,y=330*math.cos(t),70-250*math.sin(t);e[f'd{i}']=('zone',box(x,y,27),'n');a+=[(0.0,'show',f'd{i}'),(round(.12+.066*i,3),'side',f'd{i}','a')]
for k,x in (('l',-130),('r',130)):
    e['w'+k]=('zone',circ(x,190,44),'a');e['f'+k]=('zone',[ll(x-24,0),ll(x+24,0),ll(x,46)],'a');e['a'+k]=('arrow',[ll(x,55),ll(x,95),ll(x,135)],'a');a+=[(0.0,'show','w'+k),(0.0,'show','f'+k),(.3,'show','a'+k)]
e['lt']=lab('بازٍ وطست',0,195);a.append((.1,'show','lt'))
S['saa']=dict(clay,title='ساعة باب جيرون',year='اثنا عشر بابًا',legend=[('n','بابٌ مفتوح'),('a','بابٌ أُغلق')],els=e,acts=a)
# the moon model, side by side
e={};a=[]
for k,x,c,t in (('s',-235,'a','ابن الشاطر'),('k',235,'b','كوبرنيكوس')):
    e['o'+k]=('zone',circ(x,0,165),c);e['p'+k]=('zone',circ(x+117,-117,56),c);e['q'+k]=('zone',circ(x+157,-157,20),'n');e['e'+k]=('zone',box(x,0,12),'n');e['l'+k]=lab(t,x,255)
    z=0.0 if k=='s' else '@كوبرنيكوس';a+=[((round(.05*j,2) if k=='s' else (z if j==0 else f'{z}+{.3*j:.1f}')),'show',q+k) for j,q in enumerate('leopq')]
S['qamar']=dict(clay,title='نموذجان للقمر',year='دائرةٌ على دائرة',legend=[('a','دمشق · القرن الثامن الهجري'),('b','بولندا · القرن العاشر الهجري')],els=e,acts=a)
# a committee in every quarter, then the cart road
e={'cw':('walls',[ll(*p) for p in city],'n'),'jm':('zone',rect(-80,-60,80,50),'a'),'lj':lab('الجامع',0,95)};a=[(0.0,'show',k) for k in e]
for i,(x,y) in enumerate(((-320,-80),(-200,-140),(180,-150),(330,-90),(340,60),(200,150),(-180,150),(-320,80))): e[f'h{i}']=('ring',*ll(x,y),30,'c');a.append((round(.08+.09*i,2),'show',f'h{i}'))
S['lajna']=dict(clay,title='لجنةٌ في كل حيّ',year='بعد حريق ١٨٩٣م',legend=[('c','أحياء دمشق'),('a','الجامع')],els=e,acts=a)
e={'rd':('zone',line([(-420,210),(-250,120),(-80,150),(90,40),(260,-90)],16),'n'),'mz':('castle',*ll(-420,210),'n'),'lm':lab('المزّة',-400,285),'jm':('zone',rect(230,-190,410,-90),'a'),'lj':lab('الجامع',320,-215),'c1':('caravan',*ll(-400,195),3,-25)}
S['araba']=dict(clay,title='عمودًا بعد عمود',year='من المزّة إلى الجامع',legend=[('n','طريق العربة'),('a','الجامع')],els=e,acts=[(0.0,'show',k) for k in e]+[(.08,'move','c1',*ll(-250,120)),(.3,'move','c1',*ll(-80,150)),(.52,'move','c1',*ll(90,40)),(.74,'move','c1',*ll(235,-75))])
CL=[k for k,s in S.items() if s['zoom']==13]
t=open('ref/tactics.py').read();i=t.index('SCENES = {');j=t.index('\n}\n',i)+3
t=t[:i]+'SCENES = {\n'+''.join(f'    "{k}": {v!r},\n' for k,v in S.items())+'}\n'+t[j:]
t=re.sub(r'name in \([^)]*\) else "Imagery',f'name in {tuple(CL)!r} else "Imagery',t)
open('tactics.py','w').write(t)
