M={'kath':'[("kath", None, 1.8)]','rayy':'[("kath", None, 1.7), ("rayy", "kath", 1.7)]','two':'[("baghdad", None, 1.35), ("kath", "baghdad", 1.35)]','jurjan':'[("jurjan", None, 1.9)]','ghazna':'[("kath", None, 1.7), ("ghazna", "kath", 1.7)]','sinjar':'[("sinjar", None, 1.9)]','nandana':'[("nandana", None, 1.9)]'}
P={
"s01":"ai_qimma p226572@ينتظر ai_usturlab@آلةٌ p138917@نظر ai_qimma2@وقاس p203406@زاويةٌ ph_skardu@ومن ai_kura@حسب p134738@اسمه",
"TITLE":"p181014",
"s02":"ph_khiva dive@سنة m:kath@كاث ai_kath@ومن ai_kutub@معناها ai_kutub2@تعلّم ai_usturlab_b@وفي ai_kura2@وحسب",
"s03":"ai_kath_b m:rayy@ففرّ ai_zuqaq@فقيرًا ph_qimam@وهناك ai_suds@آلةً ai_suds2@ليكون ai_layl@لكنّ ai_suds_b@ثقل ai_usturlab2@تعلّم ai_kura_b@مهما",
"s04":"ai_layl_b ai_kusuf2_b@القمر ai_kusuf@ويرصده t:kusuf@الكسوف p285511@ومن m:two@تبعد",
"s05":"m:jurjan ai_jurjan@كتب ai_kutub_b@كتاب ai_khizana@تقاويم ai_qasr@وعرض ai_qasr2@فأبى ph_khiva_b@وروى ai_zuqaq_b@مرّ ai_kusuf2@فهمّ ai_fajr@وأنشد",
"s06":"m:ghazna ai_qasr_b@ويحكي ai_diwan@وهمّ ai_usturlab2_b@إمام ai_ghazna@وحمله ph_afghan@وجد ai_kabul@حين ai_kabul2@صنع",
"s07":"ai_ghazna2 p47615@حكى p146629@شمسًا ai_diwan2@فغضب ai_ghazna_b@فقال p134822@بل#1 ai_kura2_b@ثم p200449@ونجا",
"s08":"p302807 ai_nakhl@وتعلّم ai_fina@وكتب ai_nakhl2@ثم ai_fina2@وقال ai_nakhl_b@وإنما p395065@نقل ai_fina_b@ترك",
"s09":"p206370 m:sinjar@أرسل ai_habl@فمشوا ai_habl2@حتى p140469@وجدوها ai_kabul_b@أراد ai_habl_b@أرضًا p236234@لكنه",
"s10":"m:nandana ai_nandana@قرب t:irtifa@قاس ai_nandana2@ذراعًا ai_qimma_b@فقستُ t:muthallath@ووجد",
"s11":"p303014 p199958@على ai_fajr2@والمعروف ai_layl2@لكنّ ai_habl2_b@قارن ai_fajr_b@وقال p139312@قال",
"s11q":"p119242/12 p199956/11",
"s12":"p225544 ai_biir@الذين ai_biir2@يُخرجون ph_fossil@كُسرت p122640@فكتب p259359@فهم p155558@يصير#1 ai_mizan@ووزن ai_mizan2@إناءٍ ai_mizan_b@ثقل",
"s13":"ai_khizana_b ai_fidda@وبلغ p219323@بحمل ai_fidda2@فردّ ai_fajr2_b@وقيل ai_ghurfa@إلا",
"s14":"ai_ghurfa2 ai_nandana_b@فسأله ai_kutub2_b@قال ai_ghurfa_b@فأجابه ai_layl2_b@ألا ai_ghurfa2_b@فأعادها ai_zuqaq2@وخرج ai_ghazna2_b@توفّي ph_afghan_b@قاس ai_qimma2_b@وبقي",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
