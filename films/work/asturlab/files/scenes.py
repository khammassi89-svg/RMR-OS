import sys;sys.path[:0]=['..','.']
from scn import *
cs,sn=(lambda d:math.cos(math.radians(d))),(lambda d:math.sin(math.radians(d)))
loop=lambda x,y,r,w=7:line([(x+r*cs(k*10),y+r*sn(k*10)) for k in range(37)],w)
arc=lambda x,y,r,a0,a1,w=5:line([(x+r*cs(a0+(a1-a0)*k/12),y+r*sn(a0+(a1-a0)*k/12)) for k in range(13)],w)
ST=[(205,118),(250,150),(300,128),(20,140),(75,110),(120,146),(160,92)]
def astro(e,a,q,Y=0,R=210):
    e['m']=('zone',loop(0,Y,R,16),'a');e['th']=('zone',loop(0,Y-R-26,18,7),'a');a+=[(q[0],'show','m'),(q[0],'show','th')]
    for k in range(24): e[f'k{k}']=('zone',ray((R-28)*cs(k*15),Y+(R-28)*sn(k*15),(R-12)*cs(k*15),Y+(R-12)*sn(k*15),4),'a');a.append((q[0],'show',f'k{k}'))
    for k,(dy,r) in enumerate(((18,150),(34,108),(46,66))): e[f'p{k}']=('zone',loop(0,Y-dy,r,4),'b');a.append((q[1],'show',f'p{k}'))
    e['h']=('zone',arc(0,Y-120,190,35,145,5),'b');a.append((q[1],'show','h'))
    e['sp']=('zone',loop(0,Y+40,118,10),'n');a.append((q[2],'show','sp'))
    for k,(d,r) in enumerate(ST):
        x,y=r*cs(d),Y+r*sn(d);e[f'w{k}']=('zone',ray(x*.78,Y+(y-Y)*.78,x,y,5),'n');e[f's{k}']=('zone',shape[3](x,y,13),'c');a+=[(q[2],'show',f'w{k}'),(q[2],'show',f's{k}')]
    if len(q)>3: e['r']=('zone',ray(-R*.9*cs(35),Y+R*.9*sn(35),R*.9*cs(35),Y-R*.9*sn(35),12),'a');a.append((q[3],'show','r'))
e={};a=[];astro(e,a,(0.0,.06,.14,.22));S['qurs']=dict(clay,title='الأسطرلاب',year='رسمٌ توضيحيّ',legend=[('a','القرص والحافّة'),('n','العنكبوت'),('c','نجوم')],els=e,acts=a)
e={};a=[];astro(e,a,('@الأمّ','@صفيحةٌ','@العنكبوت','@مسطرةٌ'))
for k,(t,x,y,c) in enumerate((('الأمّ',330,-150,'@الأمّ'),('الصفيحة',345,0,'@صفيحةٌ'),('العنكبوت',345,140,'@العنكبوت'),('المسطرة',-345,-130,'@مسطرةٌ'))): e[f'l{k}']=lab(t,x,y);a.append((c,'show',f'l{k}'))
S['ajza']=dict(clay,title='أجزاء الأسطرلاب',year='رسمٌ توضيحيّ',legend=[('a','الأمّ والمسطرة'),('b','الصفيحة: أفق المدينة'),('n','العنكبوت'),('c','نجوم')],els=e,acts=a)
# sighting a star through the two holes; the angle is its height
e={'g':('zone',rect(-380,178,380,190),'n'),'d':('zone',loop(-180,60,80,10),'a'),'ru':('zone',ray(-245,112,-115,8,10),'a'),'st':('zone',shape[3](290,-316*.9,24),'c'),'l1':lab('النجم',210,-285),'l2':lab('الأفق',300,225),'l3':lab('الارتفاع',45,20)}
a=[(0.0,'show','g'),(0.0,'show','l2'),(0.0,'show','d'),(.05,'show','ru'),('@النجم','show','st'),('@النجم','show','l1')]
seg(e,a,'q',-100,-4,262,-262,9,'c',0,.12,'@الثقبين');e['an']=('zone',arc(-180,60,150,0,-38,7),'b');a+=[('@ارتفاعه','show','an'),('@ارتفاعه','show','l3')]
S['irtifa']=dict(clay,title='ارتفاع النجم',year='من الثقبين إلى السماء',legend=[('c','خطّ النظر'),('b','زاوية الارتفاع')],els=e,acts=a)
# the sphere flattened onto one plane
e={'sp':('zone',loop(-230,0,140,9),'a'),'eq':('zone',line([(-230+140*cs(k*10),40*sn(k*10)) for k in range(37)],5),'a'),'pl':('zone',ray(210,-210,210,210,12),'n'),'l1':lab('الكرة',-230,195),'l2':lab('السطح',300,0)}
a=[(0.0,'show','sp'),(0.0,'show','eq'),(0.0,'show','l1'),(.12,'show','pl'),(.12,'show','l2')]
for i,(d,y2) in enumerate(((-55,-160),(-25,-75),(10,25),(40,115))):
    x,y=-230+140*cs(d),140*sn(d);e[f's{i}']=('zone',shape[3](x,y,15),'c');a.append((.03*i,'show',f's{i}'));seg(e,a,f'r{i}',x,y,200,y2,6,'b',.2+.05*i,.02);e[f't{i}']=('zone',shape[3](210,y2,15),'c');a.append((.36+.05*i,'show',f't{i}'))
