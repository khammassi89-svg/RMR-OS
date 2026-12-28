M={'harran':'[("harran", None, 2.6)]','raqqa':'[("raqqa", "harran", 2.8)]','ant':'[("raqqa", None, 2.4), ("antakya", "raqqa", 2.5)]','bag':'[("raqqa", None, 2.2), ("baghdad", "raqqa", 2.3)]','jiss':'[("jiss", "baghdad", 2.6)]','nur':'[("raqqa", None, 1.4), ("nurnberg", "raqqa", 1.5)]'}
P={
"s01":"ai_raqqa p12767@الشمس ai_satih@منظارٌ ai_rubu@قوسٌ ai_zill@الأرض، p112178@وأراد ai_jadwal@وحين",
"TITLE":"p215733",
"s02":"dive m:harran@جاءت ai_harran@وهي ai_warsha@ويذكر ai_warsha2@ويرى ai_usturlab@فربّما",
"s03":"m:raqqa p73742@سماءٌ ai_furat2@ونهرٌ ai_satih2@سنة ai_baghdad@تغيّر ai_lamp@وهو p313000@أين",
"s04":"ai_kitab p151183@قال p12792@والمواقيت، p200853@وزيادة p181120@وقال p123181@وسعة",
"s05":"ai_rizma p26790@تدعو ai_kitab2@فالسماء p116039@ومن",
"s05q":"p175489/16 p53359/13",
"s06":"ai_zill2 t:zill@يقصر ai_halaq@قاس ai_rubu2@ثلاثٌ ai_usturlab2@وأوصى ai_rubu_b@القوس",
"s07":"ai_lamp2 t:sana@رصد ai_jadwal2@وقسم p83401@فخرجت",
"s08":"ai_rizma2 ai_halaq2@سار ai_jadwal_b@وجد ai_lamp_b@واعتذر ai_kitab_b@أنه",
"s09":"p370344 t:halqa@يصغر p370268@وهو p370582@ورصد m:ant@للشمس",
"s10":"ai_jadwal2_b ai_satih_b@لحركات ai_usturlab_b@ومواضع ai_lamp2_b@واستعمل ai_halaq_b@فصار ai_rizma_b@وهي",
"s11":"ai_warsha_b m:bag@وسافر ai_baghdad2@جائزة، ai_safar@يشكون m:jiss@مات، ai_qasr@سنة ai_raqqa_b@أمضى ai_qasr2@وكانت",
"s12":"m:nur ai_matbaa@ثم ai_awraq@ألفٍ ai_kuper@وقرأه ai_kitab2_b@وقال ai_halaq2_b@بلغ p6464@وعلى",
"s13":"p120168 ai_zill2_b@رجلٌ ai_furat_b@ولم ai_raqqa2@ولم#1",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
