"""Writes the SCENES dict of tactics.py for the Samarkand film."""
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

SQ=dict(center=(65.7,39.75),zoom=8.2,vcenter=(65.7,39.6),vzoom=8.0)
ZR=[(68.6,39.42),(66.4,40.45),(63.95,39.45)]
BK,SK=(64.42,39.77),(66.96,39.65)
def two(): return {'cb':('castle',*BK,'a'),'lb':('label',*BK,'بخارى','above'),'cs':('castle',*SK,'a'),'ls':('label',*SK,'سمرقند','above')}
e={'zr':('arrow',ZR,'b'),**two(),'lj':('label',63.55,38.75,'نهر جيحون','plain')}
S['wadi']=dict(SQ,title='الوادي الأخضر',year='مدينتان ونهرٌ واحد',legend=[('a','سمرقند وبخارى'),('b','النهر الصغير')],els=e,acts=[(0.0,'show','lj'),(0.0,'show','zr'),('@سمرقند،','show','cs'),('@سمرقند،','show','ls'),('@بخارى.','show','cb'),('@بخارى.','show','lb')])
e={**two(),'kh':('ring',66.72,39.95,30,'c'),'lk':('label',66.72,40.32,'خرتنك','plain'),'ar':('arrow',[(64.55,39.72),(65.5,39.2),(66.62,39.88)],'a')};e['ls']=('label',66.98,39.25,'سمرقند','plain')
S['khartank']=dict(SQ,title='آخر رحلةٍ للبخاري',year='٢٥٦هـ',legend=[('a','طريقه من بخارى'),('c','قرية خرتنك')],els=e,acts=[(0.0,'show','cb'),(0.0,'show','lb'),(0.0,'show','cs'),(0.0,'show','ls'),(0.05,'show','ar'),('@قريةٍ','show','kh'),('@خرتنك.','show','lk')])
e={**two(),'u1':('unit',64.75,39.45,'b','ci',12),'ar':('arrow',[(64.8,39.5),(65.7,39.05),(66.75,39.5)],'b')}
S['zahf']=dict(SQ,title='من بخارى إلى سمرقند',year='٦١٧هـ',legend=[('a','المدينتان'),('b','جيش جنكيز خان')],els=e,acts=[(0.0,'show',k) for k in('cb','lb','cs','ls','u1')]+[(0.08,'show','ar'),(0.12,'move','u1',66.6,39.42)])
# water through the city
e={'rv':('zone',[ll(-470,-250),ll(470,-300),ll(470,-240),ll(-470,-190)],'b'),'lr':lab('النهر',-380,-150),'wl':('walls',rect(-300,-110,300,270),'a'),'m0':('arrow',[ll(0,-215),ll(4,-110),ll(0,20)],'b'),'lm':lab('مجرى الرصاص',150,-150)}
a=[(0.0,'show',k) for k in('rv','lr','wl','m0','lm')]
B=[((0,20),(-120,60),(-215,-40)),((0,20),(120,60),(215,-40)),((0,20),(-90,120),(-215,190)),((0,20),(90,120),(215,190)),((0,20),(6,120),(0,215))]
for i,b in enumerate(B): e[f'b{i}']=('arrow',[ll(*p) for p in b],'b');a.append(('@يتفرّق','show',f'b{i}'))
for i,(x,y) in enumerate([(-245,-75),(245,-75),(-150,110),(150,110),(-245,235),(245,235),(-85,225),(85,225),(-85,-65),(85,-65)]): e[f'g{i}']=('zone',box(x,y,24),'c');a.append(('@سككها.','show',f'g{i}'))
S['qanat']=dict(clay,title='ماءٌ في كل سكّة',year='سمرقند',legend=[('b','الماء'),('c','البساتين')],els=e,acts=a)
# the siege of Bukhara
e={'wl':('walls',rect(-270,-230,270,250),'a'),'ck':('walls',rect(-90,-150,90,10),'a'),'cc':('castle',*ll(0,-60),'a'),'lc':lab('القلعة',0,-10),'mo':('ring',*ll(0,-70),135,'b'),'lb':lab('بخارى',0,-195)}
a=[(0.0,'show',k) for k in('wl','lb','ck','cc','lc')]
for i,(x,y,p,q) in enumerate([(-460,-170,-345,-120),(-460,130,-345,110),(460,-170,345,-120),(460,130,345,110)]): e[f'u{i}']=('unit',*ll(x,y),'b','ci',9);a+=[(0.0,'show',f'u{i}'),('@حاصرها','move',f'u{i}',*ll(p,q))]
a+=[('@ودخل.','move','u1',*ll(-190,110)),('@ودخل.','move','u3',*ll(190,110)),('@وامتنعت','show','mo')]
S['hisar']=dict(clay,title='حصار بخارى',year='٦١٦هـ',legend=[('a','أهل بخارى والقلعة'),('b','جيش جنكيز خان')],els=e,acts=a)
CL=[k for k,s in S.items() if s['zoom']==13]
t=open('ref/tactics.py').read();i=t.index('SCENES = {');j=t.index('\n}\n',i)+3
t=t[:i]+'SCENES = {\n'+''.join(f'    "{k}": {v!r},\n' for k,v in S.items())+'}\n'+t[j:]
t=re.sub(r'name in \([^)]*\) else "Imagery',f'name in {tuple(CL)!r} else "Imagery',t)
open('tactics.py','w').write(t)
