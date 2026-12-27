M={'khur':'[("kufa", None, 2.0), ("khurasan", None, 1.9)]','tul':'[("baghdad", None, 1.6), ("tulaytula", "baghdad", 1.7)]'}
P={
"s01":"ai_kufa ai_sirdab@سردابٍ ai_hawan@هاونًا ai_mamal@وقيل p133521@وسأل",
"TITLE":"p198073",
"s02":"dive ai_kufa2@كنيته m:khur@ونُسب ai_darb@ويُحكى p179791@خوفًا ai_darb_b@فلا",
"s03":"ai_warraq ai_maktaba@سمع ai_kitab@الرجل ai_warraq2@فأجابهم ai_waraq@رجلًا ai_maktaba2@ثم",
"s04":"ai_kitab2 ai_mamal2@وفي p18573@نذكر ai_waraq2@دون ai_qatra2@بعد ai_masahiq@فما",
"s05":"ai_hajar t:maghnatis@كان ai_mizan@الحجر ai_hajar2@ضعفت ai_mizan2@لم",
"s06":"ai_furn t:taqtir@وعلى ai_qatra@هذا p267@ووصفت ai_ballur@يعود",
"s07":"ai_masahiq2 p152085@فالمعادن t:maqadir@الزئبق p150875@ونعرف ai_mizan_b@المادة",
"s08":"ai_maadin p27803@مادّةٌ ai_sahr@المعدن ai_furn2@سعى ai_ramad@احترق ai_maadin2@لكنّهم ai_ballur2@تعلّموا p21536@وكيف#1",
"s09":"p159688 p3959@يرى p208903@وصخرًا p207618@والقرآن",
"s09q":"p132691/8 p204023/16 p125806/8 p221857/12.4",
"s10":"ai_waraq_b ai_mamal_b@من ai_furn_b@فالنار ai_maksur@ولا ai_maksur2@أحرق",
"s11":"ai_kitab_b m:tul@في ai_tulaytula@نُقل ai_maktaba_b@وبلغ ai_tulaytula2@ووضعوا ai_qatra_b@وبقيت",
"s12":"ai_kitab2_b ai_waraq2_b@درس ai_masahiq_b@ورأى ai_warraq_b@ودافع ai_hawan2@وربما ai_mamal2_b@وآخرون",
"s13":"ai_sirdab2 ai_hawan_b@وجدوا p216233@وكلّ ai_sirdab_b@يبدأ",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
