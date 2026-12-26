M={'tanja':'[("tanja", None, 2.0)]','khuruj':'[("tanja", None, 1.9), ("tunis", "tanja", 1.9)]','iskandar':'[("tunis", None, 1.8), ("iskandariyya", "tunis", 1.8)]','talata':'[("dihli", None, 1.6), ("multan", "dihli", 1.6), ("khanbaliq", "multan", 1.4)]','hajj':'[("dimashq", None, 1.8), ("makka", "dimashq", 1.8)]','bahr':'[("makka", None, 1.6), ("adan", "makka", 1.6), ("kilwa", "adan", 1.6)]','sin':'[("dihli", None, 1.5), ("qaliqut", "dihli", 1.5)]','mahal':'[("qaliqut", None, 1.8), ("mahal", "qaliqut", 1.8)]','sin2':'[("sarandib", None, 1.6), ("qanjanfu", "sarandib", 1.5)]','sijil':'[("qanjanfu", None, 1.2), ("sijilmasa", "qanjanfu", 1.2)]','dimashq':'[("makka", None, 1.7), ("dimashq", "makka", 1.7)]','awda':'[("dimashq", None, 1.6), ("tanja", "dimashq", 1.7)]','andalus':'[("tanja", None, 2.0), ("gharnata", "tanja", 2.0)]','mali':'[("sijilmasa", None, 1.8), ("mali", "sijilmasa", 1.8)]','kull':'[("tanja", None, 1.0), ("makka", "tanja", 1.0), ("dihli", "makka", 1.0), ("khanbaliq", "dihli", 1.0)]'}
P={
"s01":"ai_qanat ai_kaghad@ومرّ ai_kaghad2@منقوشةً ai_qanat2@رسموها ai_tanja@كان p190960@هذه",
"TITLE":"p87715",
"s02":"dive m:tanja@وُلد ai_tanja2@وفي ai_asa@لا p144086@وترك",
"s03":"m:khuruj ai_bab2@سلّم p120440@فلم ai_asa_b@وانتبه p3384982@وحين",
"s04":"m:iskandar ai_zawiya@شيخٍ ai_zawiya2@قال m:talata@إخوانًا ai_zawiya_b@لم p74769@لكنه",
"s05":"m:hajj p218677@وكان ai_khan@العراق m:bahr@وركب p70860@ثم#1 ai_fira@هناك ai_ibriq@وكان#1",
"s06":"p258656 ai_qasr@ووقف ai_majlis@محمد ai_mal@إسداء ai_mal2@ونال ai_qasr2@ثم#1 ai_thawb@ووهب ai_thawb2@وأعطى",
"s07":"p76607 ai_majlis_b@وقال p205404@رسولًا ai_hadaya@وخرج ai_hadaya2@وثيابٌ m:sin@ولم",
"s08":"p158230 t:ayyam@فتاه ai_jarra@ونام ai_jarra2@وفوقها ai_bir@وفي ai_bir2@فانقطع ai_thawb_b@وإذا ai_qutn_b@أنا ai_bir_b@ثم#2 p42092@حتى",
"s09":"ai_junk p154197@وتأخّر p236261@وفي#1 ai_hutam@فكسر ai_junk2_b@أما ai_bisat@وبقي ai_bisat2@عشرة p335966@قال#1",
"s09q":"p207393/11 p186389/11",
"s10":"m:mahal ai_jazira@فأقام m:sin2@وزار ai_qanat_b@وهناك ai_sahra@وبعد m:sijil@فإذا ai_sahra2@وكتب",
"s11":"m:dimashq ai_khan_b@فسأل ai_bab2_b@فأخبره ai_sahra_b@ثم ai_khan2_b@فكان m:awda@ومضى ai_bab_b@قريبًا ai_tanja2_b@عرف",
"s12":"ai_bab m:andalus@عبر m:mali@قطع ai_sahra2_b@وأكثر p3384981@فقال ai_thalj@فعاد p103393@وقال",
"s13":"ai_maktab ai_maktab2@فأملى p256168@وكانت ai_maktab2_b@وانتهى ai_kaghad2_b@ولم ai_majlis2_b@وروى ai_maktab_b@إياك",
"s14":"t:dawra p258653@أما p135540@وهو m:kull@خرج ai_tanja_b@وعاد",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
