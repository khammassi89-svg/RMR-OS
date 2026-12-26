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
# thirty treatises, the last one lit
e={};a=[]
for i in range(30):
    x=-360+80*(i%10);y=-105+85*(i//10);q=f'bk{i}';e[q]=('zone',rect(x-27,y-33,x+27,y+33),'n');a.append((round(.01+.012*i,3),'show',q))
x,y=360,65;e['hl']=('zone',rect(x-36,y-43,x+36,y+43),'a');a.append(('@المقالة','show','hl'))
e['lh']=lab('العمل باليد',300,150);a.append(('@العمل','show','lh'))
S['kutub']=dict(clay,title='ثلاثون مقالة',year='التصريف لمن عجز عن التأليف',legend=[('n','مقالات الطب والدواء'),('a','المقالة الأخيرة')],els=e,acts=a)
# two kinds of surgery: a straight road and a broken one
e={'st':('zone',circ(420,10,40),'n'),'ls':lab('الجرّاح',420,-50)};a=[(0.0,'show','st'),(0.0,'show','ls')]
seg(e,a,'gd',372,-10,-330,-130,9,'a',.0,.13,'@تصحبه');e['ge']=('zone',circ(-390,-140,46),'a');e['gl']=lab('السلامة',-390,-205);a+=[('@السلامة','show','ge'),('@السلامة','show','gl')]
bp=[(372,30),(240,110),(120,60),(-10,150),(-140,95),(-330,160)]
for i in range(5):
    q=f'bd{i}';(x0,y0),(x1,y1)=bp[i],bp[i+1];f=.12;e[q]=('zone',ray(x0+(x1-x0)*f,y0+(y1-y0)*f,x1-(x1-x0)*f,y1-(y1-y0)*f),'b');a.append((f'@يكون+{round(.2*i,2)}','show',q))
e['be']=('zone',circ(-390,165,46),'b');e['bl']=lab('العطب',-290,205);a+=[('@العطب','show','be'),('@العطب','show','bl')]
S['qisman']=dict(clay,title='العمل باليد قسمان',year='مقدّمة المقالة الثلاثين',legend=[('a','تصحبه السلامة'),('b','يكون معه العطب')],els=e,acts=a)
# the drawn instruments, plain outlines, each on its word
e={};a=[]
def tool(k,cx,cy,parts,name,cue):
    for i,p in enumerate(parts):
        e[f'{k}{i}']=('zone',[ll(cx+x,cy+y) for x,y in ((1.2*u,1.2*v) for u,v in p)],'a' if i else 'n');a.append((cue,'show',f'{k}{i}'))
    e[f'l{k}']=lab(name,cx,cy+100);a.append((cue,'show',f'l{k}'))
B=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
O=lambda x,y,r:[(x+r*math.cos(k/18*math.pi),y+r*math.sin(k/18*math.pi)) for k in range(36)]
def bar(ps,w):
    L=[];R=[]
    for i,(x,y) in enumerate(ps):
        p,q=ps[max(0,i-1)],ps[min(len(ps)-1,i+1)];l=math.hypot(q[0]-p[0],q[1]-p[1]);nx,ny=-(q[1]-p[1])/l*w/2,(q[0]-p[0])/l*w/2;L.append((x+nx,y+ny));R.append((x-nx,y-ny))
    return L+R[::-1]
arcp=lambda x,y,r,d0,d1:[(x+r*math.cos(math.radians(d0+(d1-d0)*k/12)),y+r*math.sin(math.radians(d0+(d1-d0)*k/12))) for k in range(13)]
tool('ka',330,-125,[B(-30,-9,110,9),B(-85,-5,-30,5),O(-100,0,20)],'مكواة','@المكاوي')
tool('mb',0,-125,[B(-10,-9,110,9),[(-10,-13),(-10,13),(-60,15),(-115,-10),(-60,-15)]],'مشرط','@والمشارط')
tool('mn',-330,-125,[B(50,-10,115,10),[(50,-16),(-110,-16),(-110,4)]+[p for i in range(8) for p in ((-110+i*20+5,18),(-110+i*20+20,4))]],'منشار','@والمناشير')
tool('sn',330,95,[B(-10,-8,110,8),bar([(-10,0),(-60,0)]+[(x,y) for x,y in arcp(-70,-24,26,85,270)],9)],'صنّارة','@والصنانير')
tool('jf',0,95,[O(0,0,9),bar([(110,-32),(40,-16),(0,0),(-50,20),(-110,8)],11),bar([(110,32),(40,16),(0,0),(-50,-20),(-110,-8)],11)],'جفت','@والجفوت')
tool('as',-330,95,[O(-30,0,9),bar([(110,-26),(30,-14),(-30,0),(-62,24),(-100,26),(-108,8)],12),bar([(110,26),(30,14),(-30,0),(-62,-24),(-100,-26),(-108,-8)],12)],'كلّاب الأسنان','@الأسنان')
S['alat']=dict(clay,title='من نحو مئتي آلةٍ مرسومة',year='المقالة الثلاثون',legend=[('n','المقبض'),('a','موضع العمل')],els=e,acts=a)
# a thread inside the wound that melts away
e={'tu':('zone',rect(-440,-150,440,-14),'n'),'td':('zone',rect(-440,22,440,158),'n'),'lj':lab('الجرح',0,-175)};a=[(0.0,'show',q) for q in e]
for i in range(11):
    x=375-75*i;q=f'th{i}';e[q]=('zone',ray(x+16,-52,x-16,60,8),'a');a.append((round(.02+.03*i,3),'show',q));a.append((f'@ويذوب+{round(.15*i,2)}','fade',q,0))
e['cl']=('zone',rect(-440,-18,440,26),'n');a.append(('@مع+0.4','show','cl'))
S['khayt']=dict(clay,title='خيطٌ من مصران الحيوان',year='وصفه الزهراوي للجراح الباطنة',legend=[('a','الخيط'),('n','البدن')],els=e,acts=a)
CL=list(S)
t=open('ref/tactics.py').read();i=t.index('SCENES = {');j=t.index('\n}\n',i)+3
t=t[:i]+'SCENES = {\n'+''.join(f'    "{k}": {v!r},\n' for k,v in S.items())+'}\n'+t[j:]
t=re.sub(r'name in \([^)]*\) else "Imagery',f'name in {tuple(CL)!r} else "Imagery',t)
open('tactics.py','w').write(t)
