EN='The story of paper'
M={'talas':'[("samarqand", "talas", 2.3)]','baghdad':'[("samarqand", None, 1.9), ("baghdad", "samarqand", 1.9)]','gharb':'[("dimashq", "baghdad", 2.0), ("qahira", "dimashq", 2.0), ("qayrawan", "qahira", 1.9), ("fas", "qayrawan", 1.9), ("shatiba", "fas", 2.0)]','rihla':'[("samarqand", None, 1.1)]'}
P={
"s01":"p113483 ai_mushaf@قبل p114864@تحتاج ai_riqq@جلودٌ ai_samarqand@ثم ai_khiraq@يصنع ai_jidar@ومنذ",
"TITLE":"p139339",
"s02":"dive p32106@وفي ai_riqq2@وفي#1 p141826@كان ai_mushaf2@ومن",
"s03":"p267748 m:talas@عند ai_samarqand2@ويروي p32520@وللباحثين ai_samarqand_b@لكنهم",
"s04":"ai_khiraq2 ai_mitraqa@وتُنقع ai_ajin@عجينةً ai_munkhal2@يُغمس ai_jidar2@تُنقل ai_saqil@ثم#1 ai_khiraq_b@ما",
"s05":"m:baghdad ai_diwan@والرسائل ai_riqq_b@ثم ai_ajin2@فأشار ai_maktaba@والفضل p126368@فصُنع ai_diwan2@وكُتبت",
"s06":"ai_suq ai_dukkan3@وينسخ ai_suq2@وصار ai_suq3@يجلس ai_dukkan@ويُروى ai_maktaba2@كان#1 ai_suq_b@فصار",
"s07":"ai_jidar3 t:anwa@السليمانيّ ai_samarqand3@ويقول ai_bardi2@قراطيس ai_saqil_b@لأنها ai_mitraqa2@مدينةٌ ai_bardi_b@باب",
"s08":"ai_mushaf_b ai_diwan3@ثم ai_saqil3@فكتب ai_mushaf2_b@وما p281171@ورقٌ ai_mushaf3@وفي",
"s08q":"p172496/12 p367916/12 p28690/12",
"s09":"m:gharb ai_shatiba@وفي p94003@صُنع ai_shatiba2@ومن ai_munkhal3@فصنعته m:rihla@رحلةٌ",
"s10":"ai_jidar_b ai_dukkan_b@يكتب ai_diwan_b@ويرسل ai_saqil2_b@ويخطئ t:nusakh@وتُنسخ ai_maktaba3@كلّ ai_saqil4@كان",
"s11":"ai_maktaba_b ai_dukkan2@يُروى ai_maktaba5@فاعتذر ai_maktaba4@وفي p118590@ما ai_riqq3@لو",
"s12":"ai_matbaa ai_matbaa2@والناس ai_riqq2_b@لو ai_matbaa_b@ولبقيت ai_jidar2_b@كان#1",
"s13":"ai_khiraq3 ai_mitraqa_b@أخذها ai_suq2_b@فحملت ai_dukkan2_b@ثم ai_samarqand2_b@أمّا ai_jidar3_b@فلا",
}
f=(.0,.0,1);g=(.02,.02,.955)
G={n:(n,f) for n in 'suq dukkan diwan maktaba'.split()}|{n:(n,g) for n in 'bardi samarqand mitraqa khiraq ajin munkhal jidar saqil mushaf shatiba'.split()}
G|={'riqq':('riqq',(.2,.1,.78)),'riqq2':('riqq',(.62,.15,.36)),'riqq3':('riqq',(.15,.15,.5)),'matbaa':('matbaa',(.02,.05,.66)),'matbaa2':('matbaa',(.25,.4,.55)),'mushaf2':('mushaf',(.25,.05,.55)),'mushaf3':('mushaf',(.1,.1,.7)),'maktaba5':('maktaba',(.0,.1,.45)),'bardi2':('bardi',(.12,.3,.5)),'samarqand2':('samarqand',(.25,.1,.6)),'samarqand3':('samarqand',(.1,.35,.6)),'mitraqa2':('mitraqa',(.1,.1,.5)),'khiraq2':('khiraq',(.15,.05,.6)),'khiraq3':('khiraq',(.3,.0,.45)),'ajin2':('ajin',(.15,.2,.55)),'munkhal2':('munkhal',(.2,.05,.6)),'munkhal3':('munkhal',(.1,.35,.6)),'jidar2':('jidar',(.05,.1,.5)),'jidar3':('jidar',(.3,.05,.45)),'suq2':('suq',(.0,.15,.5)),'suq3':('suq',(.45,.2,.53)),'dukkan2':('dukkan',(.25,.35,.5)),'dukkan3':('dukkan',(.5,.2,.48)),'diwan2':('diwan',(.2,.35,.55)),'diwan3':('diwan',(.05,.1,.5)),'maktaba2':('maktaba',(.2,.25,.55)),'maktaba3':('maktaba',(.0,.4,.5)),'maktaba4':('maktaba',(.5,.35,.5)),'saqil2':('saqil',(.15,.2,.55)),'saqil3':('saqil',(.3,.1,.6)),'saqil4':('saqil',(.3,.35,.42)),'shatiba2':('shatiba',(.35,.3,.6))}
CLIPS={'114864':(1,(.05,.3,.66)),'118590':(1,(.0,.0,.8)),'126368':(1,(.15,.1,.7)),'172496':(1,None,14),'367916':(1,(.0,.12,.86),14),'94003':(1,None)}
FOCUS={'p114864':.45,'p32106':.45,'p267748':.4,'p141826':.65,'p94003':.45,'p126368':.5,'ai_mushaf':.5,'ai_mushaf_b':.5,'ai_bardi':.4,'ai_bardi_b':.4,'ai_mitraqa':.35,'ai_mitraqa_b':.35,'ai_khiraq':.5,'ai_khiraq_b':.5,'ai_munkhal':.5,'ai_jidar':.35,'ai_jidar_b':.35,'ai_saqil':.5,'ai_saqil_b':.5,'ai_diwan':.45,'ai_diwan_b':.45,'ai_shatiba':.7,'ai_riqq':.6,'ai_riqq_b':.6,'ai_matbaa':.5,'ai_matbaa_b':.5,'ai_ajin':.55}
LBL={"samarqand":"سمرقند","talas":"نهر طلاس","baghdad":"بغداد","dimashq":"دمشق","qahira":"القاهرة","qayrawan":"القيروان","fas":"فاس","shatiba":"شاطبة"};ABOVE=["talas","baghdad","shatiba"]
AMB={"s01":("birds",.04),"s02":("wind_light",.04),"s03":("wind_light",.05),"s04":("birds",.04),"s05":("wind_light",.03),"s06":("crickets",.04),"s07":("wind_light",.03),"s08":("birds",.03),"s09":("wind_light",.04),"s10":("crickets",.03),"s11":("wind_light",.03),"s12":("birds",.03),"s13":("wind_light",.03),"TITLE":("wind_light",.08),"CREDITS":("birds",.12)}
TI=('الورق','من سمرقند إلى بغداد')
QUOTES=[('s05','وضاق','فأشار','«وضاق الرقّ عن ذلك، فأشار الفضل بن يحيى بصناعة الكاغد»','مقدّمة ابن خلدون'),('s07','عطّلت','لأنها','«عطّلت قراطيس مصر، والجلود التي كان الأوائل يكتبون فيها»','الثعالبي · لطائف المعارف')]
KIN=[('s03','ثلاثٍ',0,'١٣٣هـ','وقعة أطلح عند نهر طلاس')]
END=('يعرف','الورق','أوّل من صنعه في سمرقند لا نعرف اسمه')
REFS=["مقدّمة ابن خلدون","لطائف المعارف، للثعالبي","الفهرست، لابن النديم"]
HEAD='الورق · من سمرقند إلى بغداد'
RECITER=('محمد اللحيدان','Alluhaydan')
MAP=(34,37.0,4.8)
PLACES={'samarqand':(66.97,39.65),'talas':(72.2,42.52),'baghdad':(44.4,33.31),'dimashq':(36.3,33.51),'qahira':(31.26,30.05),'qayrawan':(10.1,35.67),'fas':(-5.0,34.03),'shatiba':(-.52,38.99)}
