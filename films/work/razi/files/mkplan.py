M={'bgd':'[("rayy", None, 1.7), ("baghdad", "rayy", 1.7)]','bst':'[("rayy", None, 1.8), ("bistam", "rayy", 1.8)]','siq':'[("rayy", None, 1.15), ("siqilliya", "rayy", 1.15)]'}
P={
"s01":"ai_rayy p65676@وهو ai_anbar@فحصه ph_khan@فقامت ai_ghurub@لكنّ ai_saydala@عاد ai_birka@ماءٍ ai_maktab@هذا#2",
"TITLE":"p236236",
"s02":"dive ph_damavand@قرب ai_rayy2@سنة p164215@أحبّ ai_mizan@وقيل ai_mizan2@الدراهم ai_saydala2@وانشغل ai_anbar2@أما m:bgd@سافر ai_sahn@وهناك",
"s03":"ai_sahn2 ai_saydala_b@وجد p120005@الأدوية p88644@رجلٍ p116633@النهر ai_anbar_b@أُعجب ai_saydala2_b@يسأل ai_majlis@حتى",
"s04":"ph_khan_b t:lahm@فأمر ai_sahn_b@القصة ai_maktab2@لكنّ p103542@وقال ph_dam2@والمعروف ai_anbar2_b@عمل",
"s05":"ai_majlis2 ai_rayy_b@وصفه t:sufuf@يجلس ai_majlis_b@كان#2",
"s06":"ai_birka2 p164646@مستنقعاتٍ p43480@علقةً ai_tast@جاءه ai_tast2@وأمره p104572@فخرجت p92852@ونهض ai_birka_b@سؤالٌ",
"s07":"ai_mahd ai_waraq@فكتب ai_mahd2@الحمّى ai_waraq2@وكتب ai_mahd_b@الدائمة p186812@أخصّ ai_mahd2_b@يعرف",
"s08":"ai_maktab_b ai_tabaq@كان ai_tabaq_b@فلمّا t:jama@فصد p250709@الفصد ai_waraq_b@لكنّ ph_damavand_b@كيف",
"s09":"ai_khizana ai_matbakh@فكتب p81833@وكتب ai_matbakh2@المطابخ ai_majlis2_b@ولم ai_taam@كريمًا ai_sahn2_b@يُجري p152699@قال",
"s09q":"p207309/11 p40089/10 p95402/9",
"s10":"ai_taam2 ai_ghurub_b@ينبغي p2527@ويرجّيه ai_taam_b@إن p390548@فقد ai_matbakh_b@وإذا ai_taam2_b@فعلى",
"s11":"m:bst ai_bistam@فرأى ai_bistam2@فصدق p176941@عاد ai_bistam_b@فأومأ p341424@هذا ai_bistam2_b@فتحيّر ph_dam2_b@أشهر",
"s12":"ai_waraq2_b ai_qalam@وكتب ai_maktab2_b@بخطٍّ p139697@الليل ai_qalam_b@حتى ai_ghurub2@ولم",
"s13":"ai_ghurub2_b p85600@قد ai_rayy2_b@وتوفّي ai_sunduq@ترك ai_sunduq2@فطلبها ai_mizan2_b@دنانير ai_sunduq_b@رتّبوا",
"s14":"m:siq ai_bahr@ونقله ai_matbaa@وطُبعت ai_matbaa2@حتى p184840@وفي ai_bahr_b@انتهى ai_mizan_b@وفي#2 ai_birka2_b@يسأل ai_khizana_b@ويكتب",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
