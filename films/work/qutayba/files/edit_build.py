import re
s=open('../sindh-doc/build.py').read()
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
"s01":[V("ai_city"),V("ai_hall","@فنُصب"),V("p60438","@فهل"),V("p142582","@لكن"),M("samarqand",None,2.0,"@هذه")],
"TITLE":['("v", "p295072", 1)'],
"s02":['("dive", 3.5)',M("bukhara",None,1.8,"@فيها"),V("p191986","@وفي"),V("p133583","@فلما"),V("ai_key","@ومعه")],
"s03":[X("bukhara"),V("p373507","@ثم"),V("p125695","@وينقل")],
"s04":[M("khwarazm","marw",1.7),V("ai_key2","@فعرض"),V("p227961","@فأعانه"),V("ai_city2","@ولم")],
"s05":[X("samarqand")],
"s06":[V("ai_city3"),M("samarqand",None,2.7,"@وكان"),V("p201778","@وكان#1"),V("p150540","@فأحرقها")],
"s07":[V("p143823"),V("p191986b","@فدعا"),V("p142582b","@وغضب"),V("p60438b","@فقُتل"),M("samarqand",None,1.7,"@وبقيت")],
"s08":[V("p351028"),V("p373507b","@فقالوا"),V("ai_hall2","@فكتب"),V("p373507","@فإن")],
"s09":[V("ai_hall3"),V("p373506","@أي"),V("p125695b","@والنبذ")],
"s09q":[V("p175977"),V("p191986d"),V("p292827")],
"s10":[V("ai_city4"),V("p133583b","@أما"),V("p351028b","@فكره"),V("ai_hall2","@حكم")],
"s11":[V("p351028c"),M("bukhara",None,2.4,"@ومن"),M("tirmidh","bukhara",2.2,"@ومن#1")],
"s12":[V("p191986c"),V("ai_hall4","@وبقي"),V("p142582c","@الغالب")],
}
block('PLAN = {','\n}\n','PLAN = {\n'+''.join(f' "{k}": [{", ".join(v)}],\n' for k,v in P.items())+'}\n')
A={k:("wind_light",.07) for k in P if k!="s09q"}
A.update(TITLE=("wind_light",.20),CREDITS=("wind_light",.19),s04=("birds",.05),s08=("birds",.05),s10=("birds",.05),s11=("birds",.05),s12=("birds",.05))
block('AMB_SEC = {','\n}\n','AMB_SEC = {\n'+''.join(f' "{k}": [("{n}", {v})],\n' for k,(n,v) in A.items())+'}\n')
rep('محمد بن القاسم</div><div class="ti-rule">','قتيبة بن مسلم</div><div class="ti-rule">'); rep('<div class="ti-sub">فتح السند','<div class="ti-sub">ما وراء النهر')
block('LBL = {','}\n','LBL = {"marw": ("مرو", ""), "bukhara": ("بخارى", ""), "khwarazm": ("خوارزم", ""), "samarqand": ("سمرقند", ""), "shash": ("الشاش", ""), "tirmidh": ("ترمذ", "")}\n')
N="فتوح البلدان للبلاذري"
Q=[("s08","إن","فكتب","«رفعوا إليه أن قتيبة دخل مدينتهم، وأسكنها المسلمين على غدر»",N),
("s10","فكره","حكم","«فكره أهل مدينة سمرقند الحرب، وأقرّوا المسلمين، فأقاموا بين أظهرهم»",N)]
block('QUOTES = [\n','\n]\n','QUOTES = [\n'+''.join(f'    {q!r},\n' for q in Q)+']\n')
K=[("s07","خمسٍ",0,"٥٥ سنة","عمر قتيبة يوم قُتل")]
block('KINETIC = [\n','\n]\n','KINETIC = [\n'+''.join(f'    {k!r},\n' for k in K)+']\n')
rep('في خلافة الوليد بن عبد الملك</div>','فتح سمرقند، سنة ٩٣ للهجرة</div>'); rep('<div class="ti-name">محمد بن القاسم</div></div></div>','<div class="ti-name">قتيبة بن مسلم</div></div></div>')
s=re.sub(r'sec\("المراجع التاريخية", \[.*?\]\)','sec("المراجع التاريخية", ["فتوح البلدان، للبلاذري (باب خراسان)", "البداية والنهاية، لابن كثير"])',s)
rep('محمد بن القاسم · فتح السند','قتيبة بن مسلم · ما وراء النهر'); s=s.replace('_pin("s13", "@وبين")','_pin("s12", "@الغالب")').replace('win("s13")','win("s12")').replace('sindh','qutayba')
rep('تلاوة الشيخ محمد اللحيدان (CC BY)','تلاوة الشيخ ناصر القطامي (CC BY)'); rep('youtube.com/@Alluhaydan','youtube.com/@Alqtami')
open('build.py','w').write(s)
