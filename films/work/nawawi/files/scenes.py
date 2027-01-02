import sys;sys.path[:0]=['..','.']
from scn import *
# twelve lessons round one day
e={'o':('zone',circ(0,0,120),'n'),'nm':lab('كلّ يوم',0,0)};a=[(0.0,'show','o'),(0.0,'show','nm')]
for i in range(12):
    t=math.radians(-90+30*i);x,y=205*math.cos(t),205*math.sin(t);e[f'b{i}z']=('zone',circ(x,y,36),'b');e[f'g{i}z']=('zone',circ(x,y,36),'a')
    a+=[(0.0,'show',f'b{i}z'),(f'@درسان+{.55*i:.2f}','show',f'g{i}z')]
S['durus']=dict(clay,title='اثنا عشر درسًا',year='شرحًا وتصحيحًا على الشيوخ',legend=[('b','ساعات اليوم'),('a','درس')],els=e,acts=a)
finish(S)
