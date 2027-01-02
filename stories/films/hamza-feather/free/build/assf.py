import sys; sys.path.insert(1,"../hamza")
from tl import V,X,start,DUR
import os
c=os.getcwd(); os.chdir("../hamza")
from caps import C,times
TM={k:times(k) for k in ("01","02","03","05","06","07","08","09","12","13","14","15","16","19","22","24")}; os.chdir(c)
t,T=start(); end=lambda i:t[i]+DUR[i]
f=lambda x:(lambda c:f"{c//360000}:{c//6000%60:02d}:{c//100%60:02d}.{c%100:02d}")(int(round(max(x,0)*100)))
H=open("../hamza/film.ass",encoding="utf-8-sig").read().split("[Events]")[0]+"[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
L=[]; d=lambda a,b,s,x:L.append(f"Dialogue: 1,{f(a)},{f(b)},{s},,0,0,0,,{x}"); ar=lambda s:"\u202b"+s+"\u202c"
def cap(a,b,x,y,col="",fd=120):
    fs=r"\fs%d"%min(112,int(112*44/max(len(x),44))); d(a,b,"AR",r"{\pos(960,985)\fad(%d,%d)%s%s}"%(fd,fd,fs,col)+ar(x)); d(a,b,"EN",r"{\pos(960,1034)\fad(%d,%d)}"%(fd,fd)+y)
for s,o,k,a,b,P in V:
    B=t[s]+o
    if P:
        for (x,y,p,q) in P: cap(B+x-.05,B+y+.1,p,q)
    else:
        ts,_=TM[k]
        for j,((x,y),(p,q)) in enumerate(zip(ts,C[k])): cap(B+x-.05,B+(ts[j+1][0]-.04 if j+1<len(ts) else y+.3),p,q)
for s,a,b,x,y in X: cap(t[s]+a,t[s]+b,x,y,r"\1c&HA8DCFA&",350)
pos=lambda x,y,a=600,b=600:r"{\pos(%d,%d)\fad(%d,%d)}"%(x,y,a,b)
a,b=t["tt"],end("tt"); d(a+.9,b-.5,"BIG",pos(560,240,900)+ar("صاحب الريشة")); d(a+1.8,b-.5,"SUB",pos(560,390,900)+ar("يوم بدر، بعيني أمية بن خلف")); d(a+1.8,b-.5,"SUBE",pos(560,465,900)+"THE MAN WITH THE FEATHER, IN FIRST PERSON")
a,b=t["ha"],end("ha"); d(a+.7,b-.6,"BIG",r"{\pos(960,420)\fs170\fad(900,700)}"+ar("«إنهم قاتلوك»")); d(a+.9,b-.6,"SUBE",r"{\pos(960,575)\fs38\fad(900,700)}"+"\u201cThey will kill you\u201d"); d(a+1.4,b-.6,"SUB",pos(960,690,900,700)+ar("من قول النبي ﷺ، كما أخبر سعد بن معاذ أمية")); d(a+1.4,b-.6,"SRC",pos(960,780,900,700)+ar("صحيح البخاري 3950"))
a=t["l2"]; d(a+.6,a+9.2,"BIG",r"{\fnAmiri\pos(960,380)\fs190\fad(1000,800)}"+ar("﴿وَلَقَدْ نَصَرَكُمُ اللَّهُ بِبَدْرٍ وَأَنتُمْ أَذِلَّةٌ﴾")); d(a+1.4,a+9.2,"SUB",pos(960,520,900,800)+ar("آل عمران 123")); d(a+1.4,a+9.2,"SUBE",pos(960,600,900,800)+"God gave you victory at Badr when you were weak  (Quran 3:123)")
L.append(f"Dialogue: 0,{f(a+9.3)},{f(T)},SRC,,0,0,0,,"+r"{\an7\pos(0,0)\bord0\shad0\1c&H0A0806&\1a&H38&\fad(900,0)\p1}m 0 0 l 1920 0 1920 1080 0 1080{\p0}")
for (s,x),y in zip([("SUB","المصادر"),("SRC","خبر سعد وأمية وأبي جهل وأم صفوان والبعير: صحيح البخاري 3950"),("SRC","عدد الجيشين: صحيح البخاري عن البراء، وصحيح مسلم 1763"),("SRC","الأسود والمبارزة والأسر والأدراع وسؤال الريشة وصخرة الرمضاء:"),("SRC","رواية ابن إسحاق، في سيرة ابن هشام والبداية والنهاية"),("SRC","مقتل أمية: أصله في صحيح البخاري"),("SUB","المشاهد ومشاعر أمية في الطريق تصوّر فني"),("SUB","ولم يُصوَّر أيّ صحابي")],(150,260,340,420,490,570,710,800)): d(a+10.1,a+21.6,s,pos(960,y,800,800)+ar(x))
open("free.ass","w",encoding="utf-8-sig").write(H+"\n".join(L)+"\n"); print(len(L))
