M={'tol':'[("qurtuba", None, 1.8), ("tulaytula", "qurtuba", 1.8)]','eu':'[("tulaytula", None, 1.15), ("salirnu", "tulaytula", 1.15), ("munbilyih", "tulaytula", 1.15)]'}
P={
"s01":"ai_sarir ai_jabira@فشدّ ai_sarir2@وأمره p182340@بعد ai_jabira2@حلّ p197188@لكنّ ai_waraq@كتب ai_maktab@واسمه",
"TITLE":"p156621",
"s02":"dive ai_zahra@نُسب ai_bahw@وثلاثمئة p106449@وحدائق ai_maktab2@وبين ph_qaws@ولا ph_mihrab@قال ai_waraq2@أما",
"s03":"ai_mujallad p165771@مقالة ai_attar@والأغذية ai_mujallad2@يُغني ph_riwaq@ابن ai_safha@وشهد t:kutub@ثم",
"s04":"ai_adawat2 ai_safha2@بقيت ai_maktab_b@أفسدها p118878@ونقل ph_qaws_b@والسبب ai_adawat_b@المشرط p329349@لذلك ai_waraq_b@يخلُ",
"s05":"ph_riwaq_b ai_hasa@حصاةٌ ai_sarir_b@إلى ai_hasa2@وقدّر ai_adawat2_b@فتقدّم p86402@فمات ai_maktab2_b@كان",
"s06":"ph_mihrab_b t:qisman@قال ai_waraq2_b@ثم ai_jabira_b@ولمرضاكم ai_dananir@وحذّرهم ai_dananir2@لا p246462@وليكن",
"s07":"ai_haddad2 ai_safha2_b@رسم ai_safha_b@مصوّرةً t:alat@المكاوي p191430@فمن ai_haddad@استطاع p143326@ويقول",
"s08":"ai_jabira2_b ai_khayt@كيف p127505@يُؤخذ t:khayt@يقبله ai_khayt2@وبقي",
"s09":"ai_sitr ai_sitr2@وجد ai_sarir2_b@يخرج ai_attar2@هذا ai_khayt2_b@أسرع p32775@وعاشت ai_attar_b@ومنها p57647@نفسٌ",
"s09q":"p83375/21.5 p17894/18 p144305/10 p224821/9",
"s10":"ai_sitr_b ai_bahw2@قال ai_attar2_b@فإن ai_sitr2_b@وكانت ai_bahw_b@فطبيبٌ p113748@هكذا",
"s11":"p88051 ai_zahra_b@قرطبة ai_kharab@نحو p2149@وفي ai_kharab2@لم ai_mujallad2_b@وبقي",
"s12":"m:tol ai_tarjama@نقل ai_tarjama2@وصار m:eu@درسها ai_tarjama_b@ونقل ai_matbaa@ثم",
"s13":"ai_zahra2 ai_kharab_b@عاشت ai_mujallad_b@وصفحاتٌ p46225@بها ai_haddad_b@الآلات ai_jisr@الوصية p197800@خذوا p306871@واستعملوا",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
