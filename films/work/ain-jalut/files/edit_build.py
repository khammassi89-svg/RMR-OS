import re
s=open('base_build.py').read()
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
"s01":[V("ai_baghdad"),V("p117628","@ولم"),V("p234016","@وفي"),V("ai_helmet","@فألقى"),V("p42565","@هذه")],
"TITLE":['("v", "p381543", 1)'],
"s02":['("dive", 3.5)',V("ai_gate","@رسل"),V("ai_letter","@يقول"),V("p211302","@خيولنا"),V("p232267","@فأيّ")],
"s03":[V("ai_citadel"),V("p215021","@فصاروا"),V("p4710","@ويقال"),V("p31629","@جلال"),V("p199374","@وكان#1"),V("ai_hall","@الملك"),V("p65097","@وتنقّل")],
"s04":[V("ai_hall2"),V("ai_gate2","@ويذكر"),M("qahira",None,1.7,"@ونودي"),V("p145260","@لكنّ")],
"s05":[V("ai_camp"),V("p171879","@وطلب"),V("ai_tent","@فقال"),V("p8876","@وأنا"),V("p47173","@ولما"),V("p70899","@فلما")],
"s06":[X("masir"),V("ai_akka","@فخرجوا"),V("p367099","@فشكرهم،")],
"s07":[V("p230033"),M("dimashq",None,1.4,"@وحثّهم"),V("p112058","@فضجّوا"),V("p126449","@ولمثل")],
"s07q":[V("p275871"),V("p58844"),V("p201424")],
"s08":[X("talia")],
"s09":[V("p88560"),X("jalut","@وقد"),V("ai_helmet2","@عندها"),X("hamla","@وحمل")],
"s10":[X("bisan"),V("p386858","@فصرخ"),V("ai_spring","@يا"),V("p188912","@ومرّغ")],
"s11":[V("ai_dimashq"),M("tabariyya","jalut",2.0,"@ونزل"),V("ai_dimashq2","@وكتب"),M("hims","dimashq",1.8,"@ومضى"),M("halab","qahira",1.15,"@وصارت")],
"s12":[M("baghdad","jalut",1.2),V("p182970","@عظُم")],
"s13":[V("ai_spring2"),M("halab",None,1.7,"@أن#0"),V("p93527","@فتغيّر"),M("salihiyya","dimashq",1.5,"@وفي"),V("p53127","@اتفق"),V("p181916","@وكان"),V("ai_camp2","@وكانت")],
"s14":[V("ai_street"),V("ai_citadel2","@فلما"),V("ai_street2","@وادعوا"),M("qahira",None,1.9,"@وجلس"),V("ai_letter2","@وأبطل")],
"s15":[V("p164360"),V("p122706","@لكنّ"),V("p140111","@حين")],
}
block('PLAN = {','\n}\n','PLAN = {\n'+''.join(f' "{k}": [{", ".join(v)}],\n' for k,v in P.items())+'}\n')
A={k:("wind_light",.07) for k in P if k!="s07q"}
A.update(TITLE=("wind_light",.20),CREDITS=("wind_light",.19),s02=("birds",.04),s11=("birds",.05),s14=("birds",.05),s06=("sea",.05))
block('AMB_SEC = {','\n}\n','AMB_SEC = {\n'+''.join(f' "{k}": [("{n}", {v})],\n' for k,(n,v) in A.items())+'}\n')
rep('نور الدين محمود</div><div class="ti-rule">','قطز وبيبرس</div><div class="ti-rule">'); rep('<div class="ti-sub">الملك العادل','<div class="ti-sub">عين جالوت')
block('LBL = {','}\n','LBL = {"qahira": ("القاهرة", ""), "salihiyya": ("الصالحية", ""), "gaza": ("غزة", ""), "akka": ("عكا", ""), "jalut": ("عين جالوت", ""), "bisan": ("بيسان", ""), "tabariyya": ("طبرية", ""), "dimashq": ("دمشق", ""), "hims": ("حمص", ""), "halab": ("حلب", ""), "baghdad": ("بغداد", "")}\n')
N="السلوك لمعرفة دول الملوك للمقريزي"
Q=[("s02","خيولنا","فأيّ","«فخيولنا سوابق، وسهامنا خوارق، وسيوفنا صواعق، وقلوبنا كالجبال، وعددنا كالرمال»",N),
("s05","وأنا","ولما","«وأنا متوجّه، فمن اختار الجهاد يصحبني، ومن لم يختر ذلك يرجع إلى بيته»",N),
("s12","إنه","ذلك.","«فإنه لم يُكسر له عسكرٌ قبل ذلك»",N),
("s14","ترحّموا","فاغتمّ","«ترحّموا على الملك المظفر، وادعوا لسلطانكم»",N)]
Q[2]=("s12","إنه",None,Q[2][3],N)
block('QUOTES = [\n','\n]\n','QUOTES = [\n'+''.join(f'    {q!r},\n' for q in Q)+']\n')
K=[("s02","ثمانٍ",0,"٦٥٨هـ","كتاب هولاكو إلى قطز"),("s11","سبعة",0,"٧ أشهر و١٠ أيام","حكم التتر لدمشق"),("s13","أحد",0,"١١ شهرًا و١٧ يومًا","مدة ملك قطز")]
block('KINETIC = [\n','\n]\n','KINETIC = [\n'+''.join(f'    {k!r},\n' for k in K)+']\n')
rep('توفّي سنة ٥٦٩ للهجرة</div>','عين جالوت، سنة ٦٥٨ للهجرة</div>'); rep('<div class="ti-name">نور الدين محمود</div></div></div>','<div class="ti-name">قطز وبيبرس</div></div></div>')
s=re.sub(r'sec\("المراجع التاريخية", \[.*?\]\)','sec("المراجع التاريخية", ["السلوك لمعرفة دول الملوك، للمقريزي"])',s)
rep('نور الدين محمود · الملك العادل','قطز وبيبرس · عين جالوت'); rep('_pin("s13", "@لكنه")','_pin("s15", "@ذلك")'); s=s.replace('nuraldin','ain-jalut')
rep('تلاوة الشيخ محمد اللحيدان (CC BY)','تلاوة الشيخ ناصر القطامي (CC BY)'); rep('youtube.com/@Alluhaydan','youtube.com/@Alqtami')
open('build.py','w').write(s)
s=open("build.py").read().replace("""= win("s13")""","""= win("s15")""");open("build.py","w").write(s)
