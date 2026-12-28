EN='Al-Ijliyya'
M={'bag':'[("baghdad", None, 2.2)]','halab':'[("baghdad", None, 2.2), ("halab", "baghdad", 2.4)]','harran':'[("harran", None, 2.6)]','kuwait':'[("baghdad", None, 2.2), ("kuwait", "baghdad", 2.3)]'}
P={
"s01":"ai_rizma ai_qalam@سطرٌ p121632@لا ai_tawila@لكنه ai_usturlab@آلةً",
"TITLE":"p183279",
"s02":"m:bag ai_warraq2@سنة ai_safaih@صنّاع ai_rizma2@وبين ai_qalam2@وقبلها ai_kitab@هذا",
"s03":"ai_sath2 ai_kitab2@بحثنا ai_rizma_b@ابن p135958@أمّا ai_halab2@لذلك",
"s04":"ai_usturlab2 ai_safaih2g@صفيحةٌ ai_shabaka@وفوقها ai_zahr@وعلى t:irtifa@تنظر ai_shabaka2@ثم",
"s05":"ai_fajr ai_sath@النهار p5194@ومتى ai_jidar@الجدار m:halab@لكنّ ai_safaih2g2@لأن",
"s06":"ai_sabb p120496@ويُطرق ai_naqsh@ثم ai_handasa@تُحسب ai_izmil@فإن ai_naqsh2@كذب ai_warsha@كانت",
"s07":"ai_tawila2 m:harran@يذكر ai_warsha2@ثم t:silsila@فعلّم ai_safaih_b@خمسة ai_kursi@أبٌ",
"s08":"ai_mathaf ai_izmil2@لكن ai_usturlab_b@الصانع m:kuwait@محفوظٍ ai_mathaf2@ثلاثمئةٍ ai_zahr2@فإن",
"s09":"ai_halab ai_bab@حكم p53610@يحارب ai_qasr@الشعراء ai_qasr2@وفي ai_suq@وفي#1 ai_naqsh_b@كانت",
"s10":"ai_bab2 ai_dar@أم ai_kursi2@من p185974@وستقرأ ai_handasa2@أو p137819@الأسطرلاب#1 ai_tawila_b@وما ai_warraq@حتى",
"s11":"ai_suq2 p123134@ذهب p181771@ثم p354952@الحسن p133216@قال",
"s11q":"p93611/10 p33074/12",
"s12":"ai_marsad p141783@بالومار p55982@المرّيخ ai_kuwaykib@ستٍّ ai_qalam_b@لم",
"s13":"ai_rizma2_b ai_warsha_b@ومنها ai_nafidha@فتعلّمت ai_usturlab2_b@ونقشت ai_sath_b@نسبتها",
}
f=(.02,.02,.96)
G={n:(n,f) for n in 'rizma qalam warraq tawila usturlab safaih sath safaih2g shabaka zahr fajr naqsh warsha kursi mathaf halab bab qasr suq dar marsad kuwaykib'.split()}
G|={'warraq2':('warraq',(.42,.4,.55)),'rizma2':('rizma',(.15,.2,.65)),'qalam2':('qalam',(.05,.25,.65)),'kitab':('kitab',(.45,.2,.5)),'kitab2':('kitab',(.0,.02,.6)),'sath2':('sath',(.0,.0,.6)),'halab2':('halab',(.35,.2,.6)),'usturlab2':('usturlab',(.2,.2,.62)),
'shabaka2':('shabaka',(.15,.1,.6)),'jidar':('jidar',(.1,.05,.88)),'safaih2g2':('safaih2g',(.18,.2,.62)),'sabb':('sabb',(.15,.2,.75)),'handasa':('handasa',(.05,.02,.92)),'handasa2':('handasa',(.25,.05,.55)),'izmil':('izmil',(.02,.1,.85)),'naqsh2':('naqsh',(.25,.25,.6)),
'tawila2':('tawila',(.3,.25,.6)),'warsha2':('warsha',(.1,.42,.55)),'izmil2':('izmil',(.3,.35,.6)),'mathaf2':('mathaf',(.12,.35,.5)),'zahr2':('zahr',(.15,.2,.6)),'bab2':('bab',(.3,.1,.6)),'qasr2':('qasr',(.0,.05,.6)),'kursi2':('kursi',(.35,.02,.6)),'suq2':('suq',(.25,.25,.5)),'nafidha':('nafidha',(.2,.1,.65))}
CLIPS={'141783':(5,None),'53610':(1,(0,.2,.6)),'185974':(1,(.45,.08,.55)),'133216':(1,(0,.1,.62)),'120496':(12,None),'5194':(1,None)}
FOCUS={'ai_tawila':.5,'ai_mathaf':.36,'ai_mathaf_b':.36,'ai_mathaf2':.45,'ai_marsad':.5,'ai_kuwaykib':.33,'ai_dar':.55,'ai_halab':.6,'ai_kitab':.5,'ai_rizma':.62,'ai_rizma_b':.62,'ai_qalam':.5,'ai_bab':.45,'ai_fajr':.25,'p141783':.42,'ai_warsha':.4,'ai_warsha_b':.4,'ai_warsha2':.5,'p135958':.4,'ai_izmil':.45}
LBL={"harran":"حرّان","halab":"حلب","baghdad":"بغداد","kuwait":"الكويت"};ABOVE=["harran"]
AMB={"s01":("wind_light",.04),"s02":("birds",.03),"s03":("wind_light",.04),"s04":("crickets",.04),"s05":("birds",.04),"s06":("wind_light",.03),"s07":("birds",.04),"s08":("wind_light",.03),"s09":("birds",.05),"s10":("wind_light",.04),"s11":("birds",.04),"s12":("crickets",.05),"s13":("crickets",.04),"TITLE":("crickets",.12),"CREDITS":("birds",.12)}
TI=('العجلية','صانعة الأسطرلاب')
QUOTES=[('s02','العجلية','وقبلها','«العجلية ابنته، مع سيف الدولة، تلميذة بطولس»','ابن النديم · الفهرست')]
KIN=[('s02','ثلاثمئةٍ',0,'٣٧٧هـ','كُتب الفهرست في بغداد'),('s08','ثلاثمئةٍ',0,'٣١٥هـ','تاريخ أسطرلاب نسطولس'),('s12','ألفٍ',0,'١٩٩٠م','رصد الكويكب ٧٠٦٠')]
END=('ثم','العجلية','سبع كلماتٍ، واسمٌ بين النجوم')
REFS=["الفهرست، لابن النديم","Biographical Encyclopedia of Astronomers: Nastulus","Minor Planet Center: 7060 Al-ʿIjliya"]
HEAD='مريم الأسطرلابية · صانعة الأسطرلاب'
RECITER=('محمد عبادة','mohoobada')
