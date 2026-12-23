import re
s=open('../tariq-doc/build.py').read()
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
"s01":[V("p225775"),V("p119007","@والخيل"),V("p63560","@ألقى"),V("p339306","@لا"),M("qurtuba","furat",1.5,"@وبعد"),V("p114412","@حتى")],
"TITLE":['("v", "p273301", 1)'],
"s02":['("dive", 3.5)',V("p230317","@وقُتل"),M("furat",None,1.9,"@وكان"),V("p190456","@مات"),M("furat",None,2.8,"@فلما")],
"s03":[V("p1700"),V("p63560b","@فوثب"),V("p201210","@ووعدهما"),V("p271161b","@قطع"),V("p326081","@وعجز"),V("p339306b","@وعبد")],
"s04":[M("misr","furat",1.6),V("p25733","@ولحق"),M("barqa","misr",1.7,"@ثم#1"),V("p367098","@فقد"),M("maghrib","barqa",1.6,"@وطلبه"),V("p187355","@حتى")],
"s05":[V("ai_ksar"),V("p152740","@وجاءت"),V("ai_ksar2","@فخبّأته"),V("p366135","@ولم"),M("qurtuba",None,2.1,"@فلما")],
"s06":[X("abur"),V("p20451","@ومن")],
"s07":[X("qurtuba"),V("p215128","@والملك")],
"s07q":[V("p188595"),V("p356398"),V("p271161"),V("p86577")],
"s08":[V("ai_gate"),V("p152740b","@ويقول"),V("p201210b","@وكان"),V("p25733b","@ومن")],
"s09":[V("p230317b"),X("baja","@ففي"),V("p86577b","@فلما")],
"s10":[V("p300859"),V("p301718","@وكان"),V("p273301b","@وقال")],
"s11":[M("qurtuba",None,2.4),V("p205414","@ورأى"),V("ai_palm","@تبدّت"),V("p31282","@فقلت")],
"s12":[V("ai_arches"),V("ai_gate2","@ومات"),V("ai_arches2","@وأتمّه")],
"s13":[V("p215128b"),V("ai_arches3","@وبقي"),M("furat","qurtuba",1.4,"@ولم"),V("p205414b","@لكنه")],
}
block('PLAN = {','\n}\n','PLAN = {\n'+''.join(f' "{k}": [{", ".join(v)}],\n' for k,v in P.items())+'}\n')
A={k:("wind_light",.07) for k in P if k!="s07q"}
A.update(s06=("sea",.06),TITLE=("wind_light",.20),CREDITS=("wind_light",.19),s05=("birds",.05),s08=("birds",.05),s10=("birds",.05),s11=("birds",.05),s12=("birds",.05),s13=("birds",.05))
block('AMB_SEC = {','\n}\n','AMB_SEC = {\n'+''.join(f' "{k}": [("{n}", {v})],\n' for k,(n,v) in A.items())+'}\n')
rep('طارق بن زياد</div><div class="ti-rule">','عبد الرحمن الداخل</div><div class="ti-rule">'); rep('<div class="ti-sub">فتح الأندلس','<div class="ti-sub">صقر قريش')
block('LBL = {','}\n','LBL = {"furat": ("الفرات", ""), "misr": ("مصر", ""), "barqa": ("برقة", ""), "maghrib": ("المغرب", ""), "qurtuba": ("قرطبة", "")}\n')
N="نفح الطيب للمقري"
Q=[("s08","كان","وكان","«كان الداخل يقعد للعامة، ويسمع منهم، وينظر بنفسه فيما بينهم»",N),
("s09","الحمد",None,"«الحمد لله الذي جعل بيننا وبينه البحر»","الخليفة المنصور · "+N),
("s10","إن",None,"«إن ذلك لهو الفتى كلّ الفتى، لا يكذب مادحه»","الخليفة المنصور · "+N),
("s11","تبدّت",None,"تبدّت لنا وسط الرصافة نخلةٌ  ·  تناءت بأرض الغرب عن بلد النخل","من شعر عبد الرحمن الداخل")]
block('QUOTES = [\n','\n]\n','QUOTES = [\n'+''.join(f'    {q!r},\n' for q in Q)+']\n')
K=[("s12","ثلاثٍ",0,"٣٣ سنة","في حكم الأندلس")]
block('KINETIC = [\n','\n]\n','KINETIC = [\n'+''.join(f'    {k!r},\n' for k in K)+']\n')
rep('رمضان، السنة الثانية والتسعون للهجرة</div>','١١٣ – ١٧٢ للهجرة</div>'); rep('<div class="ti-name">طارق بن زياد</div></div></div>','<div class="ti-name">عبد الرحمن الداخل</div></div></div>')
s=re.sub(r'sec\("المراجع التاريخية", \[.*?\]\)','sec("المراجع التاريخية", ["نفح الطيب، للمقري", "تاريخ ابن خلدون", "المقتبس، لابن حيان (كما نقله المقري)", "دولة الإسلام في الأندلس، لمحمد عبد الله عنان"])',s)
rep('طارق بن زياد · فتح الأندلس','عبد الرحمن الداخل · صقر قريش'); s=s.replace('_pin("s13", "@وما")','_pin("s13", "@ونظر")').replace('tariq','dakhil')
rep('تلاوة الشيخ محمد اللحيدان (CC BY)','تلاوة الشيخ ناصر القطامي (CC BY)'); rep('youtube.com/@Alluhaydan','youtube.com/@Alqtami')
open('build.py','w').write(s)
