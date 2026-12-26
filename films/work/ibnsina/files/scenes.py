"""Writes the SCENES dict of tactics.py for the Ibn Sina film."""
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
# the Samanid library: one science to a room, then the fire
e={};a=[];n=0
for r in range(2):
    for c in range(3):
        x=-300+c*300;y=-105+r*220;k=f'rm{r*3+c}';e[k]=('zone',rect(x-125,y-85,x+125,y+85),'n');a.append((0.0,'show',k))
        for m in range(8):
            q=f'bx{n}';n+=1;e[q]=('zone',box(x-75+(m%4)*50,y-10+(m//4)*45,17),'a');a.append((round(.03+.008*n,3),'show',q))
for k,(tx,x,y,cue) in enumerate((('العربية والشعر',300,-165,'@بيتٌ'),('الفقه',0,-165,'@وبيتٌ'),('الطب',-300,-165,'@ولكل'))):
    e[f'lx{k}']=lab(tx,x,y);a.append((cue,'show',f'lx{k}'))
S['khizana']=dict(clay,title='دار كتب السلطان',year='بخارى',legend=[('n','بيوت الدار'),('a','صناديق الكتب')],els=e,acts=a)
# soldiers close on the vizier's house
e={'dr':('walls',[ll(*p) for p in ((-110,-95),(110,-95),(110,95),(-110,95))],'a'),'ld':lab('دار الوزير',0,-150)};a=[(0.0,'show','dr'),(0.0,'show','ld')]
for i in range(8):
    t0=i/8*2*math.pi+.39;q=f'so{i}';e[q]=('unit',*ll(440*math.cos(t0),215*math.sin(t0)+10),'b','ci',6)
    a+=[(0.0,'show',q),(round(.10+.02*i,2),'move',q,*ll(205*math.cos(t0),150*math.sin(t0)+10))]
S['kabs']=dict(clay,title='الجند يحاصرون الدار',year='همذان',legend=[('a','دار ابن سينا'),('b','الجند')],els=e,acts=a)
# the seven conditions
e={};a=[]
for i in range(7):
    x=420-i*140;e[f'cn{i}']=('zone',box(x,0,48),'n');a.append((round(.02+.03*i,2),'show',f'cn{i}'));e[f'nm{i}']=lab('١٢٣٤٥٦٧'[i],x,-85);a.append((round(.02+.03*i,2),'show',f'nm{i}'))
for k,(i,tx,cue) in enumerate(((1,'علّةٌ واحدة','@مفردة'),(3,'التدرّج','@يُتدرّج'),(4,'زمن الأثر','@الزمان'),(6,'بدن الإنسان','@والسابع'))):
    e[f'lc{k}']=lab(tx,420-i*140,95 if k%2 else 150);a+=[(cue,'show',f'lc{k}'),(cue,'side',f'cn{i}','a')]
S['shurut']=dict(clay,title='سبعة شروط للتجربة',year='القانون · الكتاب الثاني',legend=[('n','شروط ابن سينا')],els=e,acts=a)
# the pulse and the names
e={};a=[];xs=[-450]
pulse=lambda x,h:[(x,40),(x+45,40),(x+62,40-h),(x+82,40+h*.6),(x+98,40),(x+150,40)]
for i in range(6):
    big=i==4;x=-450+i*150;e[f'pl{i}']=('zone',line(pulse(x,150 if big else 40),7),'b' if big else 'n')
    a.append((round(.06+.1*i,2) if i<4 else ('@اضطرب' if i==4 else '@اضطرب+1.2'),'show',f'pl{i}'))
    if i<5:e[f'ln{i}']=lab('هذا الاسم' if big else 'اسم',x+72,-165 if big else -50);a.append((round(.04+.1*i,2) if i<4 else '@اضطرب','show',f'ln{i}'))
S['nabd']=dict(clay,title='الإصبع على النبض',year='القانون · الكتاب الثالث',legend=[('n','نبضٌ هادئ'),('b','نبضٌ مضطرب')],els=e,acts=a)
# fifty leaves a day
e={};a=[]
for i in range(50):
    x=-405+(i%10)*90;y=-190+(i//10)*92;e[f'lf{i}']=('zone',rect(x-26,y-34,x+26,y+34),'a');a.append((round(.05+.012*i,3),'show',f'lf{i}'))
S['awraq']=dict(clay,title='من حفظه، بلا كتاب',year='كل يوم',legend=[('a','خمسون ورقة')],els=e,acts=a)
CL=list(S)
t=open('ref/tactics.py').read();i=t.index('SCENES = {');j=t.index('\n}\n',i)+3
t=t[:i]+'SCENES = {\n'+''.join(f'    "{k}": {v!r},\n' for k,v in S.items())+'}\n'+t[j:]
t=re.sub(r'name in \([^)]*\) else "Imagery',f'name in {tuple(CL)!r} else "Imagery',t)
open('tactics.py','w').write(t)
