"""Writes the SCENES dict of tactics.py for the Cordoba film."""
import math,random,re,sys
sys.path.insert(0,'.')
from make_map import world_px
C=(-4.78,37.88);Z=13;CX,CY=world_px(*C,Z);N=256*2**Z
def ll(x,y):   # px offset from the frame centre -> lon,lat
    X,Y=CX+x,CY+y;return (round(X/N*360-180,5),round(math.degrees(math.atan(math.sinh(math.pi*(1-2*Y/N)))),5))
def rect(x0,y0,x1,y1): return [ll(x0,y0),ll(x1,y0),ll(x1,y1),ll(x0,y1)]
clay=dict(center=C,zoom=Z,vcenter=C,vzoom=Z)
# mosque plan, 4 px a metre, qibla down: court, first hall, middle hall, al-Hakam's, al-Mansur's side
L,R,E=-250,50,242
court=rect(L,-390,R,-200);h1=rect(L,-190,R,-42);h2=rect(L,-34,R,66);h3=rect(L,74,R,256);side=rect(R+8,-390,E,256)
base={'ct':('zone',court,'n'),'h1':('zone',h1,'a')}
lab=lambda t,x,y:('label',*ll(x,y),t,'plain')
S={}
S['wadi']=dict(center=(-4.75,37.75),zoom=8.0,vcenter=(-4.75,37.8),vzoom=8.0,title='الوادي الكبير',year='جنوب الأندلس',legend=[('a','قرطبة'),('b','النهر')])
riv=[(-2.95,37.93),(-3.6,38.02),(-4.05,38.05),(-4.4,38.0),(-4.78,37.84),(-5.28,37.7),(-5.6,37.63),(-5.99,37.38),(-6.1,37.1),(-6.36,36.8)]
S['wadi']['els']={'rv':('zone',riv+[(a,round(b-.035,3)) for a,b in riv[::-1]],'b'),'lr':('label',-5.95,37.95,'الوادي الكبير','plain'),'cq':('castle',-4.78,37.93,'a'),'rg':('ring',-4.78,37.93,46,'a'),'lq':('label',-4.2,37.55,'قرطبة','plain'),'lj':('label',-4.7,38.5,'الجبل','plain')}
S['wadi']['acts']=[(0.0,'show','rv'),('@الوادي','show','lr'),('@جبل،','show','lj'),('@تقع','show','cq'),('@تقع','show','rg'),('@تقع','show','lq')]
S['mosque']=dict(clay,title='المسجد الجامع بقرطبة',year='١٧٠هـ وما بعدها',legend=[('a','بيت الصلاة'),('n','الصحن')],els={**base,'h2':('zone',h2,'a'),'lc':lab('الصحن',-100,-295),'l1':lab('عبد الرحمن وهشام',-100,-112),'l2':lab('زيادة من بعدهما',-100,18)},
 acts=[('@شرع','show','h1'),('@الداخل،','show','l1'),('@هشام،','show','ct'),('@هشام،','show','lc'),('@زاد','show','h2'),('@جاء','show','l2')])
S['mosque_h']=dict(clay,title='زيادة الحكم المستنصر',year='١٠٥ أذرع',legend=[('a','بيت الصلاة'),('c','زيادة الحكم')],els={**base,'h2':('zone',h2,'a'),'h3':('zone',h3,'c'),'lc':lab('الصحن',-100,-295),'l3':lab('زيادة الحكم',-100,165),'mh':('castle',*ll(-100,232),'a')},
 acts=[(0.0,'show',k) for k in('ct','h1','h2','lc')]+[('@الحكم','show','h3'),('@المستنصر','show','l3')])
del S['mosque_h']['els']['mh']
els={**base,'h2':('zone',h2,'a'),'h3':('zone',h3,'a'),'lc':lab('الجامع',-100,18),'sd':('zone',side,'c'),'ls':lab('زيادة المنصور',146,-280)}
acts=[(0.0,'show',k) for k in('ct','h1','h2','h3','lc')]
k=0
for y in(-330,-215,-100,15,130,225):
    for x in(95,190):
        els[f'u{k}']=('zone',rect(x-34,y-34,x+34,y+34),'c' if k==3 else 'n');acts.append((0.0,'show',f'u{k}'));k+=1
