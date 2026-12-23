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
"s01":[V("ai_seville"),V("p197492","@كان"),V("p184475","@يأخذ"),V("p31925","@فعبر"),V("ai_strait","@هذه")],
"TITLE":['("v", "p178722", 1)'],
"s02":['("dive", 3.5)',V("p69307","@خرج"),V("p7612","@واستناب"),V("p201779","@ويصفه"),V("p16138","@كثير"),V("ai_marrakush","@واختطّ"),V("ai_marrakush2","@واشترى")],
"s03":[V("p130877"),M("tulaytula",None,1.6,"@وكان"),V("ai_palace","@فتأخّرت"),V("p280932","@فغضب"),V("ai_seville2","@فردّه")],
"s04":[V("p146323"),V("ai_paper","@وكتب"),V("p16453","@واشتدّ"),V("ai_paper2","@فقلب"),V("ai_palace2","@وسأنظر"),M("marrakush",None,1.6,"@الجيوش")],
"s05":[V("p225519"),V("p120441","@إن"),V("p83880","@اليقين"),V("ai_strait2","@أدع")],
"s06":[X("ubur"),V("p172597","@وخرج#1"),V("p139355","@فبرز")],
"s07":[M("batalyaws","ishbiliya",1.7),V("ai_camp","@غدًا"),V("p37724","@فقال"),V("ai_camp2","@وباتوا")],
"s08":[V("p141825"),V("p184008","@كان"),V("p178710","@وفي#1")],
"s08q":[V("p184481"),V("p129822"),V("p98150")],
"s09":[X("sadma"),V("p273289","@وعُقرت"),V("ai_courtyard","@وتذكّر"),V("p3927","@فقال")],
"s10":[X("tubul"),M("tulaytula","zallaqa",1.6,"@ولما")],
"s11":[V("p258799"),V("p111508","@واختلف"),V("p214576","@وكتب"),V("p178707","@وكان")],
"s12":[V("ai_courtyard2"),V("p91064","@وكان"),V("p169436","@فقال")],
"s13":[M("ishbiliya","marrakush",1.3),V("ai_cell","@وأخذ"),V("ai_cell2","@وصدق")],
"s14":[V("p182190"),V("p201308","@الأندلس")],
}
block('PLAN = {','\n}\n','PLAN = {\n'+''.join(f' "{k}": [{", ".join(v)}],\n' for k,v in P.items())+'}\n')
A={k:("wind_light",.07) for k in P if k!="s08q"}
A.update(TITLE=("wind_light",.20),CREDITS=("wind_light",.19),s03=("birds",.05),s06=("sea",.06),s12=("birds",.05))
block('AMB_SEC = {','\n}\n','AMB_SEC = {\n'+''.join(f' "{k}": [("{n}", {v})],\n' for k,(n,v) in A.items())+'}\n')
rep('نور الدين محمود</div><div class="ti-rule">','يوسف بن تاشفين</div><div class="ti-rule">'); rep('<div class="ti-sub">الملك العادل','<div class="ti-sub">الزلّاقة')
block('LBL = {','}\n','LBL = {"marrakush": ("مراكش", ""), "jazira": ("الجزيرة الخضراء", ""), "ishbiliya": ("إشبيلية", ""), "batalyaws": ("بطليوس", ""), "zallaqa": ("الزلّاقة", ""), "tulaytula": ("طليطلة", ""), "qurtuba": ("قرطبة", ""), "sabta": ("سبتة", "")}\n')
N="صفة جزيرة الأندلس للحميري"
Q=[("s01","رعي","كان","«رعي الجمال خيرٌ من رعي الخنازير»",N),
("s04","قرأت",None,"«قرأت كتابك، وفهمت خيلاءك وإعجابك، وسأنظر لك في مراوح من الجلود اللمطية، في أيدي الجيوش المرابطية»",N),
("s05","فلأيّ","ثم","«فلأيّ شيءٍ أدع ما يُرضي الله، وآتي ما يسخطه؟»",N),
("s09","ذكرت",None,"«ذكرتُ شُخيصك تحت العجاج .. فلم يَثنني ذكرُه للفرار»",N)]
block('QUOTES = [\n','\n]\n','QUOTES = [\n'+''.join(f'    {q!r},\n' for q in Q)+']\n')
K=[("s02","خمسٍ",0,"٤٦٥هـ","بناء مراكش"),("s11","سنة",0,"٤٧٩هـ","يوم الزلّاقة")]
block('KINETIC = [\n','\n]\n','KINETIC = [\n'+''.join(f'    {k!r},\n' for k in K)+']\n')
rep('توفّي سنة ٥٦٩ للهجرة</div>','الزلّاقة، سنة ٤٧٩ للهجرة</div>'); rep('<div class="ti-name">نور الدين محمود</div></div></div>','<div class="ti-name">يوسف بن تاشفين</div></div></div>')
s=re.sub(r'sec\("المراجع التاريخية", \[.*?\]\)','sec("المراجع التاريخية", ["صفة جزيرة الأندلس، للحميري", "سير أعلام النبلاء، للذهبي"])',s)
rep('نور الدين محمود · الملك العادل','يوسف بن تاشفين · الزلّاقة'); rep('= win("s13")','= win("s14")'); rep('_pin("s13", "@لكنه")','_pin("s14", "@ذلك")'); s=s.replace('nuraldin','zallaqa')
# reciter stays Al-Luhaydan (base build)
open('build.py','w').write(s)
