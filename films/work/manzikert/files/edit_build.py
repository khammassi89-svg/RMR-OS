import re
s=open('../qutayba-doc/build.py').read()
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
"s01":[V("ai_camp"),V("p380993","@وسلطانٌ"),V("ai_kafan","@ألقى"),V("p380990","@انجلى"),V("ai_tent","@فماذا"),M("manzikert",None,2.0,"@ألب")],
"TITLE":['("v", "p2266", 1)'],
"s02":['("dive", 3.5)',V("p79087","@وغلب"),M("rayy",None,1.5,"@اتّسع"),V("p277097","@حتى"),V("p233748","@ويصفه"),V("p58275","@تُكتب")],
"s03":[V("ai_letter"),V("ai_tent2","@فقرأها"),V("ai_letter2","@وقال")],
"s04":[X("masir")],
"s05":[V("p209268"),M("hamadhan","khuwayy",1.6,"@فأرسل"),V("p380991","@وسار"),V("ai_camp2","@وقال"),V("p190331","@وإن")],
"s06":[X("khilat"),V("ai_camp3","@فلما"),M("rayy",None,1.9,"@والريّ"),V("p51800","@فقال#1"),V("p58275b","@في#1")],
"s07":[V("ai_tent3"),V("p227765","@وقال"),V("ai_kafan2","@ثم"),V("p190331b","@ولبس")],
"s08":[V("p222630"),V("p85207","@في")],
"s08q":[V("p175000"),V("p239088"),V("p214622"),V("p85514"),V("p131853")],
"s09":[X("yawm")],
"s10":[V("p380990b"),V("ai_camp4","@وكان"),V("p2266b","@ثم")],
"s11":[V("ai_tent4"),V("p192687","@ثم"),V("ai_tent5","@قال#2"),V("p380993b","@وإما"),V("p344330","@وهي"),V("ai_tent2","@قال#4")],
"s12":[V("p111320"),V("p51800b","@وأعطاه"),M("rum","manzikert",1.6,"@وسيّر"),V("p277097b","@لكنّ")],
"s13":[V("p85204b"),V("ai_camp3","@فجيء"),V("ai_kafan3","@فرماه"),V("p192687b","@فوثب"),V("p233748b","@صعدت"),V("p209268b","@فقلت"),V("p227765b","@فعجّزني")],
"s14":[V("ai_kafan4"),V("p344330b","@ويوم"),V("p2266c","@ثم")],
}
block('PLAN = {','\n}\n','PLAN = {\n'+''.join(f' "{k}": [{", ".join(v)}],\n' for k,v in P.items())+'}\n')
A={k:("wind_light",.07) for k in P if k!="s08q"}
A.update(TITLE=("wind_light",.20),CREDITS=("wind_light",.19),s03=("birds",.05),s08=("birds",.05),s12=("birds",.05))
block('AMB_SEC = {','\n}\n','AMB_SEC = {\n'+''.join(f' "{k}": [("{n}", {v})],\n' for k,(n,v) in A.items())+'}\n')
rep('قتيبة بن مسلم</div><div class="ti-rule">','ألب أرسلان</div><div class="ti-rule">'); rep('<div class="ti-sub">ما وراء النهر','<div class="ti-sub">ملاذكرد')
block('LBL = {','}\n','LBL = {"halab": ("حلب", ""), "khuwayy": ("خُوَيّ", ""), "manzikert": ("ملاذكرد", ""), "hamadhan": ("همذان", ""), "rayy": ("الريّ", ""), "rum": ("القسطنطينية", "")}\n')
N="الكامل في التاريخ لابن الأثير"
Q=[("s03","إن","زلّتهم.","«إن صدقوا في الذي كتبوه فهذّب أخلاقك… وإن كذبوا فاغفر لهم زلّتهم»",N),
("s05","إنني","صابرًا،","«إنني أقاتل محتسبًا صابرًا»",N),
("s07","إن","كفني.","«إن قُتلت فهذا كفني»",N),
("s11","ما#1","هذا.","«ما عزمت على غير هذا»",N),
("s13","فعجّزني","الله.","«فعجّزني الله تعالى بأضعف خلقه، وأنا أستغفر الله تعالى»",N)]
block('QUOTES = [\n','\n]\n','QUOTES = [\n'+''.join(f'    {q!r},\n' for q in Q)+']\n')
K=[("s05","خمسة",0,"١٥ ألفًا","فرسان السلطان، عند ابن الأثير"),("s12","بمليونٍ",0,"١٬٥٠٠٬٠٠٠ دينار","فداء الملك")]
block('KINETIC = [\n','\n]\n','KINETIC = [\n'+''.join(f'    {k!r},\n' for k in K)+']\n')
rep('فتح سمرقند، سنة ٩٣ للهجرة</div>','معركة ملاذكرد، سنة ٤٦٣ للهجرة</div>'); rep('<div class="ti-name">قتيبة بن مسلم</div></div></div>','<div class="ti-name">ألب أرسلان</div></div></div>')
s=re.sub(r'sec\("المراجع التاريخية", \[.*?\]\)','sec("المراجع التاريخية", ["الكامل في التاريخ، لابن الأثير"])',s)
rep('قتيبة بن مسلم · ما وراء النهر','ألب أرسلان · ملاذكرد'); s=s.replace('_pin("s12", "@الغالب")','_pin("s14", "@ثم")').replace('win("s12")','win("s14")').replace('qutayba','manzikert')
rep('تلاوة الشيخ ناصر القطامي (CC BY)','تلاوة الشيخ محمد اللحيدان (CC BY)'); rep('youtube.com/@Alqtami','youtube.com/@Alluhaydan')
rep('(name[1:] if name.startswith("p") and name[1:].isdigit() else None)','(re.sub(r"\\D", "", name) if re.fullmatch(r"p\\d+[a-z]?", name) else None)')
s=s.replace('import json','import re, json',1)
open('build.py','w').write(s)
