M={'balarm':'[("balarm", None, 1.9)]','sabta':'[("sabta", None, 2.0)]','safar':'[("sabta", None, 1.9), ("qurtuba", "sabta", 1.9)]','daawa':'[("sabta", None, 1.5), ("balarm", "sabta", 1.5)]','fath':'[("tarabulus", "balarm", 1.6), ("mahdiyya", "balarm", 1.6)]','barsha':'[("barshiluna", None, 1.6), ("balarm", "barshiluna", 1.6)]'}
P={
"s01":"ai_balarm ai_qurs2@نُقش ai_naqsh@وعليه ai_qaa@طلبه ai_lawh@عالمٌ p86456@ثم ai_khizana@أما p249245@هذه",
"TITLE":"p264963",
"s02":"dive m:sabta@والمشهور ai_sabta@وصف p110942@والبحر p263254@ومن ai_murjan@ويُحمل",
"s03":"p28261 p367723@وكانوا p223551@كتب ai_mataa@وأحبّ m:safar@فطاف ai_tariq@دعني p223801@أي",
"s04":"ai_balarm2 m:daawa@يحبّ ai_majlis2@وروى p54081@أنت ai_mataa2@فأجابه p204699@ولم m:fath@ففيها",
"s05":"ai_sarj ai_majlis@فإذا p364250@ملكٌ p111179@كيف",
"s06":"ai_kutub ai_kutub2@المسعودي ai_khizana_b@فلم ai_halqa@المسافرون ai_halqa2@وسُئلوا ai_lawh_b@ما#1 p205743@وما p237574@واستمرّ",
"s07":"ai_majlis2_b p270940@أريد ai_tariq2@فاختار p28224@المشرق ai_alwan@وسافر ai_kharita2@وكلّما",
"s08":"ai_lawh2 ai_firjar@وعليه p205740@بلدًا ai_kutub_b@وقورن ai_naqsh2@ولم",
"s09":"ai_fidda ai_saigh@تُفرغ ai_fidda2@وزنها ai_saigh2@ونقش ai_qurs@الأقاليم ai_naqsh_b@وخلجانها ai_fidda_b@وعند#1 m:barsha@ومركبٌ p2950@محمّلًا",
"s10":"ai_kutub2_b t:bayda@إن p232594@وقال p144310@كما p158075@قال",
"s10q":"p140035/13 p262911/12 p65560/13",
"s11":"t:aqalim ai_kharita@إذا ai_kharita2_b@ظهر t:janub@والجنوب",
"s12":"ai_khizana2 ai_firjar_b@وكان ai_balarm_b@وصف ai_murjan_b@وما ai_sabta2@والمسافة ai_qaa2_b@وفي",
"s13":"ai_nahb ai_nahb2@ونُهب ai_qurs2_b@واختفى ai_saigh2_b@ويُظنّ ai_khizana2_b@أما ai_alwan2@وتناقلته",
"s14":"ai_mataa_b p213039@لكنه ai_tariq_b@ليت ai_lawh2_b@رسم ai_qurs_b@ولم ai_kharita_b@وبقيت",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
