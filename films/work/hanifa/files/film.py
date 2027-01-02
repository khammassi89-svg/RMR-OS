EN='Abu Hanifa'
M={'basra':'[("kufa", None, 2.0), ("basra", "kufa", 2.0)]','kufa':'[("kufa", "basra", 2.1)]','ghazza':'[("ghazza", None, 1.9)]'}
P={
"s01":"ai_suq ai_dukkan@يبيع ai_mizan@ثمن ai_dukkan2@سأل ai_thawb@عيب ai_suq2@ولم ai_thawb2@واحدٌ ai_mizan2@فماذا",
"TITLE":"p93284",
"s02":"dive p3443@ويقال ai_masjid@ورأى p44795@وكان ai_dukkan_b@وهو ai_suq_b@ومن",
"s03":"ai_masjid2 m:basra@قدمت p62175@فسألوني p332365@فماذا m:kufa@رجع ai_masjid3@ألّا ai_masjid_b@فصحبه",
"s04":"ai_masjid4 p64817@وكان ai_sunduq@وعن ai_masjid2_b@وما ai_masjid3_b@فهم ai_suq2_b@ومن",
"s05":"ai_kisa ai_sarj@جاءه ai_kisa2@أعطني ai_sarj2@ولمّا p156969@هو ai_mizan_b@وكنت ai_kisa3@ثم",
"s06":"ai_dukkan2_b t:thawb@كان ai_thawb2_b@ونسي t:sadaqa@تصدّق ai_mizan2_b@وكان p2700@وفي",
"s06q":"p173887/14 p218406/14 p59985/14",
"s07":"ai_suq3 ai_zuqaq@فسمع ai_zuqaq2@فقال p59026@فكان ai_fina@ويروي ai_fina2@الساعة p232355@حتى",
"s08":"ai_iskaf ai_zuqaq_b@فإذا ai_iskaf2@وذات ai_zuqaq2_b@فسأل ai_sarj_b@فلمّا ai_bab@دار ai_bab2@فأُطلق ai_suq3_b@وفي ai_iskaf_b@بل",
"s09":"ai_masjid4_b ai_masjid5@لو ai_masjid5_b@الناس ai_sunduq_b@وقال#1 ai_fina3@فانتفض ai_fina3_b@أحوج",
"s10":"ai_bab_b ai_majlis@أراده ai_bab3@فضربه ai_bab2_b@ثم ai_baghdad@وبُنيت ai_majlis2@المنصور",
"s11":"ai_majlis_b ai_majlis3@كذبت t:hujja@فإن ai_sijn@ولم",
"s12":"ai_sijn2 ai_majlis2_b@وقيل ai_baghdad2@واتّفقوا m:ghazza@وفي p345776@كأنّ",
"s13":"ai_wadai ai_wadai2@فحملها ai_mizan3@زِنها ai_mizan3_b@وبقي ai_baghdad_b@لم ai_dukkan3@كان ai_wadai_b@أموالهم",
}
f=(.0,.0,1);g=(.03,.045,.94)
G={n:(n,f) for n in 'dukkan thawb suq masjid baghdad majlis sarj sunduq'.split()}|{n:(n,g) for n in 'mizan kisa wadai iskaf fina zuqaq bab sijn'.split()}
G|={'dukkan2':('dukkan',(.3,.25,.6)),'dukkan3':('dukkan',(.55,.3,.44)),'thawb2':('thawb',(.3,.4,.5)),'suq2':('suq',(.25,.25,.5)),'suq3':('suq',(.0,.2,.6)),'masjid2':('masjid',(.1,.15,.6)),'masjid3':('masjid',(.4,.1,.58)),'masjid4':('masjid',(.15,.4,.58)),'masjid5':('masjid',(.15,.0,.45)),'mizan2':('mizan',(.5,.35,.46)),'mizan3':('mizan',(.22,.12,.6)),'kisa2':('kisa',(.06,.2,.56)),'kisa3':('kisa',(.4,.12,.52)),'wadai2':('wadai',(.05,.3,.58)),'iskaf2':('iskaf',(.2,.3,.6)),'fina2':('fina',(.2,.25,.5)),'fina3':('fina',(.45,.2,.5)),'zuqaq2':('zuqaq',(.32,.12,.5)),'bab2':('bab',(.25,.35,.5)),'bab3':('bab',(.35,.55,.35)),'sijn2':('sijn',(.3,.1,.5)),'baghdad2':('baghdad',(.15,.25,.65)),'majlis2':('majlis',(.25,.3,.55)),'majlis3':('majlis',(.35,.45,.4)),'sarj2':('sarj',(.28,.1,.5))}
CLIPS={'93284':(1,None),'156969':(1,(.0,.4,.6)),'218406':(1,(.38,.38,.6),16),'173887':(1,None,16),'59985':(1,None,16),'232355':(1,(.0,.22,.78)),'332365':(.3,None),'3443':(.3,None),'2700':(1,None)}
FOCUS={'p332365':.5,'p44795':.5,'p59026':.5,'p156969':.35,'p59985':.5,'p173887':.5,'ai_dukkan':.75,'ai_dukkan_b':.75,'ai_dukkan2':.6,'ai_dukkan2_b':.6,'ai_mizan':.5,'ai_mizan_b':.65,'ai_thawb':.5,'ai_kisa':.45,'ai_kisa3':.6,'ai_sarj':.5,'ai_sarj_b':.5,'ai_baghdad':.5,'ai_baghdad_b':.5,'ai_wadai':.3,'ai_wadai_b':.4,'ai_iskaf':.55,'ai_iskaf_b':.55,'ai_fina':.4,'ai_sijn':.5,'ai_sunduq':.55,'ai_sunduq_b':.55}
LBL={"kufa":"الكوفة","basra":"البصرة","baghdad":"بغداد","ghazza":"غزّة","dimashq":"دمشق"};ABOVE=["baghdad","ghazza"]
AMB={"s01":("birds",.04),"s02":("birds",.04),"s03":("wind_light",.04),"s04":("birds",.03),"s05":("birds",.04),"s06":("wind_light",.03),"s07":("crickets",.05),"s08":("crickets",.05),"s09":("birds",.04),"s10":("wind_light",.05),"s11":("wind_light",.03),"s12":("wind_light",.03),"s13":("birds",.04),"TITLE":("wind_light",.12),"CREDITS":("birds",.12)}
TI=('الإمام أبو حنيفة','التاجر الفقيه')
QUOTES=[('s04','جاء','ومن','«ما جاء عن الرسول ﷺ فعلى الرأس والعين، وما جاء عن الصحابة اخترنا، وما كان من غير ذلك فهم رجالٌ ونحن رجال»','أبو حنيفة · سير أعلام النبلاء'),('s07','والله','فكان','«والله لا يُتحدّث عنّي بما لم أفعل»','أبو حنيفة · سير أعلام النبلاء'),('s08','حفظت',99,'«بل حفظت ورعيت»','الجار الإسكاف · تاريخ بغداد'),('s09','رأيت#1','وقال','«رأيت رجلًا لو كلّمك في هذه السارية أن يجعلها ذهبًا، لقام بحجّته»','مالك بن أنس · سير أعلام النبلاء')]
KIN=[('s03','ثماني',0,'١٨ سنة','في صحبة شيخه حمّاد'),('s12','خمسين',0,'١٥٠هـ','وفاته في بغداد')]
END=('يترك','الإمام أبو حنيفة','تاجرٌ أمِنه الناس')
REFS=["سير أعلام النبلاء، للذهبي","تاريخ بغداد، للخطيب البغدادي","وفيات الأعيان، لابن خلّكان"]
HEAD='الإمام أبو حنيفة · الفقيه التاجر'
RECITER=('محمد اللحيدان','Alluhaydan')
