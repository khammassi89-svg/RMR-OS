EN='Banu Musa'
M={'marw':'[("marw", None, 2.2)]','harran':'[("harran", None, 2.4)]','hb':'[("harran", None, 2.0), ("baghdad", "harran", 2.1)]','sinjar':'[("baghdad", None, 2.0), ("sinjar", "baghdad", 2.3)]','kufa':'[("sinjar", None, 2.0), ("kufa", "sinjar", 2.2)]'}
P={
"s01":"ai_wataddayl p51777@نجم ai_habl@يدقّ ai_watad@ويمشي ai_awtad@ووتدٌ p73422@يريد",
"TITLE":"p370446",
"s02":"dive ai_tariq@يُروى ai_wataddayl2@وتعلّم m:marw@خراسان ai_wisada@صغار ai_baghdad@رجلًا ai_maktaba@أدخلهم ai_sunduq@الأمم",
"s03":"ai_wisada2 ai_wataddayl_b@فتح ai_dar@أكبرهم ai_rafoof@وأحبّ ai_sammam@صنع ai_maktaba2@الحسن ai_sunduq2@وقّعوا",
"s04":"ai_dinar p158405@أرسلوا ai_dinar2@ودفعوا m:harran@عودته ai_tariq2@رجلًا m:hb@فأخذه ai_dar2@وعلّمه ai_wisada_b@علماء",
"s05":"ai_maktaba_b ai_awtad2@وفي p218991@الدابّة p126788@ترفع p370442@إلى#2 p3167@الأرض#1",
"s05q":"p77075/11 p37661/12",
"s06":"ai_maktaba2_b ai_baghdad2@أربعةٌ ai_habl2@وأمر m:sinjar@مستوية ai_watad2@ومدّوا ai_wataddayl2_b@ارتفع",
"s07":"ai_awtad_b ai_watad_b@وعادوا t:daraja@المسافة m:kufa@ثم#1 ai_habl_b@فتوافق",
"s08":"ai_rafoof2 ai_tirs@سمّاه ai_ibriq@إبريقٌ ai_misbah@ومصباحٌ ai_nafura@ونافورةٌ ai_sunduq2_b@وقد",
"s09":"ai_ibriq2 t:awwama@وضعوا ai_sammam2@يحرّك p102916@وهذه p105468@يمتلئ",
"s10":"ai_zamr p3573@ماءٌ ai_ustuwana@وأسطوانةٌ ai_ustuwana2@ترفع ai_zamr2@غيّر p94004@ويرى",
"s11":"ai_baghdad_b ai_dar_b@وقد p228306@كانوا ai_misbah2@وفيهم p277596@أكبرهم",
"s12":"ai_tirs2 ai_latin@ونُقل ai_maktaba3@ثلاثة#1 ai_wataddayl3@وحين ai_habl2_b@حبلٌ ai_sunduq3@يكتب",
}
f=(.02,.02,.96)
G={n:(n,f) for n in 'watad wataddayl habl awtad baghdad maktaba dar ibriq misbah nafura sammam zamr ustuwana rafoof tirs dinar tariq latin'.split()}
G|={'watad2':('watad',(.25,.25,.6)),'wataddayl2':('wataddayl',(.35,.0,.6)),'wataddayl3':('wataddayl',(.2,.2,.6)),'habl2':('habl',(.12,.2,.6)),'awtad2':('awtad',(.05,.35,.6)),'baghdad2':('baghdad',(.0,.05,.6)),'maktaba2':('maktaba',(.0,.2,.6)),'maktaba3':('maktaba',(.38,.05,.6)),'dar2':('dar',(.2,.35,.6)),
'wisada':('wisada',(.02,.42,.56)),'wisada2':('wisada',(.12,.48,.46)),'sunduq':('sunduq',(.02,.1,.8)),'sunduq2':('sunduq',(.12,.2,.55)),'sunduq3':('sunduq',(.2,.3,.6)),'rafoof2':('rafoof',(.02,.2,.6)),'sammam2':('sammam',(.18,.2,.5)),'dinar2':('dinar',(.22,.35,.5)),'tariq2':('tariq',(.1,.0,.7)),
'ibriq2':('ibriq',(.3,.02,.6)),'misbah2':('misbah',(.2,.2,.6)),'nafura2':('nafura',(.2,.02,.6)),'zamr2':('zamr',(.1,.35,.6)),'ustuwana2':('ustuwana',(.3,.3,.6)),'tirs2':('tirs',(.05,.2,.6))}
CLIPS={'126788':(1,(.55,0,.44)),'370442':(1,(.38,.3,.6)),'158405':(1,(.2,.35,.6)),'3167':(1,None),'77075':(1,None,14),'37661':(1,None,15)}
FOCUS={'ai_watad':.4,'ai_watad_b':.4,'ai_watad2':.3,'ai_wataddayl':.4,'ai_wataddayl_b':.4,'ai_wataddayl2':.5,'ai_baghdad':.25,'ai_baghdad_b':.25,'ai_baghdad2':.35,'ai_tariq':.55,'ai_misbah':.45,'ai_ibriq':.5,'ai_ibriq2':.55,'ai_latin':.65,'ai_tirs':.6,'ai_zamr':.4,'ai_dinar':.5,'p102916':.45,'p94004':.6,'p218991':.4,'p105468':.7,'p228306':.8,'p126788':.5}
LBL={"sinjar":"سنجار","baghdad":"بغداد","kufa":"الكوفة","harran":"حرّان","marw":"مرو"};ABOVE=["sinjar","harran","marw"]
AMB={"s01":("wind_light",.05),"s02":("birds",.04),"s03":("birds",.04),"s04":("wind_light",.04),"s05":("birds",.04),"s06":("wind_light",.05),"s07":("wind_light",.04),"s08":("birds",.04),"s09":("birds",.03),"s10":("birds",.04),"s11":("wind_light",.04),"s12":("birds",.04),"TITLE":("wind_light",.12),"CREDITS":("birds",.12)}
TI=('بنو موسى','الإخوة الثلاثة')
QUOTES=[('s08','وجدته',26.6,'«وجدته من أحسن الكتب وأمتعها»','ابن خلّكان عن كتاب الحيل · وفيات الأعيان')]
KIN=[('s04','خمسمئة',0,'٥٠٠ دينار','في الشهر للمترجمين'),('s07','ستةً',0,'٦٦⅔ ميلًا','طول الدرجة الواحدة'),('s07','أربعةٌ',0,'٢٤٬٠٠٠ ميل','محيط الأرض'),('s11','تسعٍ',0,'٢٥٩هـ','وفاة محمد بن موسى')]
END=('يكتب','بنو موسى','ثلاثة إخوة، واسمٌ واحد')
REFS=["وفيات الأعيان، لابن خلّكان","الفهرست، لابن النديم","كتاب الحيل، لبني موسى (ترجمة دونالد هيل)"]
HEAD='بنو موسى · الإخوة الثلاثة'
RECITER=('محمد اللحيدان','Alluhaydan')
