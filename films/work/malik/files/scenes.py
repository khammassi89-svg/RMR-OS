import sys;sys.path[:0]=['..','.']
from scn import *
# forty-eight questions: sixteen are answered, thirty-two get "I do not know"
e={};a=[]
for r in range(6):
    for c in range(8):
        i=r*8+c;x,y=-245+70*c,-170+62*r;e[f'd{i}z']=('zone',circ(x,y,23),'b');a.append((round(.004*i,3),'show',f'd{i}z'))
        if i<16:e[f'g{i}z']=('zone',circ(x,y,23),'a');a.append((f'@فأجاب+{.05*i:.2f}','show',f'g{i}z'))
e['l1']=lab('أجاب عنها',330,-139);e['l2']=lab('لا أدري',330,46);a+=[('@فأجاب+0.9','show','l1'),('@اثنتين','show','l2')]
S['ladri']=dict(clay,title='ثمانٍ وأربعون مسألة',year='في مجلسٍ واحد',legend=[('a','أجاب: ١٦'),('b','لا أدري: ٣٢')],els=e,acts=a)
# a plain round shield stops the arrows; without it they pass
e={'t1':('zone',circ(-60,0,165),'n'),'t2':('zone',circ(-60,0,118),'a'),'t3':('zone',circ(-60,0,36),'n')};a=[(0.0,'show',k) for k in e]
for i,y in enumerate((-110,-45,20,85)):
    x=-60+math.sqrt(165**2-y*y)+8;e[f'r{i}']=('zone',ray(x+26,y,x+200,y,7),'b');e[f'h{i}']=('zone',[ll(x,y),ll(x+30,y-13),ll(x+30,y+13)],'b')
    a+=[(f'@سهم+{.22*i:.2f}','show',f'r{i}'),(f'@سهم+{.22*i:.2f}','show',f'h{i}')]
    e[f'q{i}r']=('zone',ray(-330,y,x+200,y,7),'c');a.append((f'@بلا+{.1*i:.2f}','show',f'q{i}r'))
a+=[('@بلا',"fade",k,.12) for k in('t1','t2','t3')]
S['turs']=dict(clay,title='تُرس العالِم',year='لا أدري',legend=[('a','الترس'),('b','السؤال'),('c','سهمٌ بلا ترس')],els=e,acts=a)
finish(S)
