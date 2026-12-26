M={'amid':'[("amid", None, 1.9)]','bilad':'[("mawsil", None, 1.7), ("amid", "mawsil", 1.9)]'}
P={
"s01":"ai_amid ai_iwan@على ai_ibriq@إبريقٍ p377406@يصفّر ai_qatra@يسيل ai_ibriq2@ولا p205704@ماءٌ ai_warsha@صنعه",
"TITLE":"p118151",
"s02":"dive m:bilad@لا ai_maktab@وكلّ ai_jisr@قال ai_iwan2@الأب،",
"s03":"ai_khizana ai_kitab@ووجد ai_turus@فكتب ai_warsha2@فكان",
"s04":"ai_layl t:tarj@أخذ ai_tarjahar@وكلّما ai_tarjahar2@فتحرّك",
"s05":"p126215 p350962@يصفّر ai_kurat@وتسقط ai_sanj@حتى p361057@الفيل، ai_kurat2@ويعدّ p224253@وكان",
"s06":"ai_tarjahar_b p216570@وهو p98860@قال",
"s06q":"p219415/15 p30155/12 p179950/15",
"s07":"ai_sakit p29312@نظر ai_turus_b@لقد ai_maktab2@وطلب ai_sakit2@ولولا",
"s08":"ai_maktab_b t:anwaa@وجمع ai_kitab2@ورسم ai_warsha_b@كأنه",
"s09":"ai_mina2 ai_ibriq_b@كان p308073@أن ai_ibriq2_b@فقسم ai_qatra2@إذا p217710@ثم",
"s10":"ai_saqiya ai_jirar@الحقول p105584@وفي t:madakh@دولابٌ ai_midakhkha@هذا ai_dulab@فلا",
"s11":"ai_jirar2 ai_sunduq@صنع ai_sunduq2@ترتيب ai_bab@وصنع ai_tast@وصنع#1 ai_tast2@درهمًا",
"s12":"ai_khizana2 p197314@وفي ai_khizana_b@ودرس ai_dulab2@ووجد ai_midakhkha_b@حركةٌ ai_turus2_b@وصنع",
"s13":"ai_sakit_b p189189@لكنه ai_mina@خاف ai_maktab2_b@قال#1 p19308@سكتت ai_kitab2_b@من#1 ai_tarjahar2_b@يستطيع",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
