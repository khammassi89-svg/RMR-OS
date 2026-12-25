"""Writes the SCENES dict of tactics.py for the Cairo film."""
import math,random,re,sys
sys.path.insert(0,'.')
from make_map import world_px
C=(31.25,30.03);Z=13;CX,CY=world_px(*C,Z);N=256*2**Z
def ll(x,y):
    X,Y=CX+x,CY+y;return (round(X/N*360-180,5),round(math.degrees(math.atan(math.sinh(math.pi*(1-2*Y/N)))),5))
def rect(x0,y0,x1,y1): return [ll(x0,y0),ll(x1,y0),ll(x1,y1),ll(x0,y1)]
box=lambda x,y,r:rect(x-r,y-r,x+r,y+r)
clay=dict(center=C,zoom=Z,vcenter=C,vzoom=Z)
lab=lambda t,x,y:('label',*ll(x,y),t,'plain')
def river(x,w=62):
    a=[ll(x+22*math.sin(y/210),y) for y in range(-900,901,90)]
    return a+[ll(x+w+22*math.sin(y/210),y) for y in range(900,-901,-90)]
S={}
# the tent, then the town around it
els={'rv':('zone',river(-430),'b'),'lr':lab('النيل',-400,-150),'cq':('castle',*ll(-255,200),'b'),'lq':lab('الحصن',-255,262),'tn':('zone',box(60,30,30),'a'),'rg':('ring',*ll(60,30),58,'a'),'lt':lab('الخيمة',60,-62),'ms':('zone',rect(-75,60,-25,110),'c'),'lm':lab('المسجد',-50,160)}
acts=[(0.0,'show',k) for k in('rv','lr','cq','lq','tn','rg','lt')]
random.seed(7);P=[]
while len(P)<34:
    x,y=random.uniform(-190,350),random.uniform(-230,270)
    if math.hypot(x-60,y-30)<105 or abs(x-60)<75 and -100<y<-30 or -110<x<5 and 30<y<200 or min([math.hypot(x-a,y-b) for a,b in P]+[99])<48: continue
    P.append((x,y))
P.sort(key=lambda p:math.hypot(p[0]-60,p[1]-30))
for i,(x,y) in enumerate(P): els[f'h{i}']=('zone',box(x,y,15),'n');acts.append(('@حول' if i<10 else '@وبنوا' if i<22 else '@بيوتهم.','show',f'h{i}'))
acts+=[('@أول','show','ms'),('@أول','show','lm')]
S['khayma']=dict(clay,title='الفسطاط',year='أول مدينةٍ إسلامية في مصر',legend=[('a','خيمة القائد'),('n','بيوت الناس'),('b','الحصن')],els=els,acts=acts)
# Fustat and the new city to the north
def cities(): return {'rv':('zone',river(-430),'b'),'lr':lab('النيل',-400,20),'fu':('zone',rect(-250,130,-40,300),'n'),'lf':lab('الفسطاط',-145,100),'qa':('zone',rect(40,-290,300,-60),'a'),'wl':('walls',rect(40,-290,300,-60),'a'),'lq':lab('القاهرة',170,-320)}
e=cities();e['lq']=lab('المدينة الجديدة',170,-320)
S['khitta']=dict(clay,title='مدينة جوهر',year='٣٥٨هـ',legend=[('a','المدينة الجديدة'),('n','الفسطاط')],els=e,acts=[(0.0,'show',k) for k in('rv','lr','fu','lf')]+[('@مدينةً','show','qa'),('@مدينةً','show','wl'),('@مدينةً','show','lq')])
# the study circle: 35 men beside the mosque's court
e={'hl':('zone',rect(-250,20,250,250),'a'),'ct':('zone',rect(-250,-230,250,10),'n'),'lh':lab('بيت الصلاة',0,215),'lc':lab('الصحن',0,-185),'hs':('zone',rect(290,60,390,170),'c'),'ld':lab('دار الفقهاء',340,220)}
a=[(0.0,'show',k) for k in('hl','ct','lh','lc')]+[('@دارٌ','show','hs'),('@دارٌ','show','ld')]
for i in range(35):
    r=70 if i<14 else 112;n=14 if i<14 else 21;j=i if i<14 else i-14;t=2*math.pi*j/n
    e[f'd{i}']=('zone',box(r*math.cos(t),-45+r*math.sin(t)*.86,8),'c');a.append(('@تحلّقوا' if i<14 else '@خمسةً','show',f'd{i}'))
