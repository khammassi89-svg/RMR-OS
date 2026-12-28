import sys;sys.path[:0]=['..','.']
from scn import *
# one degree of the circle, then the whole circle
R=170;e={'o':('zone',circ(0,20,R),'n'),'i':('zone',circ(0,20,R-12),'c'),'l1':lab('درجةٌ واحدة: ٦٦ ميلًا وثلثان',0,-212)};a=[(0.0,'show','o'),(0.0,'show','i')]
for j,d in enumerate((90,82)):
    t=math.radians(d);e[f'r{j}']=('zone',ray(0,20,(R+26)*math.cos(t),20-(R+26)*math.sin(t),6),'a');a.append((.3+.5*j,'show',f'r{j}'))
a.append((1.0,'show','l1'))
e['l2']=lab('المحيط: ٢٤ ألف ميل',0,254);a.append(('@أربعةٌ','show','l2'))
for k in range(36):
    t=math.radians(90-k*10);e[f'k{k}']=('zone',ray((R-26)*math.cos(t),20-(R-26)*math.sin(t),(R+6)*math.cos(t),20-(R+6)*math.sin(t),6),'a');a.append((f'@الدائرة+{.05*k:.2f}','show',f'k{k}'))
S['daraja']=dict(clay,title='قياس الأرض',year='طول درجةٍ × ٣٦٠',legend=[('a','ما قيس'),('c','الأرض')],els=e,acts=a)
# a float lifts a conical valve
e={'w1':('zone',rect(-190,-150,-178,190),'n'),'w2':('zone',rect(178,-150,190,190),'n'),'b1':('zone',rect(-190,178,-22,190),'n'),'b2':('zone',rect(22,178,190,190),'n'),'wt':('zone',rect(-177,16,177,177),'b'),
 'cn':('zone',[ll(-30,150),ll(30,150),ll(0,196)],'a'),'rd':('zone',rect(-4,20,4,150),'n'),'fl':('zone',el(0,10,64,30),'c'),'l1':lab('عوّامة',118,-14),'l2':lab('صمّام مخروطيّ',112,140),'l3':lab('الماء',-118,130)}
a=[(0.0,'show','w1'),(0.0,'show','w2'),(0.0,'show','b1'),(0.0,'show','b2'),(.5,'show','wt'),(.5,'show','l3'),('@عوّامةً','show','fl'),('@عوّامةً','show','l1'),('@وصمّامًا','show','rd'),('@وصمّامًا','show','cn'),('@وصمّامًا','show','l2')]
S['awwama']=dict(clay,title='آلةٌ تعمل وحدها',year='الماء يحرّك العوّامة، والعوّامة تحرّك الصمّام',legend=[('c','العوّامة'),('a','الصمّام'),('b','الماء')],els=e,acts=a)
finish(S)
