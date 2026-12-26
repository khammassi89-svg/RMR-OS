M={'kath':'[("kath", None, 1.8)]','rayy':'[("kath", None, 1.7), ("rayy", "kath", 1.7)]','two':'[("baghdad", None, 1.35), ("kath", "baghdad", 1.35)]','jurjan':'[("rayy", None, 1.9), ("jurjan", "rayy", 1.9)]','ghazna':'[("kath", None, 1.7), ("ghazna", "kath", 1.7)]','sinjar':'[("baghdad", None, 1.8), ("sinjar", "baghdad", 1.8)]','nandana':'[("ghazna", None, 1.9), ("nandana", "ghazna", 1.9)]'}
P={
"s01":"ai_qimma p226572@ينتظر ai_usturlab@آلةٌ p138917@نظر ai_qimma2@وقاس p203406@زاويةٌ ph_skardu@ارتفاع ai_kura@محيط p134738@اسمه",
"TITLE":"p181014",
"s02":"ph_khiva dive@سنة ai_kath@ضاحيةٍ m:kath@عاصمة ai_kath2@ومن ai_kutub@معناها ai_kutub2@تعلّم ai_usturlab_b@رصد ai_kura2@وحسب",
"s03":"ai_kath_b m:rayy@وصل ai_zuqaq@بلا ph_qimam@وهناك ai_suds@آلةً ai_suds2@ليكون ai_layl@لكنّ ai_suds_b@ثقل ai_usturlab2@تعلّم ai_kura_b@مهما",
"s04":"ai_layl_b p338880@القمر ai_kath2_b@كاث ai_kusuf@بغداد t:kusuf@الكسوف p285511@ومن m:two@تبعد",
"s05":"m:jurjan ai_jurjan@لأميرها ai_kutub_b@كتاب ai_khizana@تقاويم ai_qasr@وعرض ai_qasr2@فأبى ph_khiva_b@خوارزم ai_zuqaq_b@مرّ ai_kusuf2@فهمّ ai_fajr@وأنشد",
"s06":"m:ghazna ai_qasr_b@ويحكي ai_diwan@وهمّ ai_usturlab2_b@إمام ai_ghazna@وحمله p200449@وجد ph_afghan@ومع ai_kabul@حين ai_kabul2@صنع",
"s07":"ai_ghazna2 p47615@حكى p146629@شمسًا p199958@حتى ai_diwan2@فغضب ai_ghazna_b@فقال p134822@شاهده ai_kura2_b@ثم ai_jurjan2@ونجا",
"s08":"p302807 ai_nakhl@وتعلّم ai_fina@وكتب ai_nakhl2@ثم ai_fina2@وقال p395065@نقل ai_nakhl_b@ترك",
"s09":"p206370 m:sinjar@أرسل ai_habl@فمشوا ai_habl2@حتى p140469@وجدوها ai_kabul_b@أراد ai_habl_b@أرضًا p236234@لكنه",
"s10":"m:nandana ai_nandana@قرب t:irtifa@قاس ai_nandana2@ثم ai_qimma_b@فقستُ t:muthallath@ووجد",
"s11":"p303014 ai_fajr2@والمعروف ai_layl2@لكنّ ai_habl2_b@قارن ai_fajr_b@وقال p139312@قال",
"s11q":"p119242/12 p199956/11",
"s12":"p225544 ai_biir@يحفرون ai_biir2@حجارةً ph_fossil@أصداف p122640@فكتب p259359@فهم p155558@والبرّ p201392@زمنٍ ai_mizan@ووزن ai_mizan2@إناءٍ ai_mizan_b@ليعرف",
"s13":"ai_khizana_b ai_layl2_b@القانون ai_fidda@أجازه p219323@بحمل ai_fidda2@فردّ ai_fajr2_b@وقيل ai_ghurfa@إلا",
"s14":"ai_ghurfa2 ai_nandana_b@فسأله ai_kutub2_b@قال ai_ghurfa_b@فأجابه ai_ghurfa2_b@فأعادها ai_zuqaq2@وخرج ai_ghazna2_b@توفّي ph_afghan_b@قاس ai_qimma2_b@وبقي",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
