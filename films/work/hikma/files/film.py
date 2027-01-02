EN='The House of Wisdom'
M={'rum':'[("baghdad", None, 1.7), ("rum", "baghdad", 1.7)]','hira':'[("hira", None, 2.2), ("baghdad", "hira", 2.2)]','bahth':'[("jazira", "baghdad", 1.9), ("quds", "jazira", 1.9), ("iskandariyya", "quds", 1.8)]','tulaytula':'[("tulaytula", "baghdad", 1.3)]'}
P={
"s01":"ai_mizan ai_mizan2@كتابٌ ai_mizan3@وفي ai_mizan_b@يوضع ai_maktab@ثم ai_khizana@هكذا ai_madina@فأيّ",
"TITLE":"p215493",
"s02":"dive ai_madina3@المنصور ai_khizana2@وكانت ai_maktab2@ينقل ai_madina2@ثم ai_khizana_b@الذي ai_sunduq2@كان",
"s03":"ai_makhda ai_makhda2@فهابه p179346@الحسن p2179@الشرع p380180@الجمهور ai_makhda_b@ويقول ai_khizana2_b@أوكد",
"s04":"ai_maktab_b m:rum@ملك ai_bab@فامتنع ai_qafila@وخرج p170907@وابن ai_sunduq_b@فأخذوا ai_qafila2@وأمرهم",
"s05":"m:hira ai_tibb@يدرس ai_tibb2@فضاق ai_atba@وأمر ai_atba2@وخرج p233907@ثم",
"s06":"ai_marid ai_marid2@فرأى p53645@وينشد ai_marid_b@فعرفه ai_maktab3@كان ai_atba_b@وطلب",
"s07":"ai_maktab3_b ai_tibb_b@فقرأها ai_atba2_b@فقيل ai_tibb2_b@فلم t:lughat@وصار ai_khizana3@وفي",
"s07q":"p79804/12 p152816/12",
"s08":"ai_maktab4 ai_naqis@يحكي m:bahth@فطاف ai_naqis2@فلم t:nusakh@وكان",
"s09":"ai_mizan3_b ai_khizana3_b@كان ai_mizan2_b@نحو ai_raml@ونقل ai_sunduq2_b@ثم",
"s10":"ai_khizana4 ai_maktab4_b@قرأ ai_raml_b@ثم ai_khizana4_b@هنا ai_madina2_b@بل",
"s11":"ai_samm p123887@إني ai_habs@فحبسه ai_samm2@ثم ai_habs_b@فأعاد ai_samm_b@إنما p128124@الذي p80414@الدين",
"s12":"ai_madina3_b p33068@لا ai_madina_b@وصفًا ai_sunduq3@إنما ai_khizana5@أكان ai_sunduq3_b@أما",
"s13":"p204604 m:tulaytula@من ai_naqis_b@وكتبٌ ai_maktab2_b@لأن ai_mizan4@ذهب ai_mizan4_b@ولا ai_mizan5@وبقيت",
}
f=(.0,.0,1);g=(.035,.03,.945)
G={n:(n,f) for n in 'mizan khizana maktab sunduq madina bab qafila samm naqis raml'.split()}|{n:(n,g) for n in 'tibb atba marid habs'.split()}
G|={'makhda':('makhda',(.38,.0,.6)),'makhda2':('makhda',(.55,.02,.42)),'mizan2':('mizan',(.1,.12,.5)),'mizan3':('mizan',(.5,.3,.48)),'mizan4':('mizan',(.55,.45,.36)),'mizan5':('mizan',(.12,.25,.4)),'khizana2':('khizana',(.0,.3,.55)),'khizana3':('khizana',(.2,.35,.6)),'khizana4':('khizana',(.5,.25,.5)),'khizana5':('khizana',(.25,.1,.5)),'maktab2':('maktab',(.35,.1,.55)),'maktab3':('maktab',(.02,.15,.55)),'maktab4':('maktab',(.2,.3,.6)),'sunduq2':('sunduq',(.1,.15,.6)),'sunduq3':('sunduq',(.35,.2,.55)),'madina2':('madina',(.15,.3,.65)),'madina3':('madina',(.3,.2,.5)),'qafila2':('qafila',(.1,.3,.6)),'tibb2':('tibb',(.3,.35,.6)),'atba2':('atba',(.25,.4,.55)),'marid2':('marid',(.5,.05,.47)),'habs2':('habs',(.25,.3,.55)),'samm2':('samm',(.3,.25,.45)),'naqis2':('naqis',(.2,.3,.6)),'raml2':('raml',(.15,.3,.6))};del G['raml2']
CLIPS={'215493':(1,None),'152816':(1,(.06,.0,.84),14),'79804':(1,None,14),'170907':(3,(.08,.0,.78)),'2179':(4,(.0,.38,.5)),'380180':(3,(.18,.0,.68)),'53645':(4,(.05,.3,.6)),'204604':(1,None),'128124':(1,None),'33068':(4,(.0,.05,.8))}
FOCUS={'p170907':.3,'p79804':.35,'p152816':.55,'p128124':.5,'p53645':.5,'p215493':.75,'ai_mizan':.6,'ai_mizan_b':.5,'ai_mizan2':.4,'ai_mizan3':.5,'ai_mizan5':.4,'ai_madina':.5,'ai_madina_b':.5,'ai_maktab':.5,'ai_sunduq':.55,'ai_sunduq_b':.5,'ai_samm':.5,'ai_samm_b':.5,'ai_bab':.5,'ai_qafila':.35,'ai_atba':.4,'ai_atba_b':.4,'ai_marid':.4,'ai_marid_b':.35,'ai_tibb':.35,'ai_tibb_b':.35,'ai_makhda':.65,'ai_makhda_b':.65,'ai_naqis':.45,'ai_naqis_b':.5,'ai_raml':.5,'ai_raml_b':.5}
LBL={"baghdad":"بغداد","hira":"الحيرة","rum":"القسطنطينية","iskandariyya":"الإسكندرية","dimashq":"دمشق","quds":"فلسطين","jazira":"الجزيرة","tulaytula":"طليطلة"};ABOVE=["baghdad","jazira","rum"]
AMB={"s01":("wind_light",.03),"s02":("birds",.04),"s03":("crickets",.05),"s04":("wind_light",.05),"s05":("wind_light",.04),"s06":("wind_light",.03),"s07":("birds",.04),"s08":("wind_light",.04),"s09":("birds",.03),"s10":("birds",.04),"s11":("wind_light",.03),"s12":("wind_light",.04),"s13":("sea",.05),"TITLE":("sea",.10),"CREDITS":("birds",.12)}
TI=('بيت الحكمة','حين تُرجم العالم')
QUOTES=[('s03','حسن','قال#3','«قال: ما الحسن؟ قال: ما حسُن في العقل»','منام المأمون · الفهرست لابن النديم'),('s11','إني','فحبسه','«إني لم أتعلّم إلا الأدوية النافعة»','حنين بن إسحاق · عيون الأنباء'),('s11','شيئان',99,'«شيئان: الدين والصناعة»','حنين بن إسحاق · عيون الأنباء')]
KIN=[('s09','خمسمئة',0,'٥٠٠ دينار','كلّ شهرٍ للمترجمين')]
END=('وبقيت','بيت الحكمة','ذهب الذهب، وبقي الكتاب')
REFS=["الفهرست، لابن النديم","عيون الأنباء في طبقات الأطباء، لابن أبي أصيبعة","رسالة حنين بن إسحاق في ما تُرجم من كتب جالينوس"]
HEAD='بيت الحكمة · حين تُرجم العالم'
RECITER=('محمد اللحيدان','Alluhaydan')
