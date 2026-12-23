import re
s=open('../zengi-doc/build.py').read()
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
"s01":[V("p137828"),V("ai_shops","@فلما"),V("p89745","@من#1"),V("ai_room","@بعد"),V("p219456","@هذه")],
"TITLE":['("v", "p168768", 1)'],
"s02":['("dive", 3.5)',V("p386856","@ولما"),M("halab",None,1.7,"@أخذ"),V("p361729","@وكان"),V("p283736","@ومدن")],
"s03":[X("dimashq")],
"s04":[V("p145447"),V("p137719","@فقال"),V("p386675","@ثم#1"),V("p107143","@إن"),V("ai_room2","@فقعدوا"),V("p168768b","@فلا")],
"s05":[X("harim")],
"s06":[V("ai_room3"),V("ai_shops2","@فشكت"),V("p366843","@فرأتها"),V("p9151","@وجميع")],
"s07":[V("p382582"),V("p152820","@وقد")],
"s07q":[V("p235859"),V("p152820b")],
"s08":[V("ai_hall"),V("ai_hall2","@ينصف"),V("p137719b","@ودعاه"),V("ai_hall3","@وأرسل"),V("p201253","@فظهر")],
"s09":[V("p283736b"),V("p9151b","@فقال")],
"s10":[M("dimashq","halab",1.7),M("mawsil","halab",1.8,"@وبنى#1"),V("p366843b","@والبيمارستانات"),V("p168768c","@والخانات"),V("p361729b","@ورفع")],
"s11":[V("ai_minbar"),V("ai_minbar2","@وقال"),M("quds",None,1.7,"@وكان"),V("ai_minbar3","@فعمله"),V("p219456b","@ومات")],
"s12":[V("p137828b"),V("p89745b","@فقال"),V("p145447b","@فقال#1"),V("ai_room4","@فمات")],
"s13":[V("ai_minbar4"),M("quds","halab",1.6,"@فتح"),V("p152820c","@وقف"),V("p9151c","@لكنه")],
}
block('PLAN = {','\n}\n','PLAN = {\n'+''.join(f' "{k}": [{", ".join(v)}],\n' for k,v in P.items())+'}\n')
A={k:("wind_light",.07) for k in P if k!="s07q"}
A.update(TITLE=("wind_light",.20),CREDITS=("wind_light",.19),s03=("birds",.05),s08=("birds",.05),s12=("birds",.05))
block('AMB_SEC = {','\n}\n','AMB_SEC = {\n'+''.join(f' "{k}": [("{n}", {v})],\n' for k,(n,v) in A.items())+'}\n')
rep('عماد الدين زنكي</div><div class="ti-rule">','نور الدين محمود</div><div class="ti-rule">'); rep('<div class="ti-sub">استعادة الرُّها','<div class="ti-sub">الملك العادل')
block('LBL = {','}\n','LBL = {"mawsil": ("الموصل", ""), "halab": ("حلب", ""), "harim": ("حارم", ""), "dimashq": ("دمشق", ""), "hims": ("حمص", ""), "quds": ("القدس", "")}\n')
N="الكامل في التاريخ لابن الأثير"
Q=[("s04","يذكر","فقعدوا","«يذكر لهم ما لقي المسلمون من الفرنج، وما نالهم من القتل والأسر»",N),
("s06","وجميع","فيه.","«وجميع ما بيدي أنا فيه خازنٌ للمسلمين، لا أخونهم فيه»",N),
("s08","قد","فظهر","«قد جئت محاكمًا، فاسلك معي ما تسلك مع الخصوم»",N),
("s11","هذا","وكان","«هذا قد عملناه لينصب بالبيت المقدّس»",N),
("s12","سبحان#1","فمات","«بل سبحان من يعلم هل نجتمع بعد شهرٍ أم لا؟»",N)]
block('QUOTES = [\n','\n]\n','QUOTES = [\n'+''.join(f'    {q!r},\n' for q in Q)+']\n')
K=[("s01","ثلاثة",0,"٣ دكاكين","ما أعطاه لزوجته")]
block('KINETIC = [\n','\n]\n','KINETIC = [\n'+''.join(f'    {k!r},\n' for k in K)+']\n')
rep('فتح الرُّها، سنة ٥٣٩ للهجرة</div>','توفّي سنة ٥٦٩ للهجرة</div>'); rep('<div class="ti-name">عماد الدين زنكي</div></div></div>','<div class="ti-name">نور الدين محمود</div></div></div>')
s=re.sub(r'sec\("المراجع التاريخية", \[.*?\]\)','sec("المراجع التاريخية", ["الكامل في التاريخ، لابن الأثير"])',s)
rep('عماد الدين زنكي · استعادة الرُّها','نور الدين محمود · الملك العادل'); s=s.replace('_pin("s13", "@أكمله")','_pin("s13", "@لكنه")').replace('zengi','nuraldin')
rep('تلاوة الشيخ ناصر القطامي (CC BY)','تلاوة الشيخ محمد اللحيدان (CC BY)'); rep('youtube.com/@Alqtami','youtube.com/@Alluhaydan')
open('build.py','w').write(s)
