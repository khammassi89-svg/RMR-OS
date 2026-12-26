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
# six pieces of meat around the round city, one stays fresh
e={'cw':('zone',line([(290*math.cos(k/48*2*math.pi),190*math.sin(k/48*2*math.pi)) for k in range(49)],12),'n')};a=[(0.0,'show','cw')]
for i in range(6):
    x,y=215*math.cos((i+.5)/6*2*math.pi),125*math.sin((i+.5)/6*2*math.pi);e[f'mt{i}']=('zone',circ(x,y,27),'c');a.append((f'@تُعلّق+{round(.22*i,2)}','show',f'mt{i}'))
    if i!=1:e[f'md{i}']=('zone',circ(x,y,29),'b');a.append((f'@أيّها+{round(.15*i,2)}','show',f'md{i}'))
x,y=215*math.cos(1.5/6*2*math.pi),125*math.sin(1.5/6*2*math.pi);e['mg']=('zone',circ(x,y,38),'a');a.append(('@وهناك','show','mg'))
e['ml']=lab('موضع البيمارستان',x,y+62);a.append(('@أشار','show','ml'))
S['lahm']=dict(clay,title='أيّ النواحي أنقى هواءً؟',year='قصةٌ مروية لا تثبت',legend=[('b','فسد سريعًا'),('a','أبطأ فسادًا')],els=e,acts=a)
# three rows of students before the teacher, the question moves inward
e={'tr':('zone',circ(370,0,52),'n'),'lt':lab('الرازي',370,-85)};a=[(0.0,'show','tr'),(0.0,'show','lt')]
R=[(180,'@تلاميذه','الصفّ الأول'),(-10,'@تلاميذهم','الصفّ الثاني'),(-200,'@آخرون','الصفّ الثالث')]
for r,(x,c,t) in enumerate(R):
    for i in range(5):
        q=f'st{r}{i}';e[q]=('zone',circ(x,-140+70*i,24),'n');a.append((f'{c}+{round(.08*i,2)}','show',q))
e['pt']=('zone',circ(-390,0,40),'b');e['lp']=lab('المريض',-390,-72);a+=[('@المريض','show','pt'),('@المريض','show','lp')]
for r,c in ((2,'@يلقاه'),(1,'@غيرهم')):
    for i in range(5):
        q=f'lg{r}{i}';e[q]=('zone',circ(R[r][0],-140+70*i,27),'c');a.append((f'{c}+{round(.08*i,2)}','show',q))
for i in range(5):
    q=f'lg0{i}';e[q]=('zone',circ(R[0][0],-140+70*i,27),'c');a.append((f'@غيرهم+{round(.7+.08*i,2)}','show',q))
e['tg']=('zone',circ(370,0,58),'a');a.append(('@تكلّم','show','tg'))
S['sufuf']=dict(clay,title='مجلس الرازي في الريّ',year='كما وصفه شيخٌ رآه',legend=[('b','المريض'),('c','التلاميذ'),('a','الرازي')],els=e,acts=a)
# two groups of patients, one treated and one left
e={};a=[]
for g,(cx,s,c) in enumerate(((235,'a','@جماعةً'),(-235,'b','@جماعةً#2'))):
    for i in range(12):
        x,y=cx-112+75*(i%4),-85+75*(i//4);q=f'gp{g}{i}';e[q]=('zone',circ(x,y,26),s);a.append((f'{c}+{round(.05*i,2)}','show',q))
    e[f'lgp{g}']=lab(('فصدهم','تركهم بلا فصد')[g],cx,-155);a.append((c,'show',f'lgp{g}'))
e['mid']=('zone',rect(-5,-150,5,130),'n');a.append(('@ليصل','show','mid'))
S['jama']=dict(clay,title='مقارنةٌ مقصودة',year='من كتاب الحاوي',legend=[('a','جماعة الفصد'),('b','جماعةٌ تُركت عمدًا')],els=e,acts=a)
CL=list(S)
t=open('ref/tactics.py').read();i=t.index('SCENES = {');j=t.index('\n}\n',i)+3
t=t[:i]+'SCENES = {\n'+''.join(f'    "{k}": {v!r},\n' for k,v in S.items())+'}\n'+t[j:]
t=re.sub(r'name in \([^)]*\) else "Imagery',f'name in {tuple(CL)!r} else "Imagery',t)
open('tactics.py','w').write(t)
