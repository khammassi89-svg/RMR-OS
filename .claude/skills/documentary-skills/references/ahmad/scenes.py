import sys;sys.path[:0]=['..','.']
from scn import *
# twenty-four scholars are asked; most give way, four refuse, then two, and two stay
P=[(-235+94*c,-120+80*r) for r in range(4) for c in range(6)];keep=[8,9,14,15]
e={};a=[]
for i,(x,y) in enumerate(P):
    e[f'n{i}s']=('zone',circ(x,y,24),'c' if i in(8,15) else 'b');a.append((round(.008*i,3),'show',f'n{i}s'))
    if i not in keep:a.append((f'@فأجابوا+{.04*i:.2f}','fade',f'n{i}s',.12))
a+=[('@اثنان','fade','n9s',.12),('@اثنان+0.2','fade','n14s',.12)]
e['l1']=lab('أحمد بن حنبل',-47,-88);e['l2']=lab('محمد بن نوح',47,96)
a+=[('@رجلان','show','l1'),('@رجلان','show','l2')]
S['arbaa']=dict(clay,title='السؤال نفسه للجميع',year='من بقي على قوله؟',legend=[('b','العلماء'),('c','من ثبت')],els=e,acts=a)
finish(S)
