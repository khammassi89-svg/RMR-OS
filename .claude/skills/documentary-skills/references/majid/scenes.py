import sys;sys.path[:0]=['..','.']
from scn import *
# the pole star sinks finger by finger on the way south
e={'hz':('zone',rect(-380,148,380,153),'n'),'lh':lab('الأفق',330,196)};a=[(0.0,'show','hz'),(0.0,'show','lh')]
for j,(x,n,q,t) in enumerate([(230,4,'القطب','شمالًا'),(0,3,'جنوبًا','أبعد جنوبًا'),(-230,2,'بعد','أبعد وأبعد')]):
    e[f's{j}']=('zone',circ(x,140-n*62-24,15),'a');e[f'l{j}']=lab(t,x,228);a+=[(f'@{q}','show',f's{j}'),(f'@{q}+.6','show',f'l{j}')]
    for k in range(n):
        e[f'f{j}{k}']=('zone',rect(x-46,140-(k+1)*62+6,x+46,140-k*62),'c');a.append((f'@{q}+{.35+.16*k:.2f}','show',f'f{j}{k}'))
S['qutb']=dict(clay,title='ارتفاع نجم القطب',year='يُقاس بعرض الأصابع',legend=[('a','نجم القطب'),('c','إصبع')],els=e,acts=a)
# thirty-two directions named after rising and setting stars
R=175;e={'o':('zone',circ(0,10,R+8),'n'),'i':('zone',circ(0,10,R-6),'c')};a=[(0.0,'show','o'),(0.0,'show','i')]
for k in range(32):
    t=math.pi/2-k*math.pi/16;r0=R-(70 if k%8==0 else 48 if k%4==0 else 30);e[f'k{k}']=('zone',ray(r0*math.cos(t),10-r0*math.sin(t),(R-10)*math.cos(t),10-(R-10)*math.sin(t),5),'n');a.append((f'@فقسموها+{.06*k:.2f}','show',f'k{k}'))
for i,(t,x,y) in enumerate([('الشمال',0,-212),('الجنوب',0,238)]):e[f'n{i}']=lab(t,x,y);a.append(('@فقسموها','show',f'n{i}'))
for i,(d,t,q) in enumerate([(67.5,'مطلع الثريّا','الثريّا'),(202.5,'مغيب سُهيل','سُهيل')]):
    u=math.pi/2-math.radians(d);x,y=math.cos(u),math.sin(u);e[f'p{i}']=('zone',ray(0,10,(R-10)*x,10-(R-10)*y,9),'a');e[f'q{i}']=('zone',circ((R+34)*x,10-(R+34)*y,14),'a');e[f't{i}']=lab(t,(R+130)*x,10-(R+(60 if i==0 else 26))*y)
    a+=[(f'@{q}','show',f'p{i}'),(f'@{q}','show',f'q{i}'),(f'@{q}','show',f't{i}')]
S['akhnan']=dict(clay,title='الأخنان',year='اثنتان وثلاثون جهةً بأسماء النجوم',legend=[('a','جهة نجم'),('n','خنّ')],els=e,acts=a)
finish(S)
