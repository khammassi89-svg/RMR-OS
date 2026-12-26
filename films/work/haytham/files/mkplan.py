M={'rihla':'[("basra", None, 1.5), ("qahira", "basra", 1.5)]','aswan':'[("qahira", None, 1.7), ("aswan", "qahira", 1.7)]'}
P={
"s01":"ai_zuqaq ai_sijn@مقيّدٌ ai_khatm@أُخذ ai_sijn2@ولم ai_qasr@حاكمًا p80954@هذا ai_suruj@وأجاب ai_shaqq@وبابٍ",
"TITLE":"p34623",
"s02":"dive ai_basra@أصله#0 ai_maktab@أرسطو p48552@لكنه ai_ballur@كان ph_aswan@وبلغه p377554@فقال ph_shams@يحصل",
"s03":"ai_sur ai_qasr2@الحاكم ai_dhahab@سرًّا m:rihla@فسار ph_shams_b@خرج ai_sur_b@قريةٍ ai_qasr2_b@أكرمه ph_aswan_b@ثم",
"s04":"m:aswan ai_adawat@ومعه ph_amida@وفي p86267@على ph_amida2@فوقف ph_sahl@هؤلاء p134649@يقول ph_ghurub@ومع#1 ai_janadil@بلغ p76681@ينحدر ai_janadil2@عاينه p229608@ولن ph_sahl_b@عاد",
"s05":"ai_diwan ai_diwan2@فتولّاها ai_qasr_b@كان ai_zuqaq_b@فكيف ai_sijn2_b@لم ai_khatm_b@فشاع ai_sijn_b@وقُيّد ph_ghurub_b@وبقي ai_shaqq2@أظهر p72937@وفي ai_basra2@البصرة",
"s06":"ai_sahn ai_qubba@سكن ai_qubba2@متنسّكًا ai_nasikh@وكان ph_shabak@فكان ai_nasikh2@منها ai_dhahab_b@بمئةٍ p138566@يجعله ai_siraj@وأكبرها",
"s07":"p107839 t:raayan@أصحاب p318060@ومضت ai_maktab2@فلم p208837@ونبتدئ ai_ballur2@أي",
"s08":"ai_suruj2 ai_suruj_b@عدّة ai_shaqq_b@وردّ t:siraj@ستجد ai_hait@عبرت ph_ashia@فالضوء ai_sunduq@وعلى",
"s09":"p21723 p4753@حدّق ph_ashia_b@وإذا ai_maktab_b@كتب t:ayn@وشرح ph_qaws@هذا p300694@قال",
"s09q":"p118514/9 p266741/9",
"s10":"ai_ballur_b ai_markab@اركب ai_markab2@داخلها p33453@كأنها p135388@العين t:yad@وارفع ai_siraj2_b@فالعقل",
"s11":"ai_nasikh_b p46260@أكبر ai_nasikh2_b@وفيه ph_shabak_b@المسترسل ai_maktab2_b@بل ph_qaws_b@وعلى ai_siraj2@ثم#1",
"s12":"ai_maqbara ai_latin@وبقي ai_matbaa@ثم ai_latin2@وعلى ai_sunduq2@وبنى",
"s13":"ph_aswan_c ai_janadil_b@النيل ai_zuqaq2@وقيّدوه ai_shaqq2_b@ثم ph_ghurub_c@ومع p161392@وما ph_amida_b@برآء ph_shams_c@ولكنّا ph_ashia_c@ومن",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