acts+=[('@فاطلب','side','u0','a')][:0]+[('@فاطلب',"fade",f'u{i}',0.0) for i in(0,1,2,4,5,6,7,8,9,10,11)]
S['houses']=dict({**clay,'vcenter':ll(0,-70)},title='توسعة المنصور',year='٣٧٧هـ',legend=[('a','الجامع'),('n','الدور المجاورة'),('c','صاحبة النخلة')],els={k:v for k,v in els.items() if k not in('sd','ls')},acts=acts)
# three cities along the river, about 10 miles, 21 suburbs, lamps
W=430
rv=[ll(x,150+34*math.sin(x/190)) for x in range(-1000,1001,100)];rv+=[ll(x,196+34*math.sin(x/190)) for x in range(1000,-1001,-100)]
els={'rv':('zone',rv,'b'),'lr':lab('الوادي الكبير',0,250),'wl':('walls',rect(-95,-75,95,85),'a'),'cq':('castle',*ll(0,5),'a'),'lq':lab('قرطبة',0,-110),'zh':('castle',*ll(-W,-120),'a'),'lz':lab('الزهراء',-W,-190),'zr':('castle',*ll(W,-40),'a'),'lx':lab('الزاهرة',W,-110)}
acts=[(0.0,'show',k) for k in('rv','lr','wl','cq','lq')]
random.seed(4);pts=[]
while len(pts)<21:
    x,y=random.uniform(-330,330),random.uniform(-250,330)
    if (abs(x)<140 and -150<y<125) or 110<y<290 or min([math.hypot(x-a,y-b) for a,b in pts]+[99])<62 or abs(y-(-120+80*(x+W)/(2*W)))<34: continue
    pts.append((x,y))
for i,(x,y) in enumerate(pts): els[f'r{i}']=('zone',rect(x-15,y-15,x+15,y+15),'n');acts.append(('@واحدٌ' if i<7 else '@وعشرون' if i<14 else '@ربضًا،','show',f'r{i}'))
acts+=[('@والزهراء','show','zh'),('@والزهراء','show','lz'),('@والزاهرة','show','zr'),('@والزاهرة','show','lx')]
for i in range(13):
    t=(i+.7)/13.4;x=-W+2*W*t;y=-120+80*t
    if abs(x)<115: continue
    els[f'm{i}']=('ring',*ll(x,y),13,'a');acts.append(('@قرطبة' if x<0 else '@والزهراء','show',f'm{i}'))
S['cities']=dict({**clay,'vzoom':12.75},title='عشرة أميال من الضوء',year='',legend=[('a','المدن الثلاث'),('n','الأرباض')],els=els,acts=acts)
S['fitna']=dict(center=(-4.75,37.75),zoom=8.0,vcenter=(-4.75,37.8),vzoom=8.0,title='الفتنة',year='٤٠٠هـ',legend=[('a','قرطبة'),('b','المتنازعون على الملك')],els={'cq':('castle',-4.78,37.88,'a'),'lq':('label',-4.78,37.35,'قرطبة','plain'),'a1':('unit',-6.2,38.25,'b','ci',9),'b1':('unit',-3.35,38.15,'c','tri',9),'rg':('ring',-4.78,37.88,82,'b')},
 acts=[(0.0,'show','cq'),(0.0,'show','lq'),(0.0,'show','a1'),(0.0,'show','b1'),('@واقتتل','move','a1',-5.35,38.0),('@واقتتل','move','b1',-4.2,37.98),('@الملك.','show','rg')])
S['fall']=dict(center=(-4.6,37.85),zoom=7.6,vcenter=(-4.6,38.4),vzoom=7.6,title='سقوط قرطبة',year='٦٣٣هـ',legend=[('a','قرطبة'),('b','جيش قشتالة')],els={'cq':('castle',-4.78,37.88,'a'),'lq':('label',-5.75,37.9,'قرطبة','plain'),'tl':('castle',-4.02,39.86,'b'),'lt':('label',-3.0,39.95,'طليطلة','plain'),'u1':('unit',-4.1,39.5,'b','ci',12),'ar':('arrow',[(-4.1,39.4),(-3.9,38.7),(-4.6,38.05)],'b'),'rg':('ring',-4.78,37.88,60,'b')},
 acts=[(0.0,'show','cq'),(0.0,'show','lq'),('@أخذها','show','tl'),('@أخذها','show','lt'),('@أخذها','show','u1'),('@قشتالة،','show','ar'),('@قشتالة،','move','u1',-4.55,38.25),('@شوال،','show','rg'),('@شوال،','side','cq','b')])
t=open('tactics.py').read();i=t.index('SCENES = {');j=t.index('\n}\n',i)+3
t=t[:i]+'SCENES = {\n'+''.join(f'    "{k}": {v!r},\n' for k,v in S.items())+'}\n'+t[j:]
t=re.sub(r'name in \([^)]*\) else "Imagery','name in ("mosque", "mosque_h", "houses", "cities") else "Imagery',t)
open('tactics.py','w').write(t)
