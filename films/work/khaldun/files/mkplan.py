M={'tunis':'[("tunis", None, 1.9)]','hijra':'[("ishbiliya", None, 1.7), ("tunis", "ishbiliya", 1.7)]','jawla':'[("tunis", None, 1.6), ("fas", "tunis", 1.6), ("gharnata", "fas", 1.7), ("bijaya", "gharnata", 1.6)]','safara':'[("gharnata", None, 2.1), ("ishbiliya", "gharnata", 2.1)]','qala':'[("bijaya", None, 1.8), ("qala", "bijaya", 1.9)]','misr':'[("tunis", None, 1.5), ("iskandariyya", "tunis", 1.5), ("qahira", "iskandariyya", 1.7)]','maghrib':'[("tunis", None, 1.6), ("bijaya", "tunis", 1.6), ("fas", "bijaya", 1.6)]','awda':'[("dimashq", None, 1.8), ("qahira", "dimashq", 1.8)]'}
P={
"s01":"ai_sur ai_sur2@وأبوابها ai_habl@وقف ai_habl2@وطلب ai_muaskar@تحته p2147@ولم ai_qalam@كتب ai_khayma@وأراد ai_qala@هذه",
"TITLE":"p264197",
"s02":"dive m:hijra@كانت ai_kuttab@حفظ ai_tunis@ودرس",
"s03":"ai_zuqaq ai_tunis2@سمّاه p2683@إنه ai_kuttab2_b@مات p280165@ومن",
"s04":"ai_qasr m:jawla@وتنقّل ai_qasr2@ورأى ai_sitar@وزيرٌ ai_mihbara@وأخٌ ai_sijn@وسُجن ai_sijn2@ولم",
"s05":"m:safara ai_ishb@وكان p38441@فأكرمه ai_ishb2@وأن p225577@فاعتذر ai_qasr2_b@ولمّا",
"s06":"p41010 m:qala@فذهب ai_qala2@أقام ai_tawila@وهناك ai_tawila2@الذي ai_matar@ووصف",
"s07":"ai_qalam2 p310833@لأنهم ai_tawila_b@فكتب ai_matar2@بل ai_muaskar2@قالوا p156498@فاسأل p216205@وهل",
"s08":"ai_qalam_b t:asabiyya@تقيمها ai_bina@والغالب t:ajyal@جيلٌ p3155@فتسقط",
"s09":"ai_qalam2_b ai_mihbara_b@فإذا p40807@ذهبت ai_zuqaq_b@تكسد ai_bina_b@وتخلو p338065@فالظالم",
"s10":"m:misr ai_jami@ودرّس ai_jami2@المالكية ai_safina@فركبوا p202951@وعند ai_safina2@وغرقت p397396@ماتت",
"s10q":"p230899/14 p226406/14 p69778/13",
"s11":"ai_sur_b ai_khayma2@فأُدخل m:maghrib@ثم t:karras@فكتب ai_muaskar2_b@وخاف ai_tawila2_b@ولم",
"s12":"ai_hadiyya ai_hadiyya2@وسجّادة ai_hadiyya_b@قام ai_khayma_b@وطلب ai_habl_b@لكنه ai_sur2_b@والنار ai_habl2_b@وكتب",
"s13":"ai_muaskar_b p223912@فقال ai_hadiyya2_b@وفي m:awda@وأخذوا ai_qahira@وعاد ai_jami_b@حتى",
"s14":"ai_qasr_b ai_tunis_b@وبنو ai_sitar_b@وتيمورلنك ai_qala2_b@وبقي ai_matar_b@بعيدة ai_qala_b@كلّما",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
