EN='Al-Bukhari'
M={'bukhara':'[("bukhara", None, 2.2)]','hajj':'[("bukhara", None, 1.7), ("makkah", "bukhara", 1.9)]','r1':'[("makkah", None, 1.9), ("basra", "makkah", 1.9)]','r2':'[("dimashq", "basra", 1.9), ("misr", "dimashq", 1.9)]','r3':'[("kufa", None, 2.4), ("baghdad", "kufa", 2.4)]','khartank':'[("samarkand", None, 2.4)]'}
P={
"s01":"ai_masjid ai_majlis@عشرة ai_dafatir@خلطوها ai_bukhara@جاء ai_majlis2@ويسمع p47226@فظنّ ai_kitab@التفت",
"TITLE":"p110286",
"s02":"dive m:bukhara@وراء ai_sunduq@وكان ai_fina@مات",
"s03":"ai_kitab2 ai_fina2@عن ai_ghurfa@فكانت p182058@حتى ai_ghurfa2@لكنّ p190444@قال",
"s03q":"p78883/14 p157137/14 p5747/14",
"s04":"ai_kuttab ai_bukhara2@وكان ai_dafatir2@فأخطأ ai_sunduq2@دخل ai_fina_b@خرج ai_kuttab2@القلم",
"s05":"p57 m:hajj@إلى ai_rihal@وبقي ai_madina@المدينة ai_katib@يصنّف p29238@الليالي ai_katib2@يحفظ",
"s06":"p81700 m:r1@بالحجاز m:r2@والشام m:r3@يحصي ai_majlis3_b@ولقي p329281@نفد p110253@نبات ai_tariq@اليوم ai_surra@فناوله",
"s07":"ai_basra ai_masjid2@وأصحابه ai_basra2@فلمّا ai_dafatir_b@فأخرجوا ai_majlis_b@فقرأها ai_katib_b@يصحّحون p135447@سألهم",
"s08":"ai_masjid_b ai_majlis2_b@فرغ t:isnad@وهو ai_raff2@وحكى ai_kitab_b@فأقرّ",
"s09":"ai_rihal_b ai_ghurfa2_b@ويبيتان ai_siraj@فيراه p105828@يقدح ai_katib2_b@ويراجع ai_fina2_b@وسأله ai_sunduq_b@لا",
"s10":"ai_masjid2_b ai_majlis3@لو ai_dafatir2_b@واختار p228960@وقال ai_raff_b@وترك",
"s11":"ai_bukhara_b ai_surra2@يستقبلونه ai_qala@وأرسل ai_qala2@فقال ai_masjid3@فليحضر ai_tariq2@وأُخرج ai_tariq_b@كيف",
"s12":"ai_qarya m:khartank@قرب ai_ghurfa_b@وسمعه ai_siraj2@اللهم ai_qarya2@فما ai_qabr@ليلة",
"s13":"ai_raff2_b ai_kitab2_b@واليوم ai_tariq2_b@أخرجوه ai_bukhara3@اسم ai_kuttab_b@وكان ai_kuttab2_b@لشيخه",
}
f=(.02,.02,.96)
G={n:(n,f) for n in 'bukhara fina ghurfa kuttab masjid majlis dafatir basra siraj kitab surra qala qarya qabr madina katib'.split()}
G|={'bukhara2':('bukhara',(.0,.3,.6)),'bukhara3':('bukhara',(.38,.05,.6)),'fina2':('fina',(.38,.3,.6)),'ghurfa2':('ghurfa',(.4,.12,.58)),'kuttab2':('kuttab',(.35,.38,.6)),'masjid2':('masjid',(.3,.1,.5)),'masjid3':('masjid',(.0,.35,.6)),'majlis2':('majlis',(.22,.1,.55)),'majlis3':('majlis',(.05,.38,.6)),'dafatir2':('dafatir',(.1,.3,.6)),'basra2':('basra',(.0,.1,.6)),
'siraj2':('siraj',(.12,.25,.55)),'kitab2':('kitab',(.15,.05,.7)),'surra2':('surra',(.15,.25,.6)),'rihal':('rihal',(.36,.2,.62)),'rihal2':('rihal',(.42,.02,.56)),'qala2':('qala',(.15,.1,.55)),'tariq':('tariq',(.02,.02,.6)),'tariq2':('tariq',(.03,.2,.75)),'qarya2':('qarya',(.0,.05,.6)),'katib2':('katib',(.1,.3,.6)),'sunduq':('sunduq',(.24,.18,.74)),'sunduq2':('sunduq',(.28,.35,.55)),'raff':('raff',(.08,.2,.7)),'raff2':('raff',(.12,.28,.52))}
CLIPS={'116406':(6,(.1,.2,.8)),'29238':(2,None),'57':(1,None),'135447':(.5,(.0,.0,.9)),'157137':(20,None),'190444':(3,None),'78883':(10,None)}
FOCUS={'ai_rihal':.22,'ai_rihal_b':.22,'ai_tariq2':.3,'ai_tariq2_b':.3,'ai_bukhara_b':.55,'ai_ghurfa2':.72,'ai_ghurfa2_b':.72,'ai_ghurfa':.42,'ai_ghurfa_b':.42,'ai_siraj':.38,'ai_siraj2':.45,'p105828':.2,'ai_dafatir':.35,'ai_dafatir_b':.35,'ai_basra':.6,'ai_basra2':.7,'ai_qala':.4,'ai_qala2':.45,'ai_tariq':.35,'ai_tariq_b':.35,'ai_qabr':.62,'ai_surra':.5,'ai_raff':.45,'ai_raff_b':.45,'ai_bukhara':.55,'ai_katib':.65,'ai_madina':.55,'p157137':.75,'p29238':.55,'p182058':.4,'ai_kuttab':.65}
LBL={"bukhara":"بخارى","samarkand":"سمرقند","baghdad":"بغداد","basra":"البصرة","makkah":"مكة","dimashq":"دمشق","misr":"مصر","kufa":"الكوفة"};ABOVE=["makkah","basra","misr","samarkand"]
AMB={"s01":("wind_light",.04),"s02":("birds",.04),"s03":("crickets",.04),"s04":("birds",.04),"s05":("crickets",.04),"s06":("wind_light",.05),"s07":("birds",.04),"s08":("wind_light",.03),"s09":("crickets",.05),"s10":("birds",.04),"s11":("wind_light",.05),"s12":("crickets",.04),"s13":("birds",.04),"TITLE":("wind_light",.12),"CREDITS":("birds",.12)}
TI=('الإمام البخاري','أمير المؤمنين في الحديث')
QUOTES=[('s09','أعلم',29.9,'«لا أعلم شيئًا أنفع للحفظ من نهمة الرجل، ومداومة النظر»','البخاري · سير أعلام النبلاء'),('s10','وضعت','وترك','«ما وضعت في كتابي الصحيح حديثًا إلا اغتسلت قبل ذلك، وصلّيت ركعتين»','البخاري · سير أعلام النبلاء'),('s11','أذلّ','أراده','«أنا لا أذلّ العلم، ولا أحمله إلى أبواب الناس»','البخاري · سير أعلام النبلاء')]
KIN=[('s06','ألف',0,'+١٠٠٠','رجلٍ من أهل العلم'),('s07','خمسة',0,'+١٥٬٠٠٠','حديثٍ من حفظه'),('s12','ستٍّ',0,'٢٥٦هـ','وفاته ليلة عيد الفطر'),('s13','تسعين',0,'٩٠٬٠٠٠','سامعٍ للكتاب')]
END=('ارجع','الإمام البخاري','ارجع إلى الأصل')
REFS=["سير أعلام النبلاء، للذهبي","هدي الساري، لابن حجر العسقلاني","تاريخ بغداد، للخطيب البغدادي"]
HEAD='الإمام البخاري · أمير المؤمنين في الحديث'
RECITER=('محمد اللحيدان','Alluhaydan')
