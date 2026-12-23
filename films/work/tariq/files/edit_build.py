import re
s=open('../habasha-doc/build.py').read()
def rep(a,b):
    global s
    assert a in s,a; s=s.replace(a,b)
def block(start,end,new):
    global s
    i=s.index(start); j=s.index(end,i)+len(end); s=s[:i]+new+s[j:]
M=lambda p,f,z,cue=None:'("m", [("%s", %s, %s)], 4%s)'%(p,'"%s"'%f if f else None,z,', "%s"'%cue if cue else '')
V=lambda n,cue=None:'("v", "%s", 5%s)'%(n,', "%s"'%cue if cue else '')
X=lambda n,cue=None:'("tac", "%s", 5%s)'%(n,', "%s"'%cue if cue else '')
P={
"s01":[V("p136322"),V("ai_boats","@مراكب"),V("p120408","@أمامه"),V("p9041","@وملكٌ"),V("p198528","@وقائد"),M("jabal",None,2.2,"@فكيف"),V("p31926","@وهل")],
"TITLE":['("v", "p260397", 1)'],
"s02":['("dive", 3.5)',M("tanja",None,2.0,"@وأكثر"),V("p134204","@ومن"),M("tulaytila",None,1.8,"@وملكهم")],
"s03":[M("sabta",None,2.6),V("p86576","@كان"),V("p42179","@فأرسل"),V("p102359","@وكتب"),V("p158349","@خُضها")],
"s04":[X("tarif"),V("p184069","@فعلم")],
"s05":[X("crossing")],
"s06":[X("khadra")],
"s07":[X("madad")],
"s08":[V("ai_boats2"),V("p182189","@أيها"),V("p134196","@لكن"),M("jabal",None,2.4,"@وأول"),V("p134196b","@أما")],
"s09":[X("lakka"),V("p156618","@جيشٌ"),V("p6349","@وقد")],
"s09q":[V("p228847"),V("p169249"),V("p102695")],
"s10":[V("p81696"),V("p152480","@وخفي"),V("ai_saddle","@فلم"),M("jabal","tanja",2.2,"@وتسامع")],
"s11":[X("toledo"),V("ai_toledo","@وغنم"),V("ai_table","@ومنها")],
"s12":[V("p232652"),M("jabal","tanja",1.9,"@فعبر"),V("p42179b","@فتلقّاه"),M("qurtuba","jabal",1.7,"@ثم")],
"s13":[V("p260397b"),V("p31926b","@رجلٌ"),V("p198528b","@وما")],
}
block('PLAN = {','\n}\n','PLAN = {\n'+''.join(f' "{k}": [{", ".join(v)}],\n' for k,v in P.items())+'}\n')
A={k:("wind_light",.07) for k in P if k!="s09q"}
A.update(s01=("sea",.07),s04=("sea",.06),s05=("sea",.07),s08=("sea",.05),TITLE=("wind_light",.20),CREDITS=("wind_light",.19),s12=("birds",.05),s13=("sea",.05))
block('AMB_SEC = {','\n}\n','AMB_SEC = {\n'+''.join(f' "{k}": [("{n}", {v})],\n' for k,(n,v) in A.items())+'}\n')
rep('الهجرة إلى الحبشة</div><div class="ti-rule">','طارق بن زياد</div><div class="ti-rule">'); rep('<div class="ti-sub">ملكٌ لا يُظلم عنده أحد','<div class="ti-sub">فتح الأندلس')
block('LBL = {','}\n','LBL = {"tanja": ("طنجة", ""), "sabta": ("سبتة", ""), "jabal": ("جبل طارق", ""), "qurtuba": ("قرطبة", ""), "tulaytila": ("طليطلة", "")}\n')
Q=[("s03","خُضها",None,"«خُضها بالسرايا حتى ترى وتختبر شأنها، ولا تغرّر بالمسلمين في بحرٍ شديد الأهوال»","الوليد بن عبد الملك · نفح الطيب للمقري"),
("s08","أيها","لكن","«أيها الناس، أين المفر؟ البحر من ورائكم، والعدو أمامكم»","خطبةٌ تُنسب إلى طارق · نفح الطيب للمقري"),
("s12","إنما","ثم","«إنما أنا مولاك، وهذا الفتح لك»","طارق بن زياد · فتوح مصر لابن عبد الحكم")]
block('QUOTES = [\n','\n]\n','QUOTES = [\n'+''.join(f'    {q!r},\n' for q in Q)+']\n')
K=[("s13","ثمانية",0,"نحو ٨ قرون","تاريخ المسلمين في الأندلس")]
block('KINETIC = [\n','\n]\n','KINETIC = [\n'+''.join(f'    {k!r},\n' for k in K)+']\n')
rep('السنة الخامسة من البعثة</div>','رمضان، السنة الثانية والتسعون للهجرة</div>'); rep('<div class="ti-name">الهجرة إلى الحبشة</div></div></div>','<div class="ti-name">طارق بن زياد</div></div></div>')
s=re.sub(r'sec\("المراجع التاريخية", \[.*?\]\)','sec("المراجع التاريخية", ["فتوح مصر وأخبارها، لابن عبد الحكم", "نفح الطيب، للمقري", "نزهة المشتاق، للإدريسي"])',s)
rep('الهجرة إلى الحبشة · ملك لا يُظلم عنده أحد','طارق بن زياد · فتح الأندلس'); s=s.replace('win("s14")','win("s13")').replace('_pin("s14", "@وهكذا")','_pin("s13", "@وما")').replace('habasha','tariq')
rep('تلاوة الشيخ ناصر القطامي (CC BY)','تلاوة الشيخ محمد اللحيدان (CC BY)'); rep('youtube.com/@Alqtami','youtube.com/@Alluhaydan')
open('build.py','w').write(s)
