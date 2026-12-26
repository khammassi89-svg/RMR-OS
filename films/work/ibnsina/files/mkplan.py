M={'rihla':'[("bukhara", None, 1.5), ("kurkanj", "bukhara", 1.5), ("nasa", "kurkanj", 1.6), ("tus", "nasa", 1.7), ("jurjan", "tus", 1.6)]','hama':'[("jurjan", None, 1.6), ("hamadhan", "jurjan", 1.6)]',
'isf':'[("hamadhan", None, 1.8), ("isfahan", "hamadhan", 1.8)]','raj':'[("isfahan", None, 1.8), ("hamadhan", "isfahan", 1.8)]'}
P={
"s01":"ai_attar ai_waraq@طلب ai_waraq2@خمسين p95608@وليس ph_layl@كان ai_abwab@فكيف ai_bab@ولماذا",
"TITLE":"p134302",
"s02":"dive ai_bukhara@ثم ph_mushaf@وأحضر ai_kursi@فلمّا ph_sahl@حتى p130226@وأراد ai_baqqal@بل ai_mizan@ويُحسن",
"s03":"ph_shamar p167457@وتعهّد ai_dawa@ولمّا ai_jami@وكان ai_jami2@قال p10339@يرجع ai_waraq_b@ويضع ph_qamar@فإذا",
"s04":"ai_sanduq2 ai_kursi_b@قرأه ph_qamar2@فيئس ai_warraqin@ثم ai_warraq2@عرضه ai_dirham@أبيعكه ai_sanduq@فإذا ai_warraqin_b@أسرع p348656@فانفتح p21299@وفي#1",
"s05":"ai_marad p201016@فذكروا ai_bukhara_b@وسأله ai_khizana@فدخل t:khizana@بيتٌ ai_abwab_b@ورأى ai_sanduq_b@قرأها p3742@ثم ai_haraq2@يقول",
"s06":"ph_shita m:rihla@خرج ph_khan@كان#0 ph_nujum@فلمّا p90573@ومرض ph_raml@لمّا ph_jabal@وفي ph_tariq@ومنه ai_waraq2_b@وهناك",
"s07":"m:hama ai_marad_b@يتلوّى ai_dawa_b@فعالجه t:kabs@لكن ai_bab_b@وسألوا ph_layl2@فاختبأ ai_hawun@ثم ph_tilal@فطلبه ph_shuaa@وأعاد",
"s08":"p132543 ai_sanduq2_b@يجتمع ph_bizr@والقانون t:shurut@وفيه p172183@فقد",
"s09":"p123895 ai_marad2@يذوب t:nabd@يضع ai_baqqal_b@ثم ai_hawun_b@قال ph_uruq_b@ودواؤه p26637@على#1",
"s10":"ai_hamadan p15138@وكاتب ai_attar_b@واختبأ ai_attar2@هنا t:awraq@يأخذ ph_sur_b@ثم#1 ai_qala@فأخذوه ai_zinzana@وهناك",
"s11":"ai_zinzana_b ph_khashkhash@كتب m:isf@فخرج ph_raml2@ولقوا ai_isfahan@بلغوا",
"s13":"ai_marad2_b p306@المرض m:raj@وألّف ph_alvand@فلمّا p12659@المدبّر ph_shuaa_b@ويروي ai_jami_b@وتصدّق ph_damavand@يقول",
"s13q":"p223659/17 p208314/13 p139777/18",
"s14":"ai_qabr ai_warraq2_b@ولم p238448@أمّا ph_latin@القانون ai_dars@ودُرّس ai_matba@وطُبع",
"s15":"ai_haraq_b ai_khizana_b@وبقي ph_mushaf2@أمّا ph_alvand_b@وحين ph_shita_b@يقول",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
