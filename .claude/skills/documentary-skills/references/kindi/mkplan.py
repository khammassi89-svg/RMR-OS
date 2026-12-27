M={'kufa':'[("kufa", None, 2.2)]','rihla':'[("kufa", None, 2.2), ("baghdad", "kufa", 2.3)]','ist':'[("dimashq", None, 1.6), ("istanbul", "dimashq", 1.6)]'}
P={
"s01":"ai_risala ai_ramz@كلّ ai_baghdad@قبل ai_layl@جلس ai_hasa@بدأ ai_ramz2@وبهذا ai_nafidha2_b@كان",
"TITLE":"p240013",
"s02":"dive p284566@وجدّه m:rihla@نشأ ai_nafidha@وسمّاه",
"s03":"ai_hikma ai_maktaba@لم ai_dawa@وألّف ai_sath@والفلك ai_kitab@حتى ai_qaa2@وعلّم",
"s04":"ai_kitab2 p221693@وينبغي ai_nafidha2@كان ai_hikma2@بل",
"s05":"ai_risala2 ai_layl2@كانت t:tabdil@فتبدّل ai_ramz_b@وظنّ ai_hasa2@ولاحظ p83546@كم",
"s06":"ai_hasa_b t:adad@الألف ai_layl_b@قال t:tartib@وعُدّ",
"s07":"ai_maktaba_b m:ist@عثر p271673@فعرف ai_baghdad2@قبل",
"s08":"ai_nafidha_b ai_sath2@وقف ai_zuqaq2@رجلٌ p137209@وشرح ai_sath_b@لا",
"s08q":"p147196/14 p151422/13 p324624/14",
"s09":"ai_maktaba2 ai_hikma_b@وكانا ai_khali@وأُخذت ai_mahbas@ووُضعت ai_zuqaq_b@رجلٌ ai_khali2@فلا",
"s10":"ai_jaff t:mizan@فأخطأ ai_jaff2@وعلم ai_fam@وأرسل ai_qaa_b@وكان ai_fam_b@فقالا",
"s11":"ai_fam2 ai_nahr@ولكنّ ai_mahbas2@حتى ai_awda@فحُملت ai_nahr2@وعندها ai_maktaba2_b@وأنصف",
"s12":"p218177 p203872@العاقل ai_layl2_b@والجاهل",
"s13":"p20459 ai_hasa2_b@وصانعو ai_ramz2_b@ألّا ai_baghdad2_b@يفعلون ai_risala_b@أمام p320184@ولم",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
