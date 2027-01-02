import sys;sys.path[:0]=['..','.']
from scn import *
big=lambda t,x,y:('label',*ll(x,y),t,'big')
def cell(e,a,k,x,y,t,side,cue,r=58):
    e[k+'z']=('zone',box(x,y,r),side);e[k+'t']=big(t,x,y);a+=[(cue,'show',k+'z'),(cue,'show',k+'t')]
# two Roman numbers that have no columns
e={};a=[]
for r,(w,y) in enumerate((('MCCXLVII',-120),('DCCCXXIX',40))):
    for i,c in enumerate(w): cell(e,a,f'r{r}{i}',-300+88*i,y,c,'nb'[r],round(.02*i+.12*r,3),40)
e['x']=big('×',400,-40);a.append((.2,'show','x'));e['l']=lab('لا آحاد، ولا عشرات، ولا مئات',0,170);a.append(('@خانات','show','l'))
S['rumi']=dict(clay,title='١٢٤٧ × ٨٢٩',year='بالأرقام الرومانية',legend=[('n','العدد الأوّل'),('b','العدد الثاني')],els=e,acts=a)
# a one, then three empty circles that turn it into a thousand
e={};a=[];cell(e,a,'o',-255,-40,'1','a',0.0,72)
for i,(c,l) in enumerate((('@ضعها','عشرة'),('@ثانيةً','مئة'),('@ثالثةً','ألف'))):
    x=-85+170*i;e[f'z{i}']=('zone',circ(x,-40,70),'b');e[f'i{i}']=('zone',circ(x,-40,40),'n');e[f'l{i}']=lab(l,x,90);a+=[(c,'show',f'z{i}'),(c,'show',f'i{i}'),(c+'+0.3','show',f'l{i}')]
S['alf']=dict(clay,title='ماذا يفعل الصفر؟',year='يحفظ المكان',legend=[('a','واحد'),('b','صفر')],els=e,acts=a)
# 15 against 105
e={};a=[]
for i,t in enumerate(('مئات','عشرات','آحاد')): e[f'h{i}']=lab(t,-150+150*i,-235);a.append((.01*i,'show',f'h{i}'))
for i,t in ((1,'1'),(2,'5')): cell(e,a,f'a{i}',-150+150*i,-140,t,'a',.03)
for i,t in ((0,'1'),(1,'0'),(2,'5')): cell(e,a,f'b{i}',-150+150*i,30,t,'b' if t=='0' else 'a','@يقف')
e['l1']=lab('خمسة عشر',330,-140);e['l2']=lab('مئةٌ وخمسة',330,30);a+=[('@خمسة','show','l1'),('@مئةٌ','show','l2')]
S['khana']=dict(clay,title='المكان يصنع القيمة',year='١٥ أم ١٠٥؟',legend=[('b','الصفر يحفظ الخانة')],els=e,acts=a)
# the same ten signs, two hands
e={};a=[]
for i in range(10):
    x=-360+80*i;cell(e,a,f'm{i}',x,-130,'٠١٢٣٤٥٦٧٨٩'[i],'a',round(.02*i,3),37);cell(e,a,f'g{i}',x,60,'0123456789'[i],'b',f'@وكتبها+{.1*i:.1f}',37)
e['l1']=lab('المشرق',0,-205);e['l2']=lab('المغرب والأندلس',0,145);a+=[(0.0,'show','l1'),('@وكتبها','show','l2')]
S['wajhan']=dict(clay,title='أختان من أمٍّ واحدة',year='أشكالها كما نكتبها اليوم',legend=[('a','أرقام المشرق'),('b','أرقام المغرب')],els=e,acts=a)
# sifr -> zephirum -> zero ; sifr -> cipher
e={};a=[]
def node(k,x,y,t,s,c,w=110): e[k+'z']=('zone',rect(x-w,y-38,x+w,y+38),s);e[k+'t']=lab(t,x,y);a.extend([(c,'show',k+'z'),(c,'show',k+'t')])
node('s',0,-170,'صِفر','a',0.0);node('f',-200,-20,'zephirum','n','@زفيروم');node('z',-200,140,'zero','b','@زيرو');node('c',200,140,'cipher','c','@سايفر')
e['r1']=('zone',ray(-45,-125,-165,-65,8),'n');e['r2']=('zone',ray(-200,25,-200,95,8),'b');e['r3']=('zone',ray(45,-125,175,95,8),'c');a+=[('@زفيروم','show','r1'),('@زيرو','show','r2'),('@سايفر','show','r3')]
S['kalima']=dict(clay,title='كلمةٌ عربية في لغات العالم',year='من صفر إلى زيرو',legend=[('a','العربية'),('n','لاتينية ليوناردو')],els=e,acts=a)
finish(S)
