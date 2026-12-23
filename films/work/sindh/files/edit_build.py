import re
s=open('../dakhil-doc/build.py').read()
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
"s01":[V("p386663"),V("p81520","@بعيدة."),V("ai_bridge","@وعبر"),V("ai_shackles","@ثم"),V("p59535","@فمن"),V("p142695","@الهند")],
"TITLE":['("v", "p204968", 1)'],
"s02":['("dive", 3.5)',V("ai_ship","@كانت"),V("p205009","@فخرج"),V("p304019","@فنادت"),M("wasit",None,2.0,"@وبلغ")],
"s03":[M("daybul","wasit",1.6),V("p229334","@فقال"),V("p88562","@فأرسل"),M("shiraz","wasit",1.9,"@ثم"),V("p81520b","@ويقول")],
"s04":[V("ai_cotton"),V("p88562b","@وعلم"),V("ai_cotton2","@فأمر"),V("p158266","@إذا"),M("makran","shiraz",1.7,"@وأقام")],
"s05":[X("daybul")],
"s06":[M("daybul",None,2.6),V("p25040","@وبنى")],
"s06q":[V("p47213"),V("p109450"),V("p86173"),V("p162822"),V("p42471")],
"s07":[V("p40999"),V("p184808","@وطلبت"),V("p215845","@وانضمّ")],
"s08":[X("jisr"),V("p180699","@وداهر#1"),X("dahir","@فاقتتلوا")],
"s09":[M("rur","daybul",1.8),V("p158350","@فحاصرها"),V("p204968b","@وقال"),V("p184808b","@ووضع")],
"s10":[M("multan","rur",1.8),V("p88562c","@فتحصّن"),V("p27742","@فجاء"),V("ai_gold","@فنزل")],
"s11":[V("p142695b"),M("wasit","multan",1.4,"@وحُمل"),V("ai_shackles2","@فقال"),V("p59535b","@فبكى")],
"s12":[V("p268569"),V("p204968c","@وقال"),V("p386663b","@ساس"),V("p81520b","@يا")],
"s13":[V("p40999b"),V("p47213b","@فأسلموا،"),V("ai_ship2","@بدأت"),V("ai_shackles3","@وانتهت"),V("p42471b","@وبين")],
}
block('PLAN = {','\n}\n','PLAN = {\n'+''.join(f' "{k}": [{", ".join(v)}],\n' for k,v in P.items())+'}\n')
A={k:("wind_light",.07) for k in P if k!="s06q"}
A.update(s02=("sea",.07),s05=("sea",.05),TITLE=("wind_light",.20),CREDITS=("wind_light",.19),s06=("birds",.05),s07=("birds",.05),s09=("birds",.05),s13=("birds",.05))
block('AMB_SEC = {','\n}\n','AMB_SEC = {\n'+''.join(f' "{k}": [("{n}", {v})],\n' for k,(n,v) in A.items())+'}\n')
rep('عبد الرحمن الداخل</div><div class="ti-rule">','محمد بن القاسم</div><div class="ti-rule">'); rep('<div class="ti-sub">صقر قريش','<div class="ti-sub">فتح السند')
block('LBL = {','}\n','LBL = {"wasit": ("واسط", ""), "shiraz": ("شيراز", ""), "makran": ("مكران", ""), "daybul": ("الديبل", ""), "rur": ("الرور", ""), "multan": ("الملتان", "")}\n')
N="فتوح البلدان للبلاذري"
Q=[("s09","ما","ووضع","«ما البُدّ إلا ككنائس النصارى واليهود، وبيوت نيران المجوس»","محمد بن القاسم · "+N),
("s11","أضاعوني","فبكى","«أضاعوني، وأيّ فتًى أضاعوا، ليوم كريهةٍ وسداد ثغر»","تمثّل به محمد بن القاسم · "+N),
("s12","إن","ساس","«إن المروءة والسماحة والندى، لمحمد بن القاسم بن محمد»","حمزة بن بيض · "+N)]
block('QUOTES = [\n','\n]\n','QUOTES = [\n'+''.join(f'    {q!r},\n' for q in Q)+']\n')
K=[("s03","سبع",0,"١٧ سنة","عمر القائد كما في الشعر")]
block('KINETIC = [\n','\n]\n','KINETIC = [\n'+''.join(f'    {k!r},\n' for k in K)+']\n')
rep('١١٣ – ١٧٢ للهجرة</div>','في خلافة الوليد بن عبد الملك</div>'); rep('<div class="ti-name">عبد الرحمن الداخل</div></div></div>','<div class="ti-name">محمد بن القاسم</div></div></div>')
s=re.sub(r'sec\("المراجع التاريخية", \[.*?\]\)','sec("المراجع التاريخية", ["فتوح البلدان، للبلاذري (باب فتوح السند)"])',s)
rep('عبد الرحمن الداخل · صقر قريش','محمد بن القاسم · فتح السند'); s=s.replace('_pin("s13", "@ونظر")','_pin("s13", "@وبين")').replace('dakhil','sindh')
rep('تلاوة الشيخ ناصر القطامي (CC BY)','تلاوة الشيخ محمد اللحيدان (CC BY)'); rep('youtube.com/@Alqtami','youtube.com/@Alluhaydan')
open('build.py','w').write(s)
