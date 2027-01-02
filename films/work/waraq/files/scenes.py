import sys;sys.path[:0]=['..','.']
from scn import *
# six sheets, each with the name of a kind of paper in al-Nadim's list
e={};a=[]
for i,t in enumerate(('السليمانيّ','الطلحيّ','النوحيّ','الفرعونيّ','الجعفريّ','الطاهريّ')):
    x,y=250-250*(i%3),-110+190*(i//3);c='@السليمانيّ' if i==0 else '@و'+t
    e[f's{i}z']=('zone',rect(x-100,y-72,x+100,y+72),'n');e[f's{i}t']=lab(t,x,y);a+=[(c,'show',f's{i}z'),(c,'show',f's{i}t')]
S['anwa']=dict(clay,title='أنواع الورق الخراسانيّ',year='الفهرست لابن النديم',legend=[('n','ورقٌ يُنسب إلى صاحبه')],els=e,acts=a)
# ten copies; one is lost, nine remain
e={};a=[]
for i in range(10):
    x,y=-280+140*(i%5),-110+190*(i//5)
    e[f'c{i}z']=('zone',rect(x-46,y-64,x+46,y+64),'a');a.append((f'@عشر+{.06*i:.2f}','show',f'c{i}z'))
    if i==6:e['xz']=('zone',rect(x-46,y-64,x+46,y+64),'x' if False else 'b');a.append(('@احترقت','show','xz'))
e['l']=lab('بقيت تسع',0,200);a.append(('@بقيت','show','l'))
e['m']=('zone',rect(-346,-194,-320,-180),'n');a.append((0.0,'show','m'));del e['m'];a.pop()
S['nusakh']=dict(clay,title='عشر نسخ',year='كتابٌ لا يضيع بسهولة',legend=[('a','نسخةٌ باقية'),('b','نسخةٌ احترقت')],els=e,acts=a)
finish(S)
