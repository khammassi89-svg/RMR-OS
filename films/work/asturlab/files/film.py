EN='The astrolabe'
M={'baghdad':'[("baghdad", None, 2.2)]','qurtuba':'[("baghdad", None, 2.1), ("qurtuba", "baghdad", 2.1)]','mudun':'[("makka", None, 2.0), ("dimashq", "makka", 2.0), ("fas", "dimashq", 2.0)]','tulaytula':'[("tulaytula", None, 2.2)]'}
P={
"s01":"ai_qurs ai_sath@ترفعه t:qurs@ثم p220686@ومتى ai_warsha@لا",
"TITLE":"p200766",
"s02":"dive ai_kura@ومعه ai_kura2@فسقطت t:isqat@فنظر ai_safaih@والحكاية ai_qurs2@الأسطرلاب",
"s03":"p134252 m:baghdad@عرف ai_maktab@ويُذكر ai_warsha2@لكنّ ai_halab@صار ai_maktab2@وكتب",
"s04":"t:ajza t:irtifa@تعلّقه ai_sath2@ثم ai_khiyam@والآن",
"s05":"m:qurtuba ai_midhana@يرتفع ai_safaih2@ولذلك m:mudun@هذه ai_safaih_b@فإذا p76493@كأنه",
"s06":"ai_jami2 p200421@الصلاة ai_nafidha@والقبلة ai_midhana2@والشهر ai_jami_b@وفي p236109@وفي#1",
"s06q":"p35630/12 p64197/12 p2987/12 p132756/12",
"s07":"ai_maktab3 p73478@قسّمها ai_sath_b@به t:midhana@وطول ai_bir@وعمق ai_qurs_b@آلةٌ",
"s08":"ai_warsha3 ai_halab2@وروينا ai_warsha_b@وكان#1 ai_warsha4@يرسم ai_safaih3@ثم p128666@خطأٌ",
"s09":"ai_tulaytula ai_safaih4@لماذا ai_maktab_b@فرسم ai_qurs3@وأخرج m:tulaytula@سُمّيت p319666@وهو",
"s10":"ai_warsha4_b ai_asa@حتى ai_asa2@سُمّيت t:khatt@كانت ai_asa_b@أبعادٍ",
"s11":"ai_tulaytula2_b ai_khiyam2@ما t:nujum@الدبران ai_maktab2_b@وكتب p375594@يعلّم ai_safina@ثم ai_safina2@يقيسون",
"s12":"ai_saa ai_qurs3_b@فدخل ai_kura_b@أن ai_safaih3_b@في#1",
"s13":"ai_sath3 ai_khiyam_b@أمّا ai_midhana_b@ويرفع ai_qurs2_b@ثم",
}
f=(.0,.0,1);g=(.02,.02,.955)
G={n:(n,f) for n in 'sath jami maktab safina saa bir midhana halab khiyam nafidha'.split()}|{n:(n,g) for n in 'warsha safaih kura qurs'.split()}
G|={'asa':('asa',(.15,.0,.8)),'asa2':('asa',(.2,.3,.5)),'tulaytula':('tulaytula',(.0,.33,.67)),'tulaytula2':('tulaytula',(.35,.38,.6)),'warsha2':('warsha',(.08,.35,.55)),'warsha3':('warsha',(.35,.25,.6)),'warsha4':('warsha',(.1,.55,.44)),'safaih2':('safaih',(.3,.2,.55)),'safaih3':('safaih',(.05,.1,.6)),'safaih4':('safaih',(.35,.35,.6)),'kura2':('kura',(.25,.05,.5)),'kura3':('kura',(.3,.0,.55)),'qurs2':('qurs',(.2,.15,.62)),'qurs3':('qurs',(.35,.3,.45)),'sath2':('sath',(.1,.3,.7)),'sath3':('sath',(.25,.0,.7)),'jami2':('jami',(.15,.3,.65)),'maktab2':('maktab',(.0,.45,.52)),'maktab3':('maktab',(.3,.1,.68)),'safina2':('safina',(.0,.15,.6)),'saa2':('saa',(.2,.2,.5)),'midhana2':('midhana',(.25,.05,.6)),'halab2':('halab',(.2,.2,.55)),'khiyam2':('khiyam',(.2,.0,.6))}
CLIPS={'375594':(1,(.15,.0,.58)),'35630':(1,None,14),'64197':(1,(.0,.0,.72),14),'2987':(1,None,14),'132756':(1,None,14),'128666':(1,None)}
FOCUS={'p319666':.45,'p200421':.4,'p2987':.5,'p128666':.3,'ai_qurs':.5,'ai_qurs_b':.5,'ai_kura':.45,'ai_kura_b':.45,'ai_midhana':.5,'ai_midhana_b':.5,'ai_nafidha':.4,'ai_bir':.5,'ai_warsha':.4,'ai_warsha_b':.4,'ai_maktab':.5,'ai_maktab_b':.5,'ai_saa':.45,'ai_asa':.3,'ai_asa_b':.3,'ai_khiyam':.3,'ai_khiyam_b':.3,'ai_sath':.6,'ai_sath_b':.6}
LBL={"baghdad":"بغداد","qurtuba":"قرطبة","makka":"مكة","dimashq":"دمشق","fas":"فاس","tulaytula":"طليطلة"};ABOVE=["baghdad","tulaytula","dimashq"]
AMB={"s01":("crickets",.05),"s02":("wind_light",.04),"s03":("birds",.03),"s04":("crickets",.04),"s05":("wind_light",.04),"s06":("birds",.04),"s07":("crickets",.04),"s08":("birds",.03),"s09":("wind_light",.03),"s10":("wind_light",.03),"s11":("sea",.04),"s12":("wind_light",.03),"s13":("crickets",.05),"TITLE":("wind_light",.08),"CREDITS":("crickets",.10)}
TI=('الأسطرلاب','حاسوب السماء')
QUOTES=[]
KIN=[]
END=('فيرى','الأسطرلاب','سماءٌ في كفّ اليد')
REFS=["وفيات الأعيان، لابن خلّكان","العمل بالأسطرلاب، لعبد الرحمن الصوفي","A Treatise on the Astrolabe، لجيفري تشوسر"]
HEAD='الأسطرلاب · حاسوب السماء'
RECITER=('محمد اللحيدان','Alluhaydan')
MAP=(19.5,32.0,5.4)
PLACES={'baghdad':(44.4,33.31),'qurtuba':(-4.78,37.88),'makka':(39.83,21.42),'dimashq':(36.3,33.51),'fas':(-5.0,34.03),'tulaytula':(-4.03,39.86)}
