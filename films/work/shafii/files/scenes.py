import sys;sys.path[:0]=['..','.']
from scn import *
# ten arrows on a round target: nine inside, one outside
e={'t1':('zone',circ(0,10,165),'n'),'t2':('zone',circ(0,10,112),'b'),'t3':('zone',circ(0,10,56),'n')};a=[(0.0,'show',k) for k in e]
for i,(x,y) in enumerate(((-18,4),(26,-22),(8,38),(-58,-30),(62,32),(-34,72),(78,-58),(-96,30),(20,-92),(205,-120))):
    e[f'h{i}']=('zone',circ(x,10+y,11),'a' if i<9 else 'c');a.append((f'@بسهامه+{.18*i:.2f}','show',f'h{i}'))
e['l1']=lab('تسعةٌ في الهدف',0,232);a.append(('@عشرة','show','l1'))
S['hadaf']=dict(clay,title='من كلّ عشرة أسهم',year='تسعةٌ تصيب',legend=[('a','أصاب'),('c','أخطأ')],els=e,acts=a)
# the night cut in three equal parts
def sec(d0,d1,r=170,x=0,y=10):
    return [ll(x,y)]+[ll(x+r*math.cos(math.radians(d0+(d1-d0)*k/18)),y-r*math.sin(math.radians(d0+(d1-d0)*k/18))) for k in range(19)]
e={'o':('zone',circ(0,10,184),'n')};a=[(0.0,'show','o')]
for k,(d,c,cue,t,x,y) in enumerate(((92,'b','@يكتب','يكتب',-215,-60),(-28,'a','@يصلّي','يصلّي',215,-60),(-148,'c','@ينام','ينام',0,232))):
    e[f'p{k}z']=('zone',sec(d,d+116),c);e[f'nm{k}']=lab(t,x,y);a+=[(cue,'show',f'p{k}z'),(cue,'show',f'nm{k}')]
S['layl']=dict(clay,title='ليلة الشافعي',year='ثلاثة أثلاث',legend=[('b','كتابة'),('a','صلاة'),('c','نوم')],els=e,acts=a)
finish(S)
