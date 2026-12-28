EN='Ibn Majid'
M={'julfar':'[("julfar", None, 2.6)]','hind':'[("julfar", None, 1.9), ("calicut", "julfar", 2.0)]','gama':'[("malindi", None, 1.9), ("calicut", "malindi", 1.9)]','guj':'[("gujarat", None, 2.3)]'}
P={
"s01":"ai_laylsafina p6435@ضوء ai_kamal@يرفع ai_kamal2@ويشدّ ai_laylsafina2@ثم ai_muqaddam@لكنّ",
"TITLE":"p10715",
"s02":"dive m:julfar@وُلد ai_julfar@اليوم ai_bina@أبوه ai_bayt@وقد ai_julfar2@وأن ai_ghurub@السابعة",
"s03":"ai_mina m:hind@المحيط p201422@تنقلب ai_malabar@تحملك ai_asifa@فمن p30842@أو ai_mina2@أوّل",
"s04":"ai_kamal_b t:qutb@ينظر ai_kamal2_b@ولكلّ ai_muqaddam2@فيسير p92563@يلزم p273456@حتى#1",
"s05":"t:akhnan ai_laylsafina_b@فكان ai_sahil@شوارع ai_sath@المعلّم ai_muqaddam_b@عرف",
"s06":"p42638 ai_rakid@تسكن ai_rakid2@ماءٍ p207755@وفي p280985@ركب",
"s06q":"p28262/12 p366850/13",
"s07":"ai_ibra ai_kitab@وكتب ai_huqqa@تركيب ai_ibra2@ولنا ai_huqqa2@والحُقّة ai_sath2@فصارت ai_asifa2@الليلة",
"s08":"ai_kitab2 ai_maktab@سمّاه p148100@منازل p76437@والشِّعاب ai_sahil2@والموانئ p42894@وراء ai_bina2@جرّب",
"s09":"ai_maktab2 ai_balad@كثيرٌ ai_balad2@والكتاب p131620@الموزون ai_malabar2@فكانت p145927@حفظها",
"s10":"ai_afranj m:gama@فاسكو ai_kitab_b@حكايةٌ ai_afranj2@سافروا m:guj@كُجرات ai_bayt2@يومها ai_maktab_b@وكتب ai_afranj_b@ولم p36589@لذلك",
"s11":"ai_bina_b ai_asatil@أمير ai_asatil2@إلى ai_kitab2_b@وبنى ai_asifa_b@ورأى",
"s12":"ai_julfar_b ai_maktab2_b@لكنّ ai_laylsafina2_b@والنجوم ai_ghurub_b@يملك ai_kamal3@لوحٌ ai_sath2_b@وعلمُ",
}
f=(.02,.02,.96)
G={n:(n,f) for n in 'kamal laylsafina ghurub sath julfar bayt bina mina ibra balad malabar sahil afranj rakid asatil asifa muqaddam'.split()}
G|={'kamal2':('kamal',(.3,.35,.55)),'kamal3':('kamal',(.2,.15,.75)),'laylsafina2':('laylsafina',(.22,.12,.6)),'julfar2':('julfar',(.0,.1,.6)),'mina2':('mina',(.02,.2,.6)),'muqaddam2':('muqaddam',(.3,.15,.62)),'rakid2':('rakid',(.25,.35,.6)),'ibra2':('ibra',(.12,.2,.65)),
'kitab':('kitab',(.03,.28,.62)),'kitab2':('kitab',(.12,.42,.5)),'huqqa':('huqqa',(.16,.22,.6)),'huqqa2':('huqqa',(.27,.28,.46)),'sath2':('sath',(.3,.3,.6)),'asifa2':('asifa',(.4,.15,.55)),'maktab':('maktab',(.03,.18,.66)),'maktab2':('maktab',(.03,.45,.5)),'sahil2':('sahil',(.0,.35,.6)),
'bina2':('bina',(.1,.1,.6)),'balad2':('balad',(.15,.35,.6)),'malabar2':('malabar',(.35,.12,.6)),'afranj2':('afranj',(.25,.25,.6)),'bayt2':('bayt',(.05,.02,.6)),'asatil2':('asatil',(.1,.2,.6))}
CLIPS={'42638':(1,(.42,0,.56)),'42894':(1,(0,0,.78)),'28262':(1,(.25,0,.74),14),'366850':(1,None,15),'6435':(0,None)}
FOCUS={'ai_kamal':.5,'ai_kamal_b':.5,'ai_laylsafina':.48,'ai_laylsafina_b':.48,'ai_rakid':.52,'ai_huqqa':.5,'ai_mina':.28,'ai_afranj2':.88,'ai_bayt':.25,'ai_bayt2':.3,'ai_ghurub':.5,'ai_ghurub_b':.5,'ai_muqaddam':.35,'ai_muqaddam_b':.35,'ai_asifa':.62,'ai_asifa_b':.62,'ai_julfar':.65,'ai_julfar_b':.65,'ai_afranj':.65,'ai_afranj_b':.65,'p148100':.35,'p42894':.55,'p273456':.55,'p131620':.6,'p6435':.5}
LBL={"julfar":"جلفار","calicut":"قاليقوط","malindi":"ماليندي","gujarat":"كُجرات"};ABOVE=["julfar"]
AMB={"s01":("sea",.05),"s02":("sea",.04),"s03":("wind_light",.05),"s04":("sea",.04),"s05":("sea",.04),"s06":("sea",.04),"s07":("sea",.04),"s08":("sea",.04),"s09":("sea",.05),"s10":("wind_light",.04),"s11":("sea",.04),"s12":("sea",.05),"TITLE":("sea",.12),"CREDITS":("sea",.12)}
TI=('ابن ماجد','أسد البحار')
QUOTES=[('s02','نادرةً','وفي','«كان نادرةً في ذلك البحر، واستفاد منه والدي»','ابن ماجد عن جدّه · الفوائد'),('s07','ومن','والحُقّة','«ومن اختراعنا في علم البحر تركيب مغناطيسٍ على الحُقّة بنفسه، ولنا فيه حكمةٌ كبيرةٌ لم تودع في كتاب»','ابن ماجد · الفوائد')]
KIN=[('s02','السابعة',0,'١٧ سنة','أول سفينةٍ يقودها'),('s09','أربعين',0,'~ ٤٠ عملًا','أكثرها شعر'),('s10','السبعين',0,'١٤٩٨م','رحلة فاسكو دا غاما')]
END=('وعلمُ','ابن ماجد','لوحٌ من خشب، وعلمُ ثلاثة أجيال')
REFS=["الفوائد في أصول علم البحر والقواعد، لابن ماجد","المحيط، لسيدي علي ريّس","G. R. Tibbetts: Arab Navigation in the Indian Ocean"]
HEAD='ابن ماجد · أسد البحار'
RECITER=('محمد اللحيدان','Alluhaydan')
