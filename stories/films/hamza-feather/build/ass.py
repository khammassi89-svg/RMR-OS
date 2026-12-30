from edl import *; from seg import start; from caps import C,times
from mix_end import end
t,T=start()
def f(x): x=max(x,0); c=int(round(x*100)); return f"{c//360000}:{c//6000%60:02d}:{c//100%60:02d}.{c%100:02d}"
H="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: AR,Amiri,112,&H00FFFFFF,&H00FFFFFF,&H00101010,&H78000000,-1,0,0,0,100,100,0,0,1,2.6,2,2,140,140,118,1
Style: EN,Inter Medium,38,&H0048D2F6,&H0048D2F6,&H00101010,&H78000000,0,0,0,0,100,100,0,0,1,2.2,1,2,140,140,66,1
Style: BIG,Aref Ruqaa,190,&H00D6ECF7,&H00FFFFFF,&H00101820,&H64000000,-1,0,0,0,100,100,0,0,1,1.5,4,5,0,0,0,1
Style: SUB,Amiri,96,&H0092C4E0,&H00FFFFFF,&H00101010,&H64000000,0,0,0,0,100,100,0,0,1,1.5,2,5,0,0,0,1
Style: SUBE,Inter Medium,32,&H00B8C4CC,&H00FFFFFF,&H00101010,&H64000000,0,0,0,0,100,100,1,0,1,1,1,5,0,0,0,1
Style: SRC,Amiri,80,&H00E6E6E6,&H00FFFFFF,&H00101010,&H64000000,0,0,0,0,100,100,0,0,1,1,1,5,0,0,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
L=[]
def d(a,b,st,tx): L.append(f"Dialogue: 1,{f(a)},{f(b)},{st},,0,0,0,,{tx}")
RL="\u202b"; PE="\u202c"
def ar(s): return RL+s+PE
for k,(s,o) in V.items():
    b=t[s]+o; ts,D=times(k)
    for j,((x,y),(p,q)) in enumerate(zip(ts,C[k])):
        e=ts[j+1][0]-.04 if j+1<len(ts) else y+.35
        d(b+x-.05,b+e,"AR",r"{\pos(960,985)\fad(120,120)}"+ar(p)); d(b+x-.05,b+e,"EN",r"{\pos(960,1034)\fad(120,120)}"+q)
def pos(x,y,fa=600,fb=600): return r"{\pos(%d,%d)\fad(%d,%d)}"%(x,y,fa,fb)
a,b=t["tt"],end("tt")
d(a+.9,b-.5,"BIG",pos(560,240,900,600)+ar("صاحب الريشة")); d(a+1.8,b-.5,"SUB",pos(560,390,900,600)+ar("يوم بدر، بعيني خصمه")); d(a+1.8,b-.5,"SUBE",pos(560,465,900,600)+"THE MAN WITH THE FEATHER")
d(t["d1"]+.2,t["d1"]+3.4,"SUB",pos(1620,150)+ar("مكة، قبل بدر"))
d(t["n1"]+.4,t["n1"]+3.6,"SUB",pos(400,170)+ar("على طريق بدر"))
a,b=t["ha"],end("ha")
d(a+.7,b-.6,"BIG",r"{\pos(960,420)\fs170\fad(900,700)}"+ar("«إنهم قاتلوك»")); d(a+.9,b-.6,"SUBE",r"{\pos(960,575)\fs38\fad(900,700)}"+"\u201cThey will kill you\u201d")
d(a+1.4,b-.6,"SUB",pos(960,690,900,700)+ar("من قول النبي ﷺ، كما أخبر سعد بن معاذ أمية")); d(a+1.4,b-.6,"SRC",pos(960,780,900,700)+ar("صحيح البخاري 3950"))
a=t["l2"]
d(a+.6,a+9.2,"BIG",r"{\fnAmiri\pos(960,380)\fs190\fad(1000,800)}"+ar("﴿وَلَقَدْ نَصَرَكُمُ اللَّهُ بِبَدْرٍ وَأَنتُمْ أَذِلَّةٌ﴾")); d(a+1.4,a+9.2,"SUB",pos(960,520,900,800)+ar("آل عمران 123"))
d(a+1.4,a+9.2,"SUBE",pos(960,600,900,800)+"God gave you victory at Badr when you were weak  (Quran 3:123)")
x=a+10.1; y=a+18.9
L.append(f"Dialogue: 0,{f(a+9.3)},{f(T)},SRC,,0,0,0,,"+r"{\an7\pos(0,0)\bord0\shad0\1c&H0A0806&\1a&H38&\fad(900,0)\p1}m 0 0 l 1920 0 1920 1080 0 1080{\p0}")
S=[("SUB","المصادر"),("SRC","خبر سعد وأمية وأبي جهل والبعير: صحيح البخاري 3950"),("SRC","عدد الجيشين: صحيح البخاري عن البراء، وصحيح مسلم 1763"),("SRC","الأسود والمبارزة وسؤال الريشة: رواية ابن إسحاق، في سيرة ابن هشام والبداية والنهاية"),("SRC","مقتل أمية: أصله في صحيح البخاري"),("SUB","الوجوه والمشاهد تصوّر فني، ولم يُصوَّر أيّ صحابي")]
for (st,s),yy in zip(S,(210,320,400,480,560,700)): d(x,y,st,pos(960,yy,800,800)+ar(s))
open("film.ass","w",encoding="utf-8-sig").write(H+"\n".join(L)+"\n")
print(len(L),T)
