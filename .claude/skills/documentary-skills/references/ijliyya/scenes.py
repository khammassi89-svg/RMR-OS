import sys;sys.path[:0]=['..','.']
from scn import *
# the sighting ruler on the back of the astrolabe: star, line of sight, angle above the horizon
tick=lambda a,r0=-1,r1=0:ray(-150+128*math.cos(a),60-128*math.sin(a),-150+148*math.cos(a),60-148*math.sin(a),5)
e={'hz':('zone',rect(-340,58,340,62),'n'),'ds':('zone',circ(-150,60,120),'n'),'in':('zone',circ(-150,60,104),'c'),'ru':('zone',ray(-258,132,-42,-12,9),'a'),'st':('zone',circ(240,-200,16),'a'),'ls':('label',*ll(240,-236),'النجم','plain'),'lh':lab('الأفق',250,96),'la':lab('الارتفاع',110,10)}
a=[(0.0,'show','hz'),(0.0,'show','ds'),(0.0,'show','in'),(0.0,'show','lh'),('@تنظر','show','ru'),('@النجم','show','st'),('@النجم','show','ls')]
seg(e,a,'v',-42,-12,226,-191,9,'a',.2,.08,'@النجم')
for k in range(8):
    e[f'k{k}']=('zone',tick(math.radians(4+k*4.2)),'a');a.append((f'@فتقرأ+{.09*k:.2f}','show',f'k{k}'))
a.append(('@فتقرأ','show','la'))
S['irtifa']=dict(clay,title='قراءة ارتفاع النجم',year='بالمسطرة على ظهر الأسطرلاب',legend=[('a','خطّ النظر'),('c','ظهر الأسطرلاب')],els=e,acts=a)
# five hands
N=[('المروروذيّ',250,-130,'فعلّم'),('عليّ بن عيسى',125,-50,'عليَّ'),('خفيف',0,30,'خفيفًا'),('بطولس',-125,110,'بطولس'),('العجليّ',-290,130,'العجليَّ'),('العجلية',-250,215,'وابنته')]
e={};a=[]
for k,(t,x,y,q) in enumerate(N):
    e[f'c{k}']=('zone',circ(x,y,24),'a' if k<5 else 'b');e[f't{k}']=lab(t,x+(0 if k!=5 else 0),y-48 if k!=5 else y+56)
    a+=[(f'@{q}','show',f'c{k}'),(f'@{q}','show',f't{k}')]
    if k:
        j=k-1 if k<5 else 3;x0,y0=N[j][1:3];l=math.hypot(x-x0,y-y0);u,v=(x-x0)/l*30,(y-y0)/l*30
        e[f'r{k}']=('zone',ray(x0+u,y0+v,x-u,y-v,5),'n');a.append((f'@{q}','show',f'r{k}'))
S['silsila']=dict(clay,title='سلسلة الأيدي',year='كما يذكرها ابن النديم',legend=[('a','صانع'),('b','العجلية')],els=e,acts=a)
finish(S)
