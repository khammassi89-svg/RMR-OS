import re
s=open('../manzikert-doc/build.py').read()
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
"s01":[V("ai_meal"),V("p313145","@فلم"),V("p180667","@فمن"),V("ai_city","@وكيف"),M("ruha",None,2.0,"@هذه#1")],
"TITLE":['("v", "p207782", 1)'],
"s02":['("dive", 3.5)',M("mawsil",None,1.7,"@كبر"),V("p125254","@ويروي"),V("p21758","@وأن")],
"s03":[V("p215854"),V("ai_garden","@وكانت"),V("p137605","@فصارت"),V("ai_city2","@وكان#1"),V("p130431","@لا")],
"s04":[V("p31393"),V("ai_garden2","@فاستغاث"),V("p79810","@فنظر"),V("p189809","@فخرج")],
"s05":[X("bilad")],
"s06":[X("khuda")],
"s07":[V("p18492"),V("ai_meal3","@ثم"),V("p226956","@فلم"),V("ai_meal4","@فقال"),V("p160808","@دعه")],
"s08":[V("p130431b"),V("p321178","@والأخذ")],
"s08q":[V("p187064"),V("p311556"),V("p186517"),V("p110594"),V("p107682")],
"s09":[X("hisar")],
"s10":[V("ai_city3"),V("p207782b","@فلما"),V("p172589","@فأمر"),V("p215854b","@وإعادة"),V("ai_garden3","@فردّوا"),V("ai_city4","@وعاد")],
"s11":[M("jabar","ruha",2.2),V("p321178b","@فأرسل"),V("p314358","@فقال"),V("p180667b","@وكان"),V("p42422","@وبعد#1")],
"s12":[V("ai_ring"),M("halab","jabar",2.0,"@وسار"),V("ai_ring2","@وبدأ")],
"s13":[V("ai_meal2"),V("p313145b","@رؤيا"),V("ai_city5","@أما"),V("p160808b","@أكمله")],
}
block('PLAN = {','\n}\n','PLAN = {\n'+''.join(f' "{k}": [{", ".join(v)}],\n' for k,v in P.items())+'}\n')
A={k:("wind_light",.07) for k in P if k!="s08q"}
A.update(TITLE=("wind_light",.20),CREDITS=("wind_light",.19),s03=("birds",.05),s08=("birds",.05),s12=("birds",.05))
block('AMB_SEC = {','\n}\n','AMB_SEC = {\n'+''.join(f' "{k}": [("{n}", {v})],\n' for k,(n,v) in A.items())+'}\n')
rep('ألب أرسلان</div><div class="ti-rule">','عماد الدين زنكي</div><div class="ti-rule">'); rep('<div class="ti-sub">ملاذكرد','<div class="ti-sub">استعادة الرُّها')
block('LBL = {','}\n','LBL = {"mawsil": ("الموصل", ""), "ruha": ("الرُّها", ""), "halab": ("حلب", ""), "jabar": ("قلعة جعبر", ""), "mardin": ("ماردين", "")}\n')
N="الكامل في التاريخ لابن الأثير"
Q=[("s07","لا","فلم","«لا يأكل معي على مائدتي هذه إلا من يطعن غدًا معي على باب الرُّها»",N),
("s07","دعه","عنّي.","«دعه، فوالله إني أرى وجهًا لا يتخلّف عنّي»",N),
("s11","يمنعني","بَلَك.","«يمنعني منه الذي منعك من الأمير بَلَك»",N),
("s13","غفر","رؤيا","«غفر لي بفتح الرُّها»",N)]
block('QUOTES = [\n','\n]\n','QUOTES = [\n'+''.join(f'    {q!r},\n' for q in Q)+']\n')
K=[("s10","فردّوا",0,"ردّوا الجميع","إلا الشاذّ النادر")]
block('KINETIC = [\n','\n]\n','KINETIC = [\n'+''.join(f'    {k!r},\n' for k in K)+']\n')
rep('معركة ملاذكرد، سنة ٤٦٣ للهجرة</div>','فتح الرُّها، سنة ٥٣٩ للهجرة</div>'); rep('<div class="ti-name">ألب أرسلان</div></div></div>','<div class="ti-name">عماد الدين زنكي</div></div></div>')
s=re.sub(r'sec\("المراجع التاريخية", \[.*?\]\)','sec("المراجع التاريخية", ["الكامل في التاريخ، لابن الأثير"])',s)
rep('ألب أرسلان · ملاذكرد','عماد الدين زنكي · استعادة الرُّها'); s=s.replace('_pin("s14", "@ثم")','_pin("s13", "@أكمله")').replace('win("s14")','win("s13")').replace('manzikert','zengi')
rep('تلاوة الشيخ محمد اللحيدان (CC BY)','تلاوة الشيخ ناصر القطامي (CC BY)'); rep('youtube.com/@Alluhaydan','youtube.com/@Alqtami')
open('build.py','w').write(s)
