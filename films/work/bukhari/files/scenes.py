import sys;sys.path[:0]=['..','.']
from scn import *
# four chains (right) and four texts (left): the same shape belongs together; first joined wrongly, then put right
Y=[-120,-38,44,126];e={'h1':lab('السند',150,-182),'h2':lab('المتن',-150,-182)};a=[(0.0,'show','h1'),(0.0,'show','h2')]
for i,y in enumerate(Y):
    for k,x in(('r',150),('l',-150)):e[f'{k}m{i}']=('zone',shape[i](x,y,26),'n');a.append((0.0,'show',f'{k}m{i}'))
for i,j in enumerate((2,0,3,1)):e[f'w{i}']=('zone',ray(116,Y[i],-116,Y[j],5),'a');a.append((.3+.25*i,'show',f'w{i}'))
for i,c in enumerate(('@أمّا','@والثاني','@متنٍ','@سنده')):
    e[f'k{i}']=('zone',ray(116,Y[i],-116,Y[i],8),'c');a+=[(c,'fade',f'w{i}',0),(c+'+0.25','show',f'k{i}')]
S['isnad']=dict(clay,title='مئة حديثٍ مقلوبة',year='كلّ متنٍ يعود إلى سنده',legend=[('a','ما خلطوه'),('c','ما ردّه البخاري')],els=e,acts=a)
finish(S)
