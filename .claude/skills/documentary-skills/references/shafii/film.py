EN='Al-Shafii'
M={'gm':'[("ghazza", None, 1.9), ("makkah", "ghazza", 1.9)]','madinah':'[("makkah", None, 2.0), ("madinah", "makkah", 2.2)]','baghdad':'[("baghdad", None, 2.0)]','hijaz':'[("madinah", None, 1.9), ("baghdad", None, 1.9)]','misr':'[("baghdad", None, 1.9), ("misr", "baghdad", 1.9)]','qadim':'[("baghdad", None, 2.0), ("misr", None, 2.0)]'}
P={
"s01":"ai_bayt ai_kuttab@أجرة ai_izam@فيجمع ai_izam2@الحديث ai_awraq@الديوان ai_baghdad@هذا ai_fustat@علماء",
"TITLE":"p86164",
"s02":"dive ai_ghazza@غزّة p13622@ومات ai_ghazza2@قريش m:gm@فحملته p248445@الطريق",
"s03":"ai_kuttab2 ai_qaws@يحبّ t:hadaf@يصيب p69320@وظلّ ai_majlis@وذكر ai_hadaf@فقال",
"s04":"ai_awraq2 ai_khayma@خالط p142399@أشعارهم ai_khayma2@الأصمعي ai_darb@وفي ai_kuttab_b@ويُروى ai_darb2@أفتِ",
"s05":"m:madinah p82193@مالك ai_muwatta@كتابه ai_masjid@فقال ai_masjid2@فقرأ ai_muwatta2@أعده p10427@فأعجبه",
"s06":"ai_izam_b ai_darb2_b@ثم p74490@والقرآن ai_muwatta_b@بل p168829@الله",
"s06q":"p132146/11 p130866/12",
"s07":"m:baghdad ai_baghdad2@الحسن ai_himl@يملأ ai_himl2@وأنفق ai_maktab@يتدبّرها m:hijaz@هكذا",
"s08":"ai_risala ai_risala2@يطلب ai_maktab2@فكتب ai_maktab_b@وهي ai_awraq_b@كيف p11111@قال",
"s09":"ai_majlis2 ai_majlis_b@لكنه ai_sahn@ويحكي p220758@افترقا ai_sahn2@فلقيه ai_darb_b@ألا",
"s10":"t:layl ai_fustat2@المال ai_risala_b@بقّالٌ ai_fustat3@أعطه ai_risala2_b@عشرة ai_bayt2@وأخذ",
"s11":"m:misr ai_fustat_b@وأقام ai_maktab2_b@أعاد ai_muwatta2_b@دليلٌ m:qadim@قوله ai_sahn_b@وكان",
"s12":"ai_ghurfa ai_ghurfa2@فرفع ai_fustat2_b@ولإخواني p31180@ومات ai_hilal@وانصرف",
"s13":"ai_baghdad_b ai_majlis2_b@سأله p203511@كالشمس p84577@أمّا ai_awraq2_b@وددت ai_izam2_b@ولم ai_sahn2_b@كلّ",
}
f=(.02,.02,.96)
G={n:(n,f) for n in 'ghazza darb bayt kuttab qaws hadaf khayma masjid muwatta himl baghdad majlis maktab risala fustat sahn hilal'.split()}
G|={'izam':('izam',(.0,.0,1)),'izam2':('izam',(.25,.1,.7)),'awraq':('awraq',(.12,.2,.8)),'awraq2':('awraq',(.25,.36,.6)),'ghazza2':('ghazza',(.0,.3,.6)),'bayt2':('bayt',(.22,.35,.6)),'kuttab2':('kuttab',(.15,.3,.6)),'khayma2':('khayma',(.2,.35,.6)),'darb2':('darb',(.15,.02,.6)),'masjid2':('masjid',(.35,.1,.6)),'muwatta2':('muwatta',(.25,.25,.6)),
'baghdad2':('baghdad',(.2,.05,.6)),'himl2':('himl',(.08,.3,.6)),'maktab2':('maktab',(.25,.35,.55)),'risala2':('risala',(.1,.2,.65)),'majlis2':('majlis',(.2,.25,.6)),'sahn2':('sahn',(.0,.2,.6)),'fustat2':('fustat',(.0,.05,.6)),'fustat3':('fustat',(.3,.3,.6)),'ghurfa':('ghurfa',(.02,.02,.96)),'ghurfa2':('ghurfa',(.02,.0,.6))}
CLIPS={'13622':(1,(.0,.22,.62)),'11111':(1,(.0,.0,.72)),'31180':(.4,(.06,.07,.86)),'82193':(0,(.1,.3,.7)),'69320':(1,(.0,.05,.7)),'248445':(.3,None),'132146':(0,None,13),'130866':(4,None,14),'203511':(1,None),'10427':(2,None),'74490':(.5,None),'220758':(1,None),'86164':(.5,None)}
FOCUS={'ai_qaws':.45,'ai_hadaf':.72,'ai_baghdad':.5,'ai_himl':.5,'ai_ghurfa':.55,'ai_ghurfa2':.28,'ai_risala':.45,'ai_majlis':.5,'ai_muwatta':.55,'ai_muwatta_b':.55,'ai_hilal':.5,'ai_ghazza':.6,'ai_fustat':.6,'ai_awraq':.45,'p203511':.55,'p248445':.45,'ai_maktab':.4,'ai_maktab_b':.4,'p84577':.6,'p82193':.5,'p130866':.45,'ai_izam':.62,'ai_izam_b':.62,'ai_izam2':.55,'ai_izam2_b':.55,'ai_masjid':.6}
LBL={"ghazza":"غزّة","makkah":"مكة","madinah":"المدينة","baghdad":"بغداد","misr":"مصر"};ABOVE=["makkah","madinah","baghdad"]
AMB={"s01":("wind_light",.04),"s02":("sea",.04),"s03":("wind_light",.05),"s04":("wind_light",.05),"s05":("birds",.04),"s06":("birds",.03),"s07":("birds",.04),"s08":("crickets",.04),"s09":("birds",.04),"s10":("crickets",.05),"s11":("birds",.04),"s12":("wind_light",.03),"s13":("birds",.04),"TITLE":("wind_light",.12),"CREDITS":("birds",.12)}
TI=('الإمام الشافعي','ناصر السنّة')
QUOTES=[('s03','أنت',27.4,'«أنت والله في العلم أكبر منك في الرمي»','عمرو بن سوّاد للشافعي · سير أعلام النبلاء'),('s09','ألا',23.0,'«ألا يستقيم أن نكون إخوانًا، وإن لم نتّفق في مسألة؟»','الشافعي ليونس الصدفي · سير أعلام النبلاء'),('s13','وددت','ولم','«وددت أن الناس تعلّموا هذا العلم، على أن لا يُنسب إليّ منه شيء»','الشافعي · سير أعلام النبلاء')]
KIN=[('s02','خمسين',0,'١٥٠هـ','مولده في غزّة'),('s07','ستّين',0,'٦٠ دينارًا','ثمن الكتب التي تدبّرها'),('s12','أربعٍ',0,'٢٠٤هـ','وفاته في مصر')]
END=('كلمتان','الإمام الشافعي','كتب على العظام، فبقي علمه')
REFS=["سير أعلام النبلاء، للذهبي","الرسالة، للشافعي","مناقب الشافعي، للبيهقي"]
HEAD='الإمام الشافعي · ناصر السنّة'
RECITER=('محمد اللحيدان','Alluhaydan')
