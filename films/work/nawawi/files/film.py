EN='al-Nawawi'
M={'dimashq':'[("nawa", None, 2.0), ("dimashq", "nawa", 2.0)]','ziyara':'[("quds", None, 2.0), ("khalil", "quds", 2.2), ("nawa", "khalil", 1.8)]'}
P={
"s01":"ai_dimashq ai_adl@يجلس ai_thawb@وأمامه ai_ghurfa@يملك ai_risala@يكلّمه ai_adl2@ويُحكى ai_thawb2@فمن",
"TITLE":"p119495",
"s02":"dive ai_nawa@سنة p216584@وكان ai_kitab@ويقرأ ai_dukkan@وأجلسه ai_dukkan2@فلم",
"s03":"ai_nawa_b ai_nawa2_b@فرآه ai_kitab2@فذهب p141701@قال p18916@وإنما ai_dukkan_b@وبلغت",
"s04":"m:dimashq ai_rawahiyya@فسكن ai_kaak@خبز ai_ghurfa2@وبقيت ai_ghurfa_b@أي ai_kitab_b@وحفظ",
"s05":"ai_rawahiyya2 t:durus@اثني ai_karasis@ويكتب ai_warraq@حتى ai_rawahiyya_b@وبقي",
"s06":"ai_warraq2 ai_kitab2_b@فاشترى p385077@فأظلم ai_ghurfa2_b@ففكّر ai_warraq_b@ثم ai_tariq@لكنّ",
"s07":"ai_kaak2 p131158@وتينًا ai_kaak_b@أكلةٌ p190122@ولا ai_thawb_b@سأله ai_dimashq2@دمشق#1 p129720@فكيف",
"s08":"ai_rawahiyya2_b ai_thawb2_b@ولم ai_karasis2@وكان ai_warraq2_b@لكنه ai_ghasl@لتُغسل ai_ghasl2@فلم",
"s09":"ai_karasis_b p65359@فقد ai_kitab3@وفتح p46139@لأن ai_kitab3_b@وفي",
"s09q":"p62010/11 p7906/11 p62011/11",
"s10":"ai_tariq2 ai_dukkan2_b@واشتدّ ai_risala2@فكتب ai_adl_b@فجاء ai_risala_b@تكدّرت ai_adl2_b@وواجه",
"s11":"ai_jami ai_jami2@فرأى ai_jami_b@ويردّد ai_ghurfa3@كان ai_jami2_b@ومن",
"s12":"m:ziyara ai_bayt@فمرض ai_nawa3@ففرح ai_tariq_b@فودّعه ai_bayt2@وبعد ai_dimashq_b@ونُودي",
"s13":"p21444 ai_bayt_b@ولم ai_kitab4@وبقي ai_kitab4_b@والحديث ai_nawa3_b@كأنه",
}
f=(.0,.0,1);g=(.02,.02,.955)
G={n:(n,f) for n in 'adl nawa dukkan rawahiyya warraq jami dimashq tariq kitab bayt'.split()}|{n:(n,g) for n in 'ghurfa karasis'.split()}
G|={'kaak':('kaak',(.1,.36,.62)),'kaak2':('kaak',(.22,.42,.45)),'thawb':('thawb',(.38,.02,.6)),'thawb2':('thawb',(.5,.05,.46)),'ghasl':('ghasl',(.08,.3,.7)),'ghasl2':('ghasl',(.2,.45,.5)),'risala':('risala',(.05,.3,.62)),'risala2':('risala',(.1,.25,.5)),
'adl2':('adl',(.22,.35,.55)),'nawa2':('nawa',(.05,.35,.6)),'nawa3':('nawa',(.35,.25,.6)),'dukkan2':('dukkan',(.2,.3,.6)),'rawahiyya2':('rawahiyya',(.25,.3,.6)),'ghurfa2':('ghurfa',(.35,.35,.5)),'ghurfa3':('ghurfa',(.5,.45,.4)),'karasis2':('karasis',(.05,.25,.6)),'warraq2':('warraq',(.0,.2,.55)),'jami2':('jami',(.0,.05,.55)),'dimashq2':('dimashq',(.1,.35,.6)),'tariq2':('tariq',(.3,.35,.6)),'kitab2':('kitab',(.15,.35,.6)),'kitab3':('kitab',(.3,.3,.5)),'kitab4':('kitab',(.05,.15,.75)),'bayt2':('bayt',(.2,.3,.6))}
CLIPS={'119495':(1,(.1,.0,.8)),'216584':(1,(.36,.0,.5)),'141701':(1,(.1,.0,.8)),'62010':(1,None,13),'7906':(1,(.05,.0,.85),13),'62011':(1,(.0,.1,.72),13),'190122':(.2,None),'65359':(.3,(.0,.0,.75)),'129720':(1,None),'131158':(1,None),'385077':(.3,None),'18916':(1,None)}
FOCUS={'p129720':.42,'p131158':.55,'p190122':.6,'p7906':.4,'p62010':.4,'p62011':.4,'ai_thawb':.5,'ai_thawb_b':.5,'ai_thawb2':.5,'ai_ghurfa':.5,'ai_ghurfa_b':.45,'ai_kaak':.4,'ai_kaak_b':.45,'ai_risala':.45,'ai_risala_b':.45,'ai_kitab':.5,'ai_kitab_b':.5,'ai_bayt':.65,'ai_bayt_b':.6,'ai_karasis':.4,'ai_karasis_b':.4,'ai_warraq':.3,'ai_warraq_b':.3,'ai_dimashq':.5,'ai_tariq':.5,'ai_tariq_b':.55}
LBL={"nawa":"نوى","dimashq":"دمشق","quds":"القدس","khalil":"الخليل"};ABOVE=["dimashq","quds"]
AMB={"s01":("wind_light",.05),"s02":("birds",.05),"s03":("birds",.04),"s04":("wind_light",.03),"s05":("birds",.04),"s06":("wind_light",.04),"s07":("birds",.04),"s08":("wind_light",.03),"s09":("birds",.03),"s10":("wind_light",.05),"s11":("crickets",.04),"s12":("wind_light",.03),"s13":("birds",.04),"TITLE":("wind_light",.12),"CREDITS":("birds",.12)}
TI=('الإمام النووي','الرجل الذي فزع منه السلطان')
QUOTES=[('s01','أنا','فمن','«أنا أفزع منه»','يُحكى عن الظاهر بيبرس · تاريخ الإسلام للذهبي'),('s04','وبقيت','أي','«وبقيت نحو سنتين لم أضع جنبي إلى الأرض»','النووي · تاريخ الإسلام للذهبي'),('s07','فكيف',99,'«فكيف تطيب نفسي بأكل ذلك؟»','النووي لتلميذه ابن العطّار · تاريخ الإسلام'),('s08','فلم',99,'«فلم أخالف أمره، وفي قلبي منها حسرات»','ابن العطّار · تاريخ الإسلام للذهبي')]
KIN=[('s08','ألف',0,'١٠٠٠','كرّاسٍ بخطّه'),('s12','ستٍّ',0,'٦٧٦هـ','وفاته في نوى'),('s13','اثنان',0,'٤٢','حديثًا في كتابٍ صغير')]
END=('كأنه','الإمام النووي','بدأ كتابه بالنيّة')
REFS=["تاريخ الإسلام، للذهبي","تحفة الطالبين، لابن العطّار","رياض الصالحين، للنووي"]
HEAD='الإمام النووي · الأربعون'
RECITER=('محمد اللحيدان','Alluhaydan')
