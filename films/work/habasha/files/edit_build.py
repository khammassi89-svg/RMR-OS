import re
s=open('../fath-makkah-doc/build.py').read()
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
"s01":[V("p207703"),V("p79630","@لم"),V("ai_palace","@يحكمها"),V("p176303","@ركبوا"),M("aksum","makkah",1.6,"@ولحقت"),V("ai_hall","@فماذا")],
"TITLE":['("v", "p239779", 1)'],
"s02":['("dive", 3.5)',M("makkah",None,1.8,"@يُضربون"),M("makkah",None,2.7,"@ولم"),V("p20531","@إن"),M("aksum","makkah",1.6,"@حتى")],
"s03":[X("voyage")],
"s04":[M("aksum",None,1.9),V("p213835","@حتى"),M("aksum","makkah",2.4,"@وتروي"),V("p127036","@لما"),V("p161329","@أمِنّا")],
"s05":[X("envoys"),V("ai_gifts","@وبدآ"),M("aksum",None,2.4,"@ليشيروا")],
"s06":[V("ai_hall"),M("aksum",None,2.0,"@وأبى"),V("ai_palace2","@حتى")],
"s07":[M("aksum",None,2.6),V("p135658","@كنا"),M("makkah",None,2.2,"@ونقطع"),V("p2944","@حتى"),V("p199001","@فأمرنا"),M("aksum","makkah",1.7,"@فعدا"),V("p22724","@فخرجنا")],
"s08":[V("ai_hall2"),V("p212057","@فقرأ")],
"s08q":[V("p164955"),V("p246856"),V("p37088")],
"s09":[V("p178732"),V("ai_lamp","@إن"),M("makkah","aksum",1.6,"@والتفت")],
"s10":[M("aksum",None,2.0),V("p197525","@إنهم"),V("p227567","@نقول"),V("ai_twig","@فأخذ")],
"s11":[M("aksum",None,2.4),V("ai_gifts2","@وأمر"),V("p239779b","@قالت")],
"s12":[X("return"),V("ai_boats","@فقال")],
"s13":[M("madinah",None,2.2),V("p383541","@مات#2"),M("madinah","aksum",1.6,"@فصفّوا")],
"s14":[V("p223270"),M("aksum",None,1.7,"@لكن"),V("p79630b","@وهكذا")],
}
block('PLAN = {','\n}\n','PLAN = {\n'+''.join(f' "{k}": [{", ".join(v)}],\n' for k,v in P.items())+'}\n')
A={k:("wind_light",.07) for k in P if k!="s08q"}
A.update(s03=("sea",.06),s12=("sea",.06),TITLE=("wind_light",.20),CREDITS=("wind_light",.19),s08=("wind_light",.05),s04=("birds",.05),s09=("birds",.05),s11=("birds",.05),s14=("birds",.05))
block('AMB_SEC = {','\n}\n','AMB_SEC = {\n'+''.join(f' "{k}": [("{n}", {v})],\n' for k,(n,v) in A.items())+'}\n')
rep('فتح مكة</div><div class="ti-rule">','الهجرة إلى الحبشة</div><div class="ti-rule">'); rep('<div class="ti-sub">يوم العفو','<div class="ti-sub">ملكٌ لا يُظلم عنده أحد')
block('LBL = {','}\n','LBL = {"makkah": ("مكة", ""), "madinah": ("المدينة", ""), "shuayba": ("الشعيبة", ""), "aksum": ("الحبشة", "")}\n')
H="سيرة ابن هشام"
Q=[("s02","إن","حتى","«إن بأرض الحبشة ملكًا لا يُظلم أحدٌ عنده، فالحقوا ببلاده»","النبي ﷺ · السنن الكبرى للبيهقي"),
("s04","لما",None,"«جاورنا بها خير جار، النجاشي، أمِنّا على ديننا، وعبدنا الله لا نؤذى»","أم سلمة رضي الله عنها · مسند أحمد"),
("s07","فأمرنا","فعدا","«فأمرنا بصدق الحديث، وأداء الأمانة، وصلة الرحم، وحسن الجوار»","جعفر بن أبي طالب · مسند أحمد"),
("s09","إن","والتفت","«إن هذا والذي جاء به عيسى ليخرج من مشكاةٍ واحدة»","النجاشي · مسند أحمد"),
("s11","ما","قالت","«ما أخذ الله مني الرشوة حين ردّ عليّ ملكي، فآخذ الرشوة فيه»","النجاشي · مسند أحمد"),
("s12","لكم",None,"«لكم أنتم أهل السفينة هجرتان»","النبي ﷺ · صحيح البخاري"),
("s13","مات#2","فصفّوا","«مات اليوم رجلٌ صالح، فقوموا فصلّوا على أخيكم أصحمة»","النبي ﷺ · صحيح البخاري")]
block('QUOTES = [\n','\n]\n','QUOTES = [\n'+''.join(f'    {q!r},\n' for q in Q)+']\n')
K=[("s04","ثمانين",0,"أكثر من ٨٠","رجلًا هاجروا إلى الحبشة")]
block('KINETIC = [\n','\n]\n','KINETIC = [\n'+''.join(f'    {k!r},\n' for k in K)+']\n')
rep('رمضان، السنة الثامنة للهجرة','السنة الخامسة من البعثة'); rep('<div class="ti-name">فتح مكة</div></div></div>','<div class="ti-name">الهجرة إلى الحبشة</div></div></div>')
s=re.sub(r'sec\("المراجع التاريخية", \[.*?\]\)','sec("المراجع التاريخية", ["صحيح البخاري", "مسند الإمام أحمد", "السيرة النبوية، لابن هشام", "السنن الكبرى، للبيهقي"])',s)
rep('فتح مكة · يوم العفو','الهجرة إلى الحبشة · ملك لا يُظلم عنده أحد'); s=s.replace('_pin("s14", "@ومن")','_pin("s14", "@وهكذا")').replace('fath-makkah','habasha')
rep('.q-txt {{ font-family','.q-txt {{ text-wrap: balance; font-family')
open('build.py','w').write(s)
