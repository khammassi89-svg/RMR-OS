import sys;sys.path[:0]=['..','.']
from scn import *
# three tongues flow into the fourth
e={'z':('zone',circ(0,120,74),'a'),'lz':lab('العربية',0,120)};a=[('@العربية','show','z'),('@العربية','show','lz')]
for i,(x,t,c) in enumerate(((-250,'اليونانية','@باليونانية'),(0,'السريانية','@والسريانية'),(250,'الفارسية','@والفارسية'))):
    e[f'b{i}z']=('zone',shape[i](x,-130,64),'bcn'[i]);e[f'nm{i}']=lab(t,x,-130);a+=[(c,'show',f'b{i}z'),(c,'show',f'nm{i}')]
    e[f'w{i}']=('zone',ray(x*.82,-58,x*.28,58,9),'bcn'[i]);a.append((f'@العربية+{.2*i:.1f}','show',f'w{i}'))
S['lughat']=dict(clay,title='ألسنة حنين',year='أربع لغات',legend=[('a','لسان الترجمة')],els=e,acts=a)
# three damaged copies compared; the gaps of one are filled from the others
gap=({2,5},{0,5},{3,6});e={};a=[]
for r in range(3):
    for c in range(8):
        x,y=-245+70*c,-170+80*r
        if c not in gap[r]:e[f'c{r}{c}']=('zone',box(x,y,27),'b');a.append((round(.01*c+.03*r,3),'show',f'c{r}{c}'))
    e[f'nm{r}']=lab(('نسخةٌ أولى','نسخةٌ ثانية','نسخةٌ ثالثة')[r],370,-170+80*r);a.append((round(.03*r,3),'show',f'nm{r}'))
for c in range(8):e[f'g{c}']=('zone',box(-245+70*c,120,29),'a');a.append((f'@ليصحّح+{.13*c:.2f}','show',f'g{c}'))
e['nmz']=lab('الأصل المصحَّح',370,120);a.append(('@ليصحّح','show','nmz'))
S['nusakh']=dict(clay,title='مقارنة النسخ',year='ما نقص في واحدةٍ وُجد في أخرى',legend=[('b','كلامٌ باقٍ'),('a','ما صُحّح')],els=e,acts=a)
finish(S)
