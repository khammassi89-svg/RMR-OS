import sys;sys.path[:0]=['..','.']
from scn import *
# twenty pieces of cloth, one of them flawed; then the whole price is given away
def cloth(): return {f'c{i}z':('zone',box(-240+120*(i%5),-150+95*(i//5),38),'a') for i in range(20)}
e=cloth();a=[(round(.012*i,3),'show',f'c{i}z') for i in range(20)]
e['xz']=('zone',box(0,40,38),'c');e['l1']=lab('الثوب المعيب',0,98);a+=[('@عيبًا','show','xz'),('@عيبًا+0.3','show','l1')]
S['thawb']=dict(clay,title='المتاع المُرسَل',year='عيبٌ في ثوبٍ واحد',legend=[('a','ثيابٌ سليمة'),('c','ثوبٌ معيب')],els=e,acts=a)
e=cloth();a=[(0.0,'show',f'c{i}z') for i in range(20)]
for i in range(20):
    e[f's{i}z']=('zone',box(-240+120*(i%5),-150+95*(i//5),38),'n');a.append((f'@المتاع+{.07*i:.2f}','show',f's{i}z'))
S['sadaqa']=dict(clay,title='ثمن المتاع كلّه',year='صدقة',legend=[('n','ما تصدّق بثمنه')],els=e,acts=a)
# both roads of the argument end at the same gate
e={'o':('zone',circ(0,-170,40),'n'),'k':('zone',shape[3](-210,-30,46),'b'),'s':('zone',shape[3](210,-30,46),'a'),'z':('zone',rect(-120,120,120,190),'c'),
 'w1':('zone',ray(-32,-145,-178,-62,8),'b'),'w2':('zone',ray(32,-145,178,-62,8),'a'),'w3':('zone',ray(-185,8,-70,116,8),'b'),'w4':('zone',ray(185,8,70,116,8),'a'),
 'l0':lab('قولي: لا أصلح',0,-232),'l1':lab('كاذب',-300,-30),'l2':lab('صادق',300,-30),'l3':lab('لا أصلح للقضاء',0,235)}
a=[(0.0,'show','o'),(0.0,'show','l0'),('@كاذبًا','show','w1'),('@كاذبًا','show','k'),('@كاذبًا','show','l1'),('@أصلح','show','w3'),('@أصلح','show','z'),('@أصلح','show','l3'),
   ('@صادقًا','show','w2'),('@صادقًا','show','s'),('@صادقًا','show','l2'),('@أصلح#1','show','w4')]
S['hujja']=dict(clay,title='جملةٌ أُغلقت من الجهتين',year='أبو حنيفة والمنصور',legend=[('b','إن كان كاذبًا'),('a','إن كان صادقًا')],els=e,acts=a)
finish(S)
