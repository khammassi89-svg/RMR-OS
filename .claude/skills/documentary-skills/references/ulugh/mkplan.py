M={'sult':'[("sultaniyya", None, 2.2)]','mak':'[("samarqand", None, 1.6), ("makka", "samarqand", 1.6)]','ist':'[("samarqand", None, 1.9), ("istanbul", "samarqand", 1.9)]','ox':'[("oxford", None, 1.7)]'}
P={
"s01":"p214814 p90341@ويريد ai_sarj@لا p214817@والحصان ai_buqa@بالدرجات ai_samarqand@فلكيًّا ai_arsh@كان",
"TITLE":"p8016",
"s02":"dive m:sult@وُلد ai_mukhayyam@قضى p133584@يتنقّل ph_gur@ثم ai_samarqand2@السادسة",
"s03":"ai_mukhayyam2 ai_madrasa@لكنه ph_registan@وما ph_muqarnas@وعلى ai_dars@ودعا ai_madrasa2@حتى",
"s04":"ai_risala ai_risala2@قال ph_bibi@ويقرأ ai_dars2@ويعرف p90340@ثم ai_sarj2@واعترف ai_fahras@أنه",
"s05":"p235694 p28127@ومن",
"s05q":"p74183/13 p219754/14",
"s06":"p90343 ai_marsad@مرصدٌ ai_qaws@قوسٌ t:marsad@كان ai_aamaq@ونزلوا",
"s07":"ai_aamaq2 t:daqiqa@على ai_buqa_b@ينزل ai_qaws2@فيقرأ",
"s08":"p45062 ai_fahras2@فتحوا ai_dars_b@ينقلها ai_marsad2@فقرّر ai_fahras_b@نجمًا p127757@حتى ai_sunduq@كتابٍ",
"s09":"ai_fahras2_b p87158@قاس p136193@ثلاثمئةٍ p53347@والفرق",
"s10":"ai_arsh2 ai_mukhayyam_b@حين p90580@وخسر ai_bab@ثم ai_arsh_b@فترك m:mak@أن",
"s11":"ai_tariq ai_bab2@سنة ai_tariq2@ولم ai_marsad_b@وتفرّق ai_tall@ومع",
"s12":"ai_sunduq2 m:ist@ووصل ai_istanbul@فاستقبله ai_ghurfa@ودرّس ai_sunduq_b@ومن m:ox@أكسفورد،",
"s13":"ai_wathiqa p40372@فذهب ai_hafr@القوس ai_aamaq_b@نزل ai_tall2@ضاع ai_hafr2@وبقي",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
