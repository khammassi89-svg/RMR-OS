M={'qurtuba':'[("qurtuba", None, 1.8)]','kutub':'[("baghdad", None, 1.6), ("qurtuba", "baghdad", 1.7)]','malms':'[("malmsbury", None, 1.9)]'}
P={
"s01":"p80298 ai_hafa@أنه ai_maksur@فسقط p39997@فقد ai_maktab@وقبل ai_zujaj@وصانع#0 ai_qubba@وبنى ai_bab@هذه",
"TITLE":"p225581",
"s02":"dive ai_qurtuba@وأدرك ai_uqud@الحكم، ai_naura@وكانت m:kutub@ويأتيها ai_munya@أميرها",
"s03":"ai_raqq ai_falak@وقال ai_maktab2@وإنه ai_sahn@ولمّا ai_uqud2@نظر ai_raqq2@ففتح",
"s04":"p202222 ai_furn@ذكر ai_hajar@حجرٌ ai_furn2@ويدخل ai_zujaj2@ويخرج ai_qindil@وكان",
"s05":"ai_saa2 ai_saa_b@وقال p276231@فإذا ai_qindil2@عرف",
"s06":"ai_zuqaq2 ai_qubba2@رأى ai_barq@ولمع ai_raqq_b@لكن ai_falak_b@وكان",
"s07":"p176409 p273308@طيرًا",
"s07q":"p107130/13 p119556/12 p175487/13",
"s08":"ai_janah ai_rish@وكسا ai_janah2@ومدّ ai_hafa2@وطار p42088@تخيّل p124579@لم ai_rish2@وحسابٌ",
"s09":"p64753 ai_maksur2@وقع ai_maksur_b@ويقول t:dhayl@فالطائر p303041@رآه",
"s10":"ai_zuqaq_b ai_maktab_b@سخر ai_furn_b@ورأى ai_qadi@ووقف ai_qadi2@وسمع ai_uqud_b@فلم",
"s11":"m:malms ai_burj@صنع p164099@وطار ai_janah_b@وكان ai_burj_b@لا ai_janah2_b@لكن",
"s12":"ai_qurtuba2 ai_sahn_b@وبقي p134102@يطمّ ai_rish_b@أي ai_bab2@أراد",
"s13":"p71663 ai_hafa_b@لم ai_zujaj_b@ثم ai_maksur2_b@سقط ai_risha_b@ولعلّ",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
