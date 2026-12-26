"""Writes the SCENES dict of tactics.py for the al-Zahrawi film."""
import math,re,sys
sys.path.insert(0,'.')
from make_map import world_px
C=(-3.0,16.77);Z=13;CX,CY=world_px(*C,Z);N=256*2**Z
def ll(x,y):
    X,Y=CX+x*1.15,CY+y*1.15-60;return (round(X/N*360-180,5),round(math.degrees(math.atan(math.sinh(math.pi*(1-2*Y/N)))),5))
def rect(x0,y0,x1,y1): return [ll(x0,y0),ll(x1,y0),ll(x1,y1),ll(x0,y1)]
box=lambda x,y,r:rect(x-r,y-r,x+r,y+r)
def line(ps,w):
    L=[];R=[]
    for i,(x,y) in enumerate(ps):
        a,b=ps[max(0,i-1)],ps[min(len(ps)-1,i+1)];l=math.hypot(b[0]-a[0],b[1]-a[1]);nx,ny=-(b[1]-a[1])/l*w/2,(b[0]-a[0])/l*w/2
        L.append(ll(x+nx,y+ny));R.append(ll(x-nx,y-ny))
    return L+R[::-1]
clay=dict(center=C,zoom=Z,vcenter=C,vzoom=Z-.436)
circ=lambda x,y,r:[ll(x+r*math.cos(k/36*2*math.pi),y+r*math.sin(k/36*2*math.pi)) for k in range(36)]
lab=lambda t,x,y:('label',*ll(x,y),t,'plain')
S={}
ray=lambda x0,y0,x1,y1,w=6:line([(x0,y0),((x0+x1)/2,(y0+y1)/2),(x1,y1)],w)
def seg(e,a,k,x0,y0,x1,y1,n,side,t0,dt,cue=None):   # a ray drawn piece by piece
    for i in range(n):
        f,g=(i+.08)/n,(i+.92)/n;q=f'{k}{i}';e[q]=('zone',ray(x0+(x1-x0)*f,y0+(y1-y0)*f,x0+(x1-x0)*g,y0+(y1-y0)*g),side)
        a.append((f'{cue}+{round(t0+dt*i,2)}' if cue else round(t0+dt*i,3),'show',q))
# one eclipse seen from two cities, an hour apart by the local night
hand=lambda x,y,deg,r,w=9:line([(x,y),(x+r/2*math.sin(math.radians(deg)),y-r/2*math.cos(math.radians(deg))),(x+r*math.sin(math.radians(deg)),y-r*math.cos(math.radians(deg)))],w)
e={'mn':('zone',circ(0,-150,58),'n'),'lm':lab('القمر',0,-68),'dk':('zone',circ(350,60,78),'n'),'db':('zone',circ(-350,60,78),'n'),'lk':lab('كاث',350,170),'lb':lab('بغداد',-350,170)}
a=[(0.0,'show',q) for q in e]
e['mr']=('zone',circ(0,-150,62),'b');a.append(('@واحد','show','mr'))
seg(e,a,'ry',-55,-120,-285,10,6,'a',.1,.07,'@واحد');seg(e,a,'rz',55,-120,285,10,6,'a',.1,.07,'@واحد')
e['hb']=('zone',hand(-350,60,-60,64),'a');e['hk']=('zone',hand(350,60,-30,64),'a');a+=[('@قارنا','show','hb'),('@قارنا+0.5','show','hk')]
e['hg']=('zone',hand(350,60,-60,64,5),'b');a.append(('@ساعة#1','show','hg'))
e['ls']=lab('الفرق نحو ساعة',0,75);a.append(('@ساعة#1','show','ls'))
S['kusuf']=dict(clay,title='كسوفٌ واحد وليلان',year='رسمٌ توضيحي',legend=[('n','ساعة الليل في كل مدينة'),('a','لحظة الكسوف')],els=e,acts=a)
# the height of the mountain from two places on the plain
e={'gr':('zone',rect(-560,140,560,150),'n'),'mt':('zone',[ll(150,138),ll(240,20),ll(285,-40),ll(340,-150),ll(395,-50),ll(450,30),ll(540,138)],'c')};a=[(0.0,'show','gr'),(0.0,'show','mt')]
for q,x,c in(('p1',-460,'@موضعين'),('p2',-130,'@موضعين+0.6')):
    e[q]=('zone',circ(x,140,17),'a');a.append((c,'show',q))
seg(e,a,'sa',-460,132,336,-146,9,'a',.2,.06,'@موضعين');seg(e,a,'sb',-130,132,336,-146,6,'a',.8,.06,'@موضعين')
e['pl']=('zone',line([(340,-148),(340,0),(340,138)],10),'b');e['lh']=lab('٦٥٢ ذراعًا',340,-205);a+=[('@ستمئةٍ','show','pl'),('@ستمئةٍ','show','lh')]
e['l1']=lab('الموضع الأول',-430,205);e['l2']=lab('الموضع الثاني',-130,205);a+=[('@موضعين+0.2','show','l1'),('@موضعين+0.8','show','l2')]
S['irtifa']=dict(clay,title='ارتفاع الجبل من السهل',year='قرب قلعة نندنة',legend=[('a','خطّ النظر إلى القمة'),('b','ارتفاع الجبل')],els=e,acts=a)
# the dip of the horizon and the one triangle: summit, horizon, centre of the Earth
r,cy,py=185,75,-215;th=math.acos(r/(cy-py));tx,ty=r*math.sin(th),cy-r*math.cos(th)
e={'er':('zone',circ(0,cy,r),'c'),'pk':('zone',[ll(-34,cy-r+4),ll(0,py),ll(34,cy-r+4)],'n')};a=[(0.0,'show','er'),(0.0,'show','pk')]
seg(e,a,'hz',0,py,330,py,7,'n',.0,.05,'@منخفضًا')
x2,y2=tx+(tx)*.55,ty+(ty-py)*.55
seg(e,a,'sg',0,py,x2,y2,8,'a',.5,.05,'@منخفضًا')
e['ld']=lab('٣٤ دقيقة',285,-160);a.append(('@أربعًا','show','ld'))
e['lq']=lab('القمة',-85,py+5);a.append(('@القمة','show','lq'))
e['ho']=('zone',circ(tx,ty,13),'a');e['lu']=lab('الأفق',tx+85,ty+22);a+=[('@الأفق#1','show','ho'),('@الأفق#1','show','lu')]
e['ce']=('zone',circ(0,cy,13),'a');e['lc']=lab('مركز الأرض',0,cy+62);a+=[('@مركز','show','ce'),('@مركز','show','lc')]
seg(e,a,'rd',tx,ty,0,cy,5,'b',.0,.05,'@ارتسم');seg(e,a,'rh',0,cy,0,py,7,'b',.3,.05,'@ارتسم')
S['muthallath']=dict(clay,title='مثلثٌ واحد يكفي',year='الزاوية مكبَّرة للتوضيح',legend=[('c','الأرض'),('a','خطّ النظر إلى الأفق'),('b','نصف القطر')],els=e,acts=a)
CL=list(S)
t=open('ref/tactics.py').read();i=t.index('SCENES = {');j=t.index('\n}\n',i)+3
t=t[:i]+'SCENES = {\n'+''.join(f'    "{k}": {v!r},\n' for k,v in S.items())+'}\n'+t[j:]
t=re.sub(r'name in \([^)]*\) else "Imagery',f'name in {tuple(CL)!r} else "Imagery',t)
open('tactics.py','w').write(t)