S['isqat']=dict(clay,title='كرةٌ تصير قرصًا',year='كلّ نجمٍ يجد مكانه',legend=[('c','نجوم'),('b','الإسقاط')],els=e,acts=a)
# height of a tower from the angle and the distance
e={'g':('zone',rect(-330,170,330,182),'n'),'t':('zone',rect(190,-150,240,170),'a'),'tc':('zone',[ll(180,-150),ll(250,-150),ll(215,-200)],'a'),'o':('zone',circ(-250,150,18),'c'),'l1':lab('المئذنة',290,-20),'l2':lab('المسافة معلومة',-20,225)}
a=[(0.0,'show','g'),(0.0,'show','t'),(0.0,'show','tc'),(0.0,'show','l1'),(.05,'show','o')];seg(e,a,'q',-232,140,206,-190,9,'c',.1,.02);e['an']=('zone',arc(-250,150,110,0,-37,7),'b');a+=[(.3,'show','an'),(.4,'show','l2')]
S['midhana']=dict(clay,title='ارتفاعٌ بلا صعود',year='زاويةٌ ومسافة',legend=[('c','خطّ النظر'),('b','الزاوية')],els=e,acts=a)
e={'b':('zone',circ(-290,-20,95),'a'),'b2':('zone',el(-290,-20,95,26),'n'),'d':('zone',loop(0,-20,95,10),'b'),'d2':('zone',loop(0,-4,50,6),'b'),'k':('zone',ray(290,-120,290,90,13),'c'),'l1':lab('كرة',-290,135),'l2':lab('سطح',0,135),'l3':lab('خطّ',290,145)}
a=[('@كرة','show','b'),('@كرة','show','b2'),('@كرة','show','l1'),('@سطح','show','d'),('@سطح','show','d2'),('@سطح','show','l2'),('@خطّ','show','k'),('@خطّ','show','l3')]
S['khatt']=dict(clay,title='من كرةٍ إلى خطّ',year='عصا الطوسيّ',legend=[('a','ثلاثة أبعاد'),('b','بُعدان'),('c','بُعدٌ واحد')],els=e,acts=a)
e={};a=[]
for i,(c,t,l,x,y) in enumerate((('@الدبران','الدبران','Aldebaran',270,-90),('@والطائر','النسر الطائر','Altair',0,40),('@ورجل','رجل الجبّار','Rigel',-270,-60))):
    e[f's{i}']=('zone',shape[3](x,y,42),'a');e[f'a{i}']=lab(t,x,y-75);e[f'b{i}']=lab(l,x,y+85);a+=[(c,'show',f's{i}'),(c,'show',f'a{i}'),(c+'+0.3','show',f'b{i}')]
S['nujum']=dict(clay,title='أسماءٌ عربية في السماء',year='ما زالت تُستعمل إلى اليوم',legend=[('a','نجم')],els=e,acts=a)
finish(S)