S['halqa']=dict(clay,title='أول حلقةٍ براتب',year='٣٧٨هـ',legend=[('a','الجامع الأزهر'),('c','الفقهاء ودارهم')],els=e,acts=a)
# the fire of Fustat, the refugees
e=cities();a=[(0.0,'show',k) for k in('rv','lr','fu','lf','qa','wl','lq')]
for i,(x,y) in enumerate([(-215,170),(-145,190),(-80,165),(-190,255),(-105,262)]): e[f'f{i}']=('fire',*ll(x,y));a.append((0.02+.03*i,'show',f'f{i}'))
for i,(x,y) in enumerate([(-20,170),(10,215),(30,130)]):
    e[f'u{i}']=('unit',*ll(x,y),'n','dia',8);a+=[('@أربعةً','show',f'u{i}'),('@ونزل','move',f'u{i}',*ll(110+70*i,-140-30*(i%2)))]
S['hariq']=dict(clay,title='حريق الفسطاط',year='٥٦٤هـ',legend=[('a','القاهرة'),('n','الفسطاط وأهلها')],els=e,acts=a)
eg=dict(zoom=7.0,vzoom=7.1,center=(31.6,27.5),vcenter=(32.0,27.9))
nile=[(31.26,30.0),(31.2,29.2),(30.85,28.3),(31.0,27.4),(31.7,26.6),(32.65,26.1),(32.7,25.4),(32.9,24.6),(32.9,24.2)]
S['nile']=dict(eg,title='مع النيل إلى الجنادل',year='',legend=[('a','طريق ابن الهيثم')],els={'cq':('castle',31.26,30.05,'a'),'lq':('label',31.9,30.55,'القاهرة','plain'),'ar':('arrow',nile,'a'),'rg':('ring',32.9,24.09,46,'a'),'la':('label',34.0,24.1,'أسوان','plain')},
 acts=[(0.0,'show','cq'),(0.0,'show','lq'),('@مع','show','ar'),('@الجنادل','show','rg'),('@أسوان.','show','la')])
S['franks']=dict(center=(33.0,31.0),zoom=7.9,vcenter=(33.0,30.4),vzoom=7.6,title='زحف الفرنج على مصر',year='٥٦٤هـ',legend=[('a','القاهرة والفسطاط'),('b','جيش الفرنج')],els={'cq':('castle',31.26,30.05,'a'),'lq':('label',31.26,29.6,'الفسطاط','plain'),'as':('castle',34.57,31.67,'b'),'la':('label',34.75,32.15,'عسقلان','plain'),'u1':('unit',34.3,31.4,'b','ci',12),'ar':('arrow',[(34.3,31.35),(33.4,31.0),(32.4,30.75),(31.6,30.3)],'b')},
 acts=[(0.0,'show','cq'),(0.0,'show','lq'),(0.0,'show','as'),(0.0,'show','la'),(0.0,'show','u1'),('@زحف','show','ar'),('@زحف','move','u1',32.3,30.72)])
CL=[k for k,s in S.items() if s['zoom']==13]
t=open('ref/tactics.py').read();i=t.index('SCENES = {');j=t.index('\n}\n',i)+3
t=t[:i]+'SCENES = {\n'+''.join(f'    "{k}": {v!r},\n' for k,v in S.items())+'}\n'+t[j:]
t=re.sub(r'name in \([^)]*\) else "Imagery',f'name in {tuple(CL)!r} else "Imagery',t)
open('tactics.py','w').write(t)
