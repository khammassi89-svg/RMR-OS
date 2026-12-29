EN='Ahmad ibn Hanbal'
M={'rihla':'[("kufa", None, 2.0), ("basra", "kufa", 2.0), ("makkah", "basra", 1.8)]','yemen':'[("makkah", None, 1.8), ("sanaa", "makkah", 1.9)]','hamal':'[("baghdad", None, 1.8), ("adana", "baghdad", 1.8)]','awda':'[("adana", None, 1.8), ("ana", "adana", 2.0)]'}
P={
"s01":"ai_zuqaq ai_quyud@رجليه ai_quyud2@يمسكه ai_bab@يدخلونه ai_zulma@يمدّ p199501@فيتوضّأ ai_qasr@يقف ai_bab2@وتكفيه",
"TITLE":"p180579",
"s02":"dive ai_baghdad@بغداد p53963@مات ai_dafatir@وبدأ ai_masjid3_b@العام ai_mahbara@بأمرين ai_sura@يأخذ",
"s03":"ai_nial m:rihla@الكوفة ai_darb@وحجّ ai_nial2@ماشيًا p126910@إحداها ai_masjid@لزم p230783@يدعو",
"s04":"p111802 m:yemen@فسافر ai_sura2@الطريق p7326@وعرض ai_himl@وأجّر p176666@يعمل ai_sanaa@صنعاء ai_dafatir2@سنة",
"s05":"ai_musnad ai_dafatir_b@رتّبها ai_musnad2@رووها ai_mahbara2@محبرته ai_masjid2@أنت ai_mahbara_b@مع",
"s06":"p24176 ai_qasr2@الخليفة ai_masjid_b@وكان t:arbaa@فجُمع ai_quyud_b@وشابٌّ",
"s07":"ai_darb2 m:hamal@المأمون ai_furat@الفرات p212502@وقال ai_darb2_b@يقتلك p14567@سمعت p136479@وقبل m:awda@فرُدّا ai_furat2@ومات",
"s08":"ai_sijn ai_sijn2@يصلّي ai_quyud2_b@ويخرج ai_bab_b@وكانوا ai_quyud3@زادوا ai_zuqaq2@الليلة",
"s09":"ai_qasr_b ai_qasr2_b@وناظروه p35536@يتكلّم ai_qasr3@والخليفة ai_musnad2_b@أعطوني p105940@الصبر",
"s09q":"p85522/12 p133548/12",
"s10":"ai_siyat ai_siyat2@يتقدّم p34238@وغاب ai_bab2_b@ولم ai_zuqaq_b@وأطلقوه p226354@هناك ai_dawa@إبهاماه",
"s11":"ai_dawa2 ai_baghdad_b@جعل ai_zulma2@قرأ ai_furat_b@وسألوه ai_baghdad2_b@ينفعك ai_qasr3_b@سنين ai_sura_b@الإكرام",
"s12":"ai_baghdad3 ai_maqbara@وأُخرجت ai_masjid3@مساجد ai_maqbara2@لأن",
"s13":"ai_masjid2_b ai_musnad3@وبقي ai_mahbara2_b@لكنّ ai_qasr4@طلبوها ai_sijn_b@وثمانيةً ai_zulma_b@وكان",
}
f=(.0,.0,1)
B='zuqaq quyud bab zulma qasr baghdad dafatir mahbara sura nial darb masjid himl sanaa musnad furat sijn siyat dawa maqbara'.split()
G={n:(n,f) for n in B};G['siyat']=('siyat',(.13,.4,.6));G['musnad']=('musnad',(.0,.12,.78))
G|={'quyud2':('quyud',(0.05, 0.3, 0.6)),'quyud3':('quyud',(0.35, 0.3, 0.6)),'bab2':('bab',(0.3, 0.0, 0.6)),'baghdad2':('baghdad',(.0,.3,.65)),'baghdad3':('baghdad',(0.38, 0.2, 0.6)),'sura2':('sura',(0.3, 0.38, 0.6)),'nial2':('nial',(0.2, 0.38, 0.6)),'dafatir2':('dafatir',(0.3, 0.2, 0.6)),'musnad2':('musnad',(0.0, 0.22, 0.58)),'musnad3':('musnad',(0.1, 0.2, 0.6)),'mahbara2':('mahbara',(0.25, 0.2, 0.6)),'masjid2':('masjid',(.2,.1,.62)),'masjid3':('masjid',(.0,.3,.65)),'qasr2':('qasr',(.2,.2,.6)),'qasr3':('qasr',(.0,.1,.62)),'qasr4':('qasr',(.35,.2,.62)),'darb2':('darb',(0.4, 0.2, 0.6)),'furat2':('furat',(0.1, 0.35, 0.6)),'sijn2':('sijn',(0.0, 0.25, 0.6)),'zuqaq2':('zuqaq',(0.3, 0.1, 0.6)),'siyat2':('siyat',(.42,.48,.5)),'zulma2':('zulma',(0.35, 0.38, 0.6)),'dawa2':('dawa',(0.0, 0.15, 0.6)),'maqbara2':('maqbara',(0.32, 0.1, 0.65))}
CLIPS={'111802':(1,(.0,.0,.5)),'7326':(.3,None),'230783':(.3,None),'24176':(1,None),'85522':(2,None,14),'133548':(6,None,14),'212502':(1,None),'105940':(1,(.2,.2,.75))}
FOCUS={'ai_zuqaq':0.55,'ai_zuqaq_b':0.55,'ai_zuqaq2':0.5,'ai_zuqaq2_b':0.5,'ai_quyud':0.45,'ai_quyud_b':0.45,'ai_quyud2':0.55,'ai_quyud2_b':0.55,'ai_quyud3':0.45,'ai_quyud3_b':0.45,'ai_bab':0.6,'ai_bab_b':0.6,'ai_bab2':0.5,'ai_bab2_b':0.5,'ai_zulma':0.55,'ai_zulma_b':0.55,'ai_zulma2':0.45,'ai_zulma2_b':0.45,'ai_qasr':0.5,'ai_qasr_b':0.5,'ai_baghdad':0.6,'ai_baghdad_b':0.6,'ai_dafatir':0.53,'ai_dafatir_b':0.53,'ai_dafatir2':0.45,'ai_dafatir2_b':0.45,'ai_mahbara':0.45,'ai_mahbara_b':0.45,'ai_mahbara2':0.4,'ai_mahbara2_b':0.4,'ai_sura':0.6,'ai_sura_b':0.6,'ai_sura2':0.5,'ai_sura2_b':0.5,'ai_nial':0.45,'ai_nial_b':0.45,'ai_nial2':0.45,'ai_nial2_b':0.45,'ai_darb':0.75,'ai_darb_b':0.75,'ai_darb2':0.6,'ai_darb2_b':0.6,'ai_himl':0.45,'ai_himl_b':0.45,'ai_sanaa':0.52,'ai_sanaa_b':0.52,'ai_musnad':0.35,'ai_musnad_b':0.35,'ai_musnad2':0.5,'ai_musnad2_b':0.5,'ai_musnad3':0.45,'ai_musnad3_b':0.45,'ai_furat':0.35,'ai_furat_b':0.35,'ai_furat2':0.42,'ai_furat2_b':0.42,'ai_sijn':0.4,'ai_sijn_b':0.4,'ai_sijn2':0.55,'ai_sijn2_b':0.55,'ai_dawa':0.25,'ai_dawa_b':0.25,'ai_dawa2':0.4,'ai_dawa2_b':0.4,'ai_maqbara':0.7,'ai_maqbara_b':0.7,'ai_maqbara2':0.58,'ai_maqbara2_b':0.58,'ai_masjid':0.5,'ai_masjid_b':0.5,'p7326':.2,'p105940':.5,'p212502':.4,'p133548':.75,'p14567':.6,'p53963':.45}
LBL={"baghdad":"بغداد","kufa":"الكوفة","basra":"البصرة","makkah":"مكة","sanaa":"صنعاء","adana":"ثغور الروم","ana":"عانة"};ABOVE=["makkah","sanaa","baghdad"]
AMB={"s01":("crickets",.05),"s02":("birds",.04),"s03":("wind_light",.04),"s04":("wind_light",.05),"s05":("birds",.04),"s06":("wind_light",.04),"s07":("wind_light",.05),"s08":("crickets",.04),"s09":("wind_light",.03),"s10":("wind_light",.03),"s11":("birds",.04),"s12":("wind_light",.03),"s13":("birds",.04),"TITLE":("wind_light",.12),"CREDITS":("birds",.12)}
TI=('الإمام أحمد بن حنبل','الثبات')
QUOTES=[('s05','مع',23.7,'«مع المحبرة إلى المقبرة»','أحمد بن حنبل · مناقب الإمام أحمد لابن الجوزي'),('s07','يقتلك','سمعت','«إن يقتلك الحقّ متّ شهيدًا، وإن عشت عشت حميدًا»','أعرابيٌّ لأحمد في رحبة طوق · سير أعلام النبلاء'),('s09','أعطوني','الصبر','«أعطوني شيئًا من كتاب الله، أو سنّة رسول الله، حتى أقول به»','أحمد بن حنبل · سير أعلام النبلاء'),('s11','ينفعك','وبعد','«وما ينفعك أن يعذّب الله أخاك المسلم في سببك؟»','أحمد بن حنبل · سير أعلام النبلاء')]
KIN=[('s03','ثلاثين',0,'٣٠ درهمًا','نفقة حجّةٍ كاملة'),('s05','ثلاثين',0,'٣٠٬٠٠٠','حديثٍ تقريبًا'),('s08','ثمانيةٍ',0,'٢٨ شهرًا','في السجن'),('s12','إحدى',0,'٢٤١هـ','وفاته في بغداد')]
END=('أعطوني','الإمام أحمد بن حنبل','كلمةٌ لم يقلها')
REFS=["سير أعلام النبلاء، للذهبي","مناقب الإمام أحمد، لابن الجوزي","طبقات الحنابلة، لابن أبي يعلى"]
HEAD='الإمام أحمد بن حنبل · الثبات'
RECITER=('محمد اللحيدان','Alluhaydan')
