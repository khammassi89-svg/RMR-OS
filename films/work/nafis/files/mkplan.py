M={'dim':'[("dimashq", None, 2.0)]','rihla':'[("dimashq", None, 1.9), ("qahira", "dimashq", 2.1)]','berlin':'[("berlin", None, 1.7)]','far':'[("qahira", None, 1.35), ("berlin", "qahira", 1.35)]','fri':'[("freiburg", None, 1.7)]'}
P={
"s01":"p233623 m:berlin@ألمانيا ai_makhtut@فوقعت p24516@القلب p44777@الدم ai_raff@كان ai_zuqaq@لكنّ ai_rufuf@اسمه",
"TITLE":"p214938",
"s02":"ai_dimashq dive@قرب m:dim@دمشق ph_umawi@وتعلّم ai_attar@شيخ ai_rufuf2@ولم m:rihla@رحل ph_tulun@وجلس",
"s03":"ai_aqlam ai_maktab2@الحائط ai_maktab@يكتب#0 p22589@وصفوه ai_qalam@تعب ai_aqlam2@وتناول",
"s04":"ai_zuqaq2 ai_hammam@حمّامًا ai_hammam2@وبينما ai_thiyab@الثياب ai_waraq@دواةً ai_waraq2@وأخذ p2344@عاد ph_tulun_b@كانت",
"s05":"ai_majlis p215149@كان ai_majlis2@فصلّيا ai_rufuf_b@ينتقلان p137002@كان#1 p203922@وابن ai_fajr@وبقيا ai_fajr2@فقال ai_rufuf2_b@وأما",
"s06":"ai_attar2 ai_taam@غذاءً p167320@وما ai_attar_b@وضاق ai_taam2@إذا ai_asirra_b@وشكا p203878@وأنا ai_aqlam_b@لم#1",
"s07":"ai_attar2_b ai_raff2@جالينوس t:jalinus@قال p384776@لم ai_majlis_b@لكنّ ai_waraq_b@وقال ph_umawi_b@ومضت",
"s08":"ai_fajr_b ai_aqlam2_b@كتب p186706@الشريعة ai_qalam2@وأنه ai_fajr2_b@لكنه p40727@وافق t:bitnan@بلغ p132432@والتشريح",
"s09":"p358693 t:dawra@قال p6998@هذه p91069@القلب ai_qalam_b@عروقٍ p140648@ونعرف",
"s10":"ai_majlis2_b p14207@لكنه p366849@لكلّ p330898@والدم p364783@قال",
"s10q":"p81518/12 p126442/11",
"s11":"ai_maktab_b t:shamil@فهرسه ai_qalam2_b@ورُوي p41300@تبقى ai_waraq2_b@ومن ai_iwan@وكان#1",
"s12":"ai_kas ai_iwan2@وقد ai_kas2@بشيءٍ ai_kas_b@فأبى ai_zuqaq_b@ومات ai_iwan_b@فترك ai_bimar@وقفًا ai_asirra@المرضى ai_bimar2@البيمارستان",
"s13":"ai_raff_b t:zaman@السادس ai_makhtut2@هل ai_raff2_b@ما m:far@أما",
"s14":"ai_makhtut_b m:fri@فرايبورغ ai_makhtut2_b@وتحقّق ai_asirra2@فعرف ai_maktab2_b@الحائط p129525@طريق ai_zuqaq2_b@ردّ ai_bimar_b@لأنه",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
