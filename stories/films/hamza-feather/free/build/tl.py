# timeline: (id, kind, source, seconds, params)
# kinds: pov = pov2.py on a free image, par = parallax.py on a film 1 painting, blk = black card
def w(cx,cy,rx,ry,ax=0,ay=0,f=.3,ph=0,k=""): return dict(c=(cx,cy),r=(rx,ry),a=(ax,ay),f=f,ph=ph,k=k)
def g(cx,cy,r,a): return dict(c=(cx,cy),r=r,a=a)
FEATH=[[.45,.95],[.45,.55],[.6,.15],[.86,.1],[.84,.4],[.6,.85]]
L0={"poly":[[0,.6],[1,.6],[1,1],[0,1]],"haze":45,"flicker":.05}
T=[
("t0","blk",0,1.5,{}),
("a1","par","s01",10.2,dict(layers=[{"poly":FEATH,"depth":.8}],center=[.62,.5],zoom=[.02,.2],pan=[-50,60],dust=260,light=L0)),
("a2","pov","q4",7.6,dict(layer=1,z=(1.05,1.12),rise=60,lidin=1.2,bright=1.35)),
("tt","par","s01",6.4,dict(crop=[0,0,.86],center=[.7,.5],zoom=[.1,.7],dust=260,light=L0,fo=.8)),
("b1","par","s03",7.8,dict(depth="radial",center=[.42,.55],zoom=[.03,.32],dust=120,light={"poly":[[.3,.5],[1,.35],[1,1],[.3,1]],"haze":18},fi=.8)),
("b2","pov","p1",16.5,dict(layer=1,walk=1.5,z=(1.04,1.5),c=(.49,.36),lidin=1.2,blink=(6.1,12.4),dust=.12)),
("b3","pov","p3",11.5,dict(z=(1.04,1.28),c=(.47,.25),w=[w(.59,.25,.10,.07,5,3,2.4),w(.47,.17,.07,.12,3,4,1.9,.4),w(.44,.5,.09,.25,4,0,.6)],dust=.22,blink=(5.6,))),
("b4","pov","p2",9.5,dict(layer=1,rise=150,z=(1.05,1.14),c=(.5,.3),dust=.1,w=[w(.95,.5,.08,.5,12,0,.35)])),
("b5","par","s03",10.6,dict(crop=[.12,.05,.55],center=[.6,.5],zoom=[.8,.2],pan=[-40,40],dust=90,fo=.5)),
("ha","blk",0,7.0,{}),
("m1","pov","p1",4.2,dict(layer=1,z=(1.5,1.36),c=(.49,.36),dizzy=1,dust=.1,lidin=.9)),
("m2","pov","p1",11.6,dict(layer=1,walk=1.05,z=(1.3,2.15),c=(.49,.36),dizzy=.7,blink=(4.9,8.8),dark=.35,dust=.1,fo=.5)),
("c1","pov","p4",7.5,dict(z=(1.03,1.34),c=(.52,.45),w=[w(.52,.62,.12,.4,0,-9,.35)],g=[g(.095,.47,.17,.25)],lidin=.6,bright=1.55)),
("c2","pov","p5",13.5,dict(layer=1,z=(1.05,1.22),c=(.5,.42),g=[g(.5,.43,.55,.16)],w=[w(.5,.40,.03,.07,5,0,1,0,"fire"),w(.5,.15,.05,.2,9,0,1,0,"fire"),w(.5,.35,.24,.5,5,0,.3)],blink=(4.6,9.7),bright=1.45)),
("c3","pov","p6",9.5,dict(w=[w(.52,.82,.3,.2,4,11,.24)],z=(1.04,1.12),c=(.57,.15),g=[g(.99,.55,.2,.3)],blink=(2.6,3.2,6.3),bright=1.5,dust=.05,lidout=1.4)),
("d1","par","s06",5.2,dict(depth="ground",horizon=.45,center=[.48,.55],zoom=[.03,.2],layers=[{"poly":[[0,.6],[.25,.6],[.27,1],[0,1]],"depth":1},{"poly":[[.73,.5],[1,.45],[1,1],[.7,1]],"depth":1}],dust=200,fi=.5)),
("d2","par","s06",4.2,dict(crop=[0,.36,.45],center=[.4,.5],pan=[-90,90],zoom=[.3,.6],dust=160)),
("d3","par","s06",5.4,dict(crop=[.28,.24,.46],center=[.45,.35],zoom=[.2,1.0],dust=160)),
("d4","pov","p7",13.0,dict(z=(1.04,1.2),c=(.38,.28),mouth="08",mo=1.6,w=[w(.35,.2,.16,.35,6,3,.28),w(.88,.72,.13,.16,0,5,.45)],blink=(.9,),dust=.03,lidin=.5)),
("d5","pov","p8",11.0,dict(z=(1.03,1.13),c=(.6,.3),w=[w(.72,.22,.16,.22,7,9,.33),w(.22,.48,.12,.16,5,8,.4,1),w(.87,.56,.13,.15,-15,5,.5,2)],blink=(5.8,),dust=.16)),
("e0","pov","p9",12.5,dict(z=(1.05,1.16),c=(.5,.72),g=[g(.705,.57,.4,.2)],w=[w(.702,.54,.02,.05,4,0,1,0,"fire"),w(.42,.8,.1,.14,-7,4,.7),w(.52,.8,.1,.14,7,4,.7)],blink=(4.7,),bright=1.5,fo=.6)),
("e1","pov","p10",8.6,dict(z=(1.03,1.13),c=(.7,.24),walk=1.9,w=[w(.84,.55,.13,.26,7,10,.53),w(.17,.5,.14,.16,4,3,.53)],dust=.1,lidin=.6,blink=(5.2,))),
("e2","pov","q1",12.0,dict(layer=1,walk=1.9,z=(1.07,1.2),c=(.4,.47),blink=(6.0,),dust=.16)),
("e3","pov","p11",11.0,dict(z=(1.03,1.12),c=(.58,.3),w=[w(.57,.17,.1,.18,5,7,.3),w(.4,.68,.09,.15,-8,2,.55),w(.58,.68,.09,.15,8,2,.55)],blink=(3.4,8.9),bright=1.3)),
("e4","pov","p12",11.5,dict(z=(1.03,1.13),c=(.5,.45),g=[g(.51,.8,.55,.2),g(.89,.6,.12,.3)],w=[w(.51,.77,.05,.11,8,0,1,0,"fire"),w(.5,.25,.06,.25,12,0,1,0,"fire"),w(.45,.62,.06,.16,-3,5,.4),w(.56,.62,.06,.16,3,5,.4)],embers=1,blink=(5.2,),bright=1.5,lidout=1.2)),
("f1","par","s10",5.0,dict(center=[.5,.35],zoom=[.05,1.6],dust=200,light={"poly":[[0,0],[1,0],[1,.35],[0,.35]],"haze":45},fi=.7)),
("f2","par","s10",3.8,dict(crop=[.05,0,.6],center=[.5,.3],pan=[-140,140],zoom=[.4,.6],dust=200,light={"poly":[[0,0],[1,0],[1,.6],[0,.6]],"haze":55})),
("f3","pov","p13",15.0,dict(flat=1,z=(1.03,1.24),c=(.5,.25),w=[w(.3,.4,.1,.3,7,3,.21),w(.72,.4,.1,.3,-7,3,.26,1),w(.9,.75,.1,.25,3,6,.4)],dust=.2,blink=(4.5,11.0),bright=1.3)),
("g1","par","s13b",19.6,dict(depth="ground",horizon=.4,center=[.5,.55],zoom=[.03,.5],dust=150)),
("g2","par","s13",4.6,dict(crop=[.22,.35,.5],center=[.5,.6],zoom=[.2,1.1],dust=120,light={"poly":[[.3,.4],[.7,.4],[.7,.9],[.3,.9]],"haze":10,"flicker":.16})),
("g3","par","s13",5.2,dict(crop=[.08,.5,.45],center=[.4,.6],zoom=[.2,.9],pan=[-40,30],dust=150,fo=.7)),
("h1","pov","p14",8.0,dict(z=(1.14,1.03),c=(.48,.3),w=[w(.315,.45,.06,.3,3,6,.85),w(.49,.45,.05,.3,3,6,.85,1.6),w(.65,.5,.05,.28,3,6,.85,.8),w(.1,.8,.09,.18,4,5,.4)],dust=.16,lidin=.5)),
("h2","par","s14",1.9,dict(crop=[.31,.16,.38],center=[.5,.35],zoom=[.2,.8],dust=120)),
("h3","par","s14",1.9,dict(crop=[.12,.08,.38],center=[.45,.35],zoom=[.8,.2],dust=120)),
("h4","par","s14",1.9,dict(crop=[.5,.16,.38],center=[.48,.3],zoom=[.2,.8],dust=120)),
("h5","par","s01",9.9,dict(crop=[0,.3,.46],center=[.6,.4],zoom=[.2,1.0],pan=[-120,60],dust=320,light={"poly":[[0,.2],[1,.2],[1,1],[0,1]],"haze":55,"flicker":.1})),
("h6","pov","p13",8.6,dict(flat=1,z=(1.3,1.5),c=(.5,.22),shake=.25,w=[w(.3,.4,.1,.3,9,3,.3),w(.72,.4,.1,.3,-9,3,.34,1),w(.9,.75,.1,.25,3,9,.6)],dust=.34,blink=(6.9,),fo=.4)),
("i1","pov","q2",9.0,dict(sp="q2")),
("i2","par","s10",6.4,dict(crop=[.05,0,.6],center=[.5,.3],pan=[140,-140],zoom=[.9,.3],dust=420,light={"poly":[[0,0],[1,0],[1,.9],[0,.9]],"haze":95})),
("i3","pov","p15",8.0,dict(z=(1.03,1.3),c=(.5,.3),shake=1,w=[w(.52,.55,.09,.4,10,12,1.6),w(.17,.5,.1,.35,-12,5,1.1),w(.8,.5,.1,.35,12,5,1.2,1),w(.27,.65,.09,.25,5,8,.8)],dust=.42,bright=1.15)),
("i4","pov","q3",10.0,dict(sp="q3")),
("j1","pov","p16",10.5,dict(z=(1.16,1.05),c=(.5,.35),w=[w(.34,.75,.12,.17,2,6,.55),w(.65,.75,.12,.17,2,6,.55)],lidin=1.8,blink=(2.4,6.8),dust=.3,clear=1)),
("j2","pov","p17",9.0,dict(z=(1.03,1.13),c=(.42,.45),w=[w(.35,.5,.25,.3,5,8,.42),w(.5,.5,.2,.3,2,2,3.1)],blink=(4.6,),dust=.16)),
("j3","pov","p18",15.5,dict(layer=1,z=(1.05,1.2),c=(.53,.3),rise=70,blink=(5.0,10.4),dust=.2,bright=1.3)),
("k1","pov","q4",11.6,dict(layer=1,z=(1.05,1.2),blink=(3.6,),bright=1.35,lidin=.7)),
("k2","par","s20",9.7,dict(crop=[.58,.55,.42],center=[.6,.6],zoom=[.1,.8],dust=120)),
("k3","pov","q4",11.0,dict(layer=1,z=(1.24,1.34),blink=(1.0,8.2),bright=1.35,w=[w(.5,.5,.2,.3,2,1,3.3)])),
("k4","pov","p19",21.5,dict(z=(1.02,1.34),c=(.51,.5),heat=1,dust=.14,lidin=.8)),
("k5","pov","q4",6.0,dict(layer=1,z=(1.1,1.2),bright=1.2,lidout=2.6,shake=.15)),
("z0","blk",0,2.2,{}),
("l1","par","s20",11.4,dict(depth="ground",horizon=.45,center=[.5,.45],zoom=[.15,.02],dust=90,fi=.8)),
("l2","par","s20",23.0,dict(crop=[0,0,.9],center=[.5,.3],zoom=[.02,.4],dust=70,fo=1.5)),
]
# voice: (segment, offset, file, from, to, [(from, to, arabic, english)])
V=[
("a1",1.2,"01",0,None,None),("a2",.9,"02",0,None,None),("b1",.5,"03",0,None,None),
("b2",8.3,"04",0,6.9,[(0,4.95,"كان أمية بن خلف صديقًا لسعد بن معاذ","Umayya ibn Khalaf was a friend of Sa'd ibn Mu'adh"),(5.1,6.8,"من أهل المدينة","of the people of Medina")]),
("b5",.8,"04",7.15,None,[(0,2.95,"وفي مكة، قال له سعد إنه سمع","In Mecca, Sa'd told him he had heard"),(2.97,7.9,"من رسول الله ﷺ","from the Messenger of God ﷺ"),(8.1,9.7,"خبرًا يخصّه","news that concerned him")]),
("m1",1.6,"05",0,None,None),("m2",.3,"06",0,None,None),("d1",1.0,"07",0,None,None),("d4",1.6,"08",0,None,None),
("d5",.6,"09",0,None,None),
("e0",3.9,"10",0,8.3,[(0,3.5,"ذكّرته زوجته بما قاله سعد","His wife reminded him of what Sa'd had said"),(3.6,8.2,"فقال إنه لن يسير معهم إلا قريبًا","He said he would go with them only a short way")]),
("e1",1.2,"11",0,2.0,[(0,1.9,"أراد أن يعود","He wanted to turn back")]),
("e2",.8,"11",2.2,None,[(0,4.2,"لكن الطريق كان يأخذه","but the road kept taking him"),(4.6,10.4,"منزلًا بعد منزل، إلى بدر","stop after stop, to Badr")]),
("e3",1.0,"10",8.4,None,[(0,5.3,"وفي كل منزلٍ ينزله، كان يعقل بعيره","At every stop, he kept his camel tied close")]),
("f1",.9,"12",0,None,None),("f3",1.0,"13",0,None,None),("g1",.6,"14",0,None,None),("g1",10.8,"15",0,None,None),("g2",.4,"16",0,None,None),
("h1",.9,"17",0,7.0,[(0,3.6,"تقدّم ثلاثة من سادات قريش","Three lords of Quraysh came forward"),(3.8,6.9,"وطلبوا المبارزة","and called for a duel")]),
("h2",.1,"17",7.25,11.2,[(0,3.9,"عتبة، وأخوه شيبة، وابنه الوليد","Utba, his brother Shayba, and his son al-Walid")]),
("h5",.3,"17",11.5,None,[(0,5.6,"فخرج إليهم حمزة وعلي وعبيدة بن الحارث","Out to them went Hamza, Ali and Ubayda ibn al-Harith")]),
("h5",6.7,"18",0,3.0,[(0,2.8,"وقف شيبة أمام حمزة","Shayba stood before Hamza")]),
("h6",.5,"18",3.2,None,[(.1,4.1,"وكلمة ابن إسحاق في وصف ما حدث قصيرة","Ibn Ishaq's words for what happened are short"),(4.7,6.4,"لم يُمهله","He gave him no respite")]),
("i1",.5,"19",0,None,None),
("i2",.4,"20",0,5.0,[(0,4.8,"من فوق، ترى صفوف قريش تنفتح","From above, you see the ranks of Quraysh open")]),
("i3",.2,"20",5.3,None,[(0,5.95,"ومن داخلها، لا يرى الجنود إلا غبارًا، وسيفًا","From within, the soldiers see only dust, and a sword"),(6.15,12.1,"وعلامةً واحدة لا ينسونها: ريشة نعامة","and one mark they will not forget: an ostrich feather")]),
("k1",.6,"21",0,9.0,[(0,2.1,"انهزمت قريش","Quraysh was defeated"),(2.3,9.1,"ووقع أمية في الأسر عند عبد الرحمن بن عوف","Umayya was captured by Abd al-Rahman ibn Awf")]),
("k2",.3,"21",9.2,11.3,[(0,2.0,"وهناك سأل سؤاله","There he asked his question")]),
("k2",2.9,"02",0,None,None),
("k3",.5,"21",11.55,None,[(0,6.3,"فقال له: ذاك حمزة بن عبد المطلب","He was told: That is Hamza ibn Abd al-Muttalib")]),
("k3",7.0,"22",0,None,None),
("k4",13.6,"23",0,6.6,[(0,1.95,"ثم رآه بلال","Then Bilal saw him"),(2.1,6.3,"الذي كان أمية يعذّبه في رمضاء مكة","whom Umayya used to torture on the burning sand of Mecca")]),
("k5",.8,"23",6.95,None,[(0,3.5,"فلم ينجُ أمية ذلك اليوم","Umayya did not survive that day")]),
("l1",.9,"24",0,None,None),
]
# silent on-screen text in second person
X=[
("b2",1.2,4.1,"هاتان عيناك الآن","These are your eyes now"),("b2",4.4,7.9,"أنت أمية بن خلف، من سادات مكة","You are Umayya ibn Khalaf, a lord of Mecca"),
("b3",.5,3.6,"قرب نصف النهار، لقيكما أبو جهل","Near midday, Abu Jahl met the two of you"),("b3",3.9,7.4,"لام ضيفك: كيف يطوف بالبيت آمنًا","He blamed your guest: how can he circle the House in safety"),("b3",7.6,11.2,"وأهل المدينة قد آووا المسلمين؟","when his people have sheltered the Muslims?"),
("b4",.6,3.6,"ارتفعت الأصوات، فرفعت يدك","Voices rose, and you raised your hand"),("b4",3.9,9.1,"«لا ترفع صوتك على أبي الحكم، سيد أهل الوادي»","\u201cDo not raise your voice at Abu al-Hakam, lord of the valley\u201d"),
("c1",1.0,4.0,"رجعت إلى بيتك","You went back to your house"),("c1",4.3,7.3,"والخبر معك","and the news came with you"),
("c2",.8,4.3,"«يا أم صفوان، ألم تري ما قال لي سعد؟»","\u201cUmm Safwan, have you seen what Sa'd told me?\u201d"),("c2",4.8,7.3,"«وما قال لك؟»","\u201cWhat did he tell you?\u201d"),("c2",7.8,13.0,"فأخبرتها، وقلت: «والله لا أخرج من مكة»","You told her, and said: \u201cBy God, I will not leave Mecca\u201d"),
("c3",1.0,4.6,"طال الليل عليك","The night was long"),("c3",4.9,8.1,"وبقيت الكلمة في أذنك","and the word stayed in your ear"),
("d5",6.9,10.6,"ووجدت أجود بعير","And you found the finest camel"),
("e0",.5,3.6,"«يا أم صفوان، جهّزيني»","\u201cUmm Safwan, prepare me for the road\u201d"),
("e1",3.9,8.1,"مكة خلفك، وكل خطوة تبعدك عنها","Mecca is behind you, and every step takes you further"),
("e3",7.0,10.6,"لتبقى العودة قريبة","so that the way back stays near"),
("e4",.8,4.2,"ثم جاءت ليلة بدر","Then came the night of Badr"),("e4",5.6,9.9,"وما زلت تقول: قريبًا أعود","And still you say: soon I will return"),
("i1",3.9,7.2,"شيء يقترب داخل الغبار","Something is coming inside the dust"),
("i4",5.9,9.6,"لم تر وجهًا. رأيت ريشة نعامة","You saw no face. You saw an ostrich feather"),
("j1",2.7,5.6,"سكن الغبار","The dust settled"),("j1",6.0,10.1,"وصف قريش لم يعد صفًا","and the line of Quraysh was no longer a line"),
("j2",.7,4.2,"وقفت ومعك ابنك","You stood with your son"),("j2",4.6,8.6,"تمسك بيده، ولا مهرب","holding his hand, with nowhere to run"),
("j3",.7,5.2,"مرّ عبد الرحمن بن عوف، صديقك القديم، يحمل أدراعًا","Abd al-Rahman ibn Awf, your old friend, passed carrying armour"),("j3",5.5,10.2,"«هل لك فيّ؟ فأنا خير لك من هذه الأدراع»","\u201cWill you take me? I am worth more to you than this armour\u201d"),("j3",10.6,15.1,"فطرح الأدراع، وأخذك أسيرًا مع ابنك","He threw the armour down, and took you and your son captive"),
("k4",.9,4.4,"وتذكّر رمضاء مكة","And remember the burning ground of Mecca"),("k4",4.7,8.8,"هنا كانت الصخرة توضع على صدر بلال","Here the rock was placed on Bilal's chest"),("k4",9.1,13.0,"وهو يقول: «أحدٌ أحد»","and he would say: \u201cOne, One\u201d"),
]
FPS=24
def start():
    t={};k=0
    for e in T: t[e[0]]=k/FPS; k+=round(e[3]*FPS)
    return t,k/FPS
DUR={e[0]:round(e[3]*FPS)/FPS for e in T}
if __name__=="__main__":
    import subprocess
    t,TT=start(); print("total",TT, int(TT//60),round(TT%60)); ev=[]
    D=lambda k:float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"../hamza/voice/t/{k}.wav"]))
    for s,o,k,a,b,_ in V: L=(b or D(k))-a; ev.append((t[s]+o,t[s]+o+L,"V"+k,s,round(DUR[s]-o-L,2)))
    for s,a,b,x,_ in X: ev.append((t[s]+a,t[s]+b,"X "+x,s,round(DUR[s]-b,2)))
    ev.sort(); p=0
    for e in ev: print(f"{e[0]:6.1f} {e[1]:6.1f} gap {e[0]-p:5.2f} {'OVERLAP' if e[0]<p-.02 else ''} {e[3]} tail {e[4]} {e[2]}"); p=max(p,e[1])
