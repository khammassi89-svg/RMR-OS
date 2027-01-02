EN='Malik ibn Anas'
M={'rihla':'[("misr", None, 1.7), ("baghdad", None, 1.7), ("qurtuba", None, 1.6)]','makkah':'[("madinah", None, 2.1), ("makkah", "madinah", 2.2)]','baghdad':'[("madinah", None, 1.9), ("baghdad", "madinah", 1.8)]','gharb':'[("fas", None, 1.6), ("qurtuba", "fas", 1.8), ("timbuktu", "fas", 1.5)]'}
P={
"s01":"p112039 ai_madina@المدينة ai_sawt@ضُرب ai_zuqaq@أرادوا ai_rahl@فرفع ai_masjid@ومن ai_khayma@وبعد ai_ghurfa@ويجلسون",
"TITLE":"p377313",
"s02":"dive p1435@العام ai_kutub@وكان ai_zuqaq2@وفي ai_daraj@فينزل ai_daraj2@ويقف ai_masjid2@صبيٌّ",
"s03":"ai_madina2 p188134@فحدّثهم ai_masjid3@ومن ai_alwah@أرأيتم ai_kutub2@ها ai_ghurfa2@فسرد p396401@كنت",
"s04":"p152866 ai_alwah2@أفتيت ai_masjid_b@ثم ai_majlis@وكان ai_majlis2@تطيّب ai_ghurfa_b@إجلالًا p12766@ولم",
"s05":"ai_kutub_b ai_ghurfa2_b@من ai_khayma2@ولم ai_sawt2@فضُرب ai_zuqaq_b@لكنّ ai_madina_b@كان ai_rahl_b@فلمّا",
"s06":"ai_kutub3 ai_alwah_b@وكان p128299@إذا ai_kutub2_b@وسأله ai_ghurfa3@لو m:rihla@ورحل",
"s07":"ai_khayma_b ai_ghurfa3_b@وأراد ai_daraj2_b@فبعثا p295266@العلم ai_daraj_b@فذهب p128162@وصار ai_masjid2_b@يُخرج ai_majlis_b@إذا",
"s08":"ai_alwah3 t:ladri@سُئل ai_safar@وجاءه ai_daraj3@أُحسنها ai_safar2@كذا ai_madina3@فإذا p30988@وهذا",
"s08q":"p223038/12 p151267/12",
"s09":"ai_ghurfa4 ai_masjid3_b@ينبغي ai_kutub3_b@وكان t:turs@والجُنّة",
"s10":"ai_khayma3 m:makkah@يُعلّق ai_kutub4@وأيّ ai_madina2_b@لكنّ ai_ghurfa4_b@اختلف ai_alwah3_b@رفض",
"s11":"ai_dinar m:baghdad@ثم ai_madina4@المدينة ai_dinar2@والمال ai_zuqaq2_b@وبقي",
"s12":"ai_daraj3_b ai_majlis2_b@ولمّا p25656@ومات ai_baqi@وصلّى ai_baqi2@ودُفن",
"s13":"m:gharb ai_kutub4_b@وقال ai_alwah4@لو ai_safar_b@تخيّل ai_alwah4_b@فامتلأت ai_madina4_b@وربما",
}
f=(.0,.0,1)
B='zuqaq daraj masjid rahl kutub majlis alwah madina sawt dinar baqi khayma ghurfa safar'.split()
G={n:(n,f) for n in B};G['sawt']=('sawt',(.3,.05,.68));G['majlis']=('majlis',(.2,.15,.8))
G|={'zuqaq2':('zuqaq',(.35,.3,.6)),'daraj2':('daraj',(.28,.4,.5)),'daraj3':('daraj',(.3,.02,.5)),'masjid2':('masjid',(.15,.35,.6)),'masjid3':('masjid',(.55,.1,.45)),'rahl2':('rahl',(.25,.3,.6)),'kutub2':('kutub',(.25,.1,.6)),'kutub3':('kutub',(.3,.3,.45)),'kutub4':('kutub',(.05,.25,.7)),'majlis2':('majlis',(.42,.42,.52)),'alwah2':('alwah',(.35,.35,.55)),'alwah3':('alwah',(.1,.1,.6)),'alwah4':('alwah',(.2,.25,.45)),'madina2':('madina',(.35,.2,.6)),'madina3':('madina',(.0,.35,.6)),'madina4':('madina',(.3,.05,.68)),'sawt2':('sawt',(.38,.3,.5)),'dinar2':('dinar',(.2,.35,.6)),'baqi2':('baqi',(.3,.05,.65)),'khayma2':('khayma',(.0,.35,.6)),'khayma3':('khayma',(.25,.2,.55)),'ghurfa2':('ghurfa',(.35,.4,.6)),'ghurfa3':('ghurfa',(.0,.4,.55)),'ghurfa4':('ghurfa',(.55,.45,.42)),'safar2':('safar',(.25,.2,.6))}
CLIPS={'112039':(1,(.15,.0,.65)),'377313':(1,(.1,.15,.8)),'128299':(1,(.08,.15,.84)),'223038':(1,(.0,.42,.58),14),'151267':(1,None,14),'295266':(.3,(.1,.0,.78)),'30988':(1,None,12),'128162':(1,(.05,.25,.7)),'25656':(1,None),'1435':(2,None)}
FOCUS={'p112039':.4,'ai_daraj':.5,'ai_rahl':.45,'ai_kutub':.55,'ai_kutub_b':.55,'ai_dinar':.55,'ai_dinar_b':.55,'ai_ghurfa':.75,'ai_ghurfa_b':.3,'ai_majlis':.45,'ai_majlis_b':.6,'ai_alwah':.4,'ai_alwah_b':.4,'ai_safar':.5,'ai_sawt':.5,'p152866':.5,'p223038':.6,'p151267':.35,'ai_ghurfa2':.7,'ai_ghurfa2_b':.7}
LBL={"madinah":"المدينة","makkah":"مكة","baghdad":"بغداد","misr":"مصر","qurtuba":"الأندلس","fas":"المغرب","timbuktu":"غرب أفريقيا"};ABOVE=["makkah","baghdad","misr","timbuktu"]
AMB={"s01":("wind_light",.05),"s02":("birds",.04),"s03":("birds",.04),"s04":("birds",.04),"s05":("wind_light",.05),"s06":("wind_light",.04),"s07":("wind_light",.04),"s08":("wind_light",.03),"s09":("wind_light",.04),"s10":("wind_light",.04),"s11":("birds",.04),"s12":("wind_light",.03),"s13":("birds",.04),"TITLE":("wind_light",.12),"CREDITS":("birds",.12)}
TI=('الإمام مالك','إمامٌ يقول: لا أدري')
QUOTES=[('s03','كنت',99,'«ما كنت أرى أنه بقي من يحفظ هذا غيري»','ابن شهاب الزهري · سير أعلام النبلاء'),('s05','طلاق','فلمّا','«طلاق المكره ليس بشيء»','مالك بن أنس · سير أعلام النبلاء'),('s07','إذا',99,'«إذا مُنع العامّ لبعض الخاصّ لم ينتفع الخاصّ»','مالك بن أنس لهارون الرشيد · سير أعلام النبلاء'),('s09','جُنّة','والجُنّة','«جُنّة العالِم لا أدري، فإذا أغفلها أُصيبت مقاتله»','مالك بن أنس · سير أعلام النبلاء')]
KIN=[('s04','سبعون',0,'٧٠','شهدوا له قبل أن يُفتي'),('s11','بألفي',0,'٢٠٠٠ دينار','بقيت على حالها'),('s12','تسعٍ',0,'١٧٩هـ','وفاته في المدينة')]
END=('وربما','الإمام مالك','لا أدري')
REFS=["سير أعلام النبلاء، للذهبي","حلية الأولياء، لأبي نعيم"]
HEAD='الإمام مالك · عالم المدينة'
RECITER=('محمد اللحيدان','Alluhaydan')
