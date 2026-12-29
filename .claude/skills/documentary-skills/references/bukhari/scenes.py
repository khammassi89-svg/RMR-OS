import sys;sys.path[:0]=['..','.']
from scn import *
# four chains (right) and four texts (left): the same shape belongs together; first joined wrongly, then put right
Y=[-150,-46,58,162];e={'h1':lab('السند',260,-226),'h2':lab('المتن',-260,-226)};a=[(0.0,'show','h1'),(0.0,'show','h2')]
for i,y in enumerate(Y):
    for k,x in(('r',260),('l',-260)):e[f'{k}m{i}']=('zone',shape[i](x,y,36),'n');a.append((0.0,'show',f'{k}m{i}'))
for i,j in enumerate((2,0,3,1)):e[f'w{i}']=('zone',ray(212,Y[i],-212,Y[j],5),'a');a.append((round(.02+.02*i,2),'show',f'w{i}'))
for i,c in enumerate(('@أمّا','@والثاني','@متنٍ','@سنده')):
    e[f'k{i}']=('zone',ray(212,Y[i],-212,Y[i],8),'c');a+=[(c,'fade',f'w{i}',0),(c+'+0.25','show',f'k{i}')]
S['isnad']=dict(clay,title='مئة حديثٍ مقلوبة',year='كلّ متنٍ يعود إلى سنده',legend=[('a','ما خلطوه'),('c','ما ردّه البخاري')],els=e,acts=a)
finish(S)
