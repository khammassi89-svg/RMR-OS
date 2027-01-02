EN='The Bimaristan'
M={'jundi':'[("jundi", None, 1.9), ("dimashq", "jundi", 1.9)]','iraq':'[("baghdad", None, 2.1)]','qahira':'[("dimashq", None, 2.0), ("qahira", "dimashq", 2.0)]'}
P={
"s01":"ai_fina ai_bab@دخل ai_qaa@فرأى ai_taam@فخطر ai_kutub@وجاء ai_taam2@كتب",
"TITLE":"p216402",
"s02":"dive m:jundi@وكانت ai_dawa@تخرّج ai_bab2@ويذكر ai_hawan@جعل p224960@ومن",
"s03":"ai_suq ai_thiyab@إذا ai_qaa_b@ثم ai_hawan2@ويُداوى ai_taam_b@إذا#1 ai_thiyab2@أُعطي",
"s04":"ai_fina2 ai_dawa2@يتفقّد p98278@ووقف ai_rummana@وفي ai_rummana2@فرح ai_bab_b@ولم",
"s05":"m:iraq ai_sijn@فكّرت ai_sijn2@ثم ai_qarya@ثم#1 t:qura@فأرسل",
"s06":"p11721 ai_thiyab3@واختلف ai_bab3@فأخذ ai_fina_b@وجعله p127157@فإن p143486@ويروي",
"s07":"ai_qaa3 ai_hawan_b@فلا ai_iwan@فإذا ai_kutub_b@وأُخرجت ai_iwan2@ثم ai_kutub2@مستشفًى",
"s08":"m:qahira ai_iwan_b@ولمّا ai_majra@ودعا ai_fina3@قد ai_qaa2_b@الملك ai_thiyab_b@ومن",
"s09":"t:aqsam p85226@ولمن ai_majra_b@والماء ai_suq2@ومن ai_dawa2_b@حتى p367921@وفي",
"s09q":"p168783/13 p160858/13",
"s10":"ai_suq_b p217122@وحمّامات ai_bab2_b@أوقفها ai_thiyab3_b@ويذكر ai_suq3@يدفع#1 ai_dawa3_b@وهو",
"s11":"ai_fina2_b p95541@أقام ai_taam2_b@دجاجًا ai_waraqa@وبعد ai_waraqa_b@كان ai_kutub2_b@روى",
"s12":"p17177 ai_matbakh@نارٌ p229325@زمن ai_matbakh2@أكثر ai_bab3_b@وما ai_fina3_b@وقد",
"s13":"ai_waraqa2_b ai_qaa3_b@ثم ai_majra2@في ai_waraqa3@عرفوا",
}
f=(.0,.0,1);g=(.02,.02,.955)
G={n:(n,f) for n in 'qaa fina bab iwan taam rummana thiyab dawa waraqa kutub majra hawan'.split()}|{n:(n,g) for n in 'suq matbakh qarya'.split()}
G|={'sijn':('sijn',(.03,.28,.7)),'sijn2':('sijn',(.3,.32,.64)),'qaa2':('qaa',(.0,.45,.52)),'qaa3':('qaa',(.45,.4,.55)),'taam2':('taam',(.2,.25,.5)),'taam3':('taam',(.42,.3,.45)),'kutub2':('kutub',(.3,.35,.55)),'fina2':('fina',(.2,.3,.6)),'fina3':('fina',(.25,.0,.55)),'bab2':('bab',(.3,.05,.42)),'bab3':('bab',(.25,.4,.5)),'dawa2':('dawa',(.45,.05,.5)),'dawa3':('dawa',(.35,.45,.52)),'hawan2':('hawan',(.3,.25,.5)),'thiyab2':('thiyab',(.15,.2,.55)),'thiyab3':('thiyab',(.5,.25,.42)),'rummana2':('rummana',(.3,.3,.4)),'iwan2':('iwan',(.2,.42,.55)),'majra2':('majra',(.2,.2,.6)),'suq2':('suq',(.2,.25,.6)),'suq3':('suq',(.5,.3,.47)),'matbakh2':('matbakh',(.25,.2,.5)),'waraqa2':('waraqa',(.3,.22,.5)),'waraqa3':('waraqa',(.1,.1,.62))}
CLIPS={'17177':(1,(.05,.0,.9)),'168783':(1,None,14),'160858':(1,None,14),'95541':(1,None),'229325':(1,(.05,.1,.85))}
FOCUS={'p127157':.55,'p95541':.35,'p168783':.5,'p229325':.5,'p11721':.5,'p143486':.5,'ai_bab':.5,'ai_bab_b':.5,'ai_taam':.5,'ai_taam_b':.5,'ai_waraqa':.55,'ai_waraqa_b':.55,'ai_waraqa2':.5,'ai_rummana':.5,'ai_hawan':.45,'ai_hawan_b':.45,'ai_dawa':.65,'ai_dawa_b':.65,'ai_kutub':.35,'ai_kutub_b':.35,'ai_thiyab':.4,'ai_thiyab_b':.4,'ai_sijn':.55,'ai_qarya':.35,'ai_suq':.5}
LBL={"jundi":"جنديسابور","dimashq":"دمشق","baghdad":"بغداد","qahira":"القاهرة"};ABOVE=["dimashq","baghdad"]
AMB={"s01":("birds",.04),"s02":("wind_light",.04),"s03":("birds",.04),"s04":("birds",.05),"s05":("wind_light",.03),"s06":("crickets",.04),"s07":("birds",.03),"s08":("wind_light",.03),"s09":("birds",.04),"s10":("wind_light",.04),"s11":("birds",.05),"s12":("crickets",.05),"s13":("wind_light",.03),"TITLE":("birds",.10),"CREDITS":("birds",.12)}
TI=('البيمارستان','مستشفًى لا يسأل عن المال')
QUOTES=[('s05','فكّرت','ثم','«فكّرتُ، مدّ الله في عمرك، في أمر من في الحبوس»','الوزير عليّ بن عيسى · عيون الأنباء'),('s08','قد','الملك','«قد وقفتُ هذا على مثلي فمن دوني»','السلطان قلاوون · نهاية الأرب للنويري'),('s11','الضيف','روى','«الضيف لا يقيم فوق ثلاثة أيّام»','ورقة الطبيب · زبدة كشف الممالك')]
KIN=[('s07','ثلاث',0,'٣','ساعاتٍ من الدرس كلّ يوم'),('s10','ألف',0,'١٬٠٠٠٬٠٠٠','درهمٍ في السنة تقريبًا')]
END=('يكرمون','البيمارستان','دارٌ أكرمت حتى من جاءها كاذبًا')
REFS=["زبدة كشف الممالك، لخليل بن شاهين الظاهري","عيون الأنباء في طبقات الأطباء، لابن أبي أصيبعة","نهاية الأرب، للنويري","تاريخ البيمارستانات في الإسلام، لأحمد عيسى"]
HEAD='البيمارستان · مستشفى لا يسأل عن المال'
RECITER=('محمد اللحيدان','Alluhaydan')
MAP=(40.5,32.3,6.15)
PLACES={'jundi':(48.52,32.28),'dimashq':(36.3,33.51),'baghdad':(44.4,33.31),'qahira':(31.26,30.05)}
