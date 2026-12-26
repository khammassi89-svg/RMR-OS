"""compact plan -> plan.txt. each shot: name[@cue]; m:... map; t:... scheme"""
M={'ras':'[("qahira", None, 1.5), ("tinbuktu", "qahira", 1.5)]','milh':'[("taghaza", None, 1.9), ("tinbuktu", "taghaza", 2.0)]','jaysh':'[("marrakush", None, 1.7), ("tinbuktu", "marrakush", 1.8)]',
'nafy':'[("tinbuktu", None, 1.7), ("marrakush", "tinbuktu", 1.8)]','awda':'[("marrakush", None, 1.7), ("tinbuktu", "marrakush", 1.9)]','bamako':'[("tinbuktu", None, 2.0), ("bamako", "tinbuktu", 2.0)]'}
P={
"s01":"p283737 ph_qarib3@خرج t:daw@وفجأةً ai_sanadiq@ظنّ ph_makhtut@كان ai_rufuf@فلماذا ai_madina@الجواب ph_raml@بدأت",
"TITLE":"p209626",
"s02":"dive ai_akwakh@ويرحلون ai_makhzan@يخزنون ph_kukh@وتركوا p110727@كانوا ph_khatt@هكذا p25780@ما",
"s03":"ai_makhzan2 p26994@يأتي m:milh@من#1 p128114@فإذا ai_milh@حجارة ph_dhahab@ومن ph_qafila@وجاء ai_akwakh_b@كانت ai_zuqaq@ثم",
"s04":"m:ras ph_tibr@وكان ai_mizan@ويقول ph_tibr_b@وبقي ph_raml2@وأنفق ph_qufl@فاستدان ph_rakib@ولحقه ph_raml4@فمات ai_midhana@وبقيت",
"s05":"ph_kutub ph_kutub4@كتب ai_rufuf_b@وأن t:mujallad@وبقيت ai_maktab@وفي ai_mizan_b@مثقالٌ ph_nasikh@رجلٌ",
"s06":"ai_jami p108222@يدرّس ai_jami_b@ويصبر p3065@أظنّ ai_tariq@وكان#1 ph_kutub2@فيعطيه p258056@فضاعت ai_rufuf2@وجاءه ai_maktab_b@كان",
"s07":"m:jaysh p303369@وسقطت t:wadai@غدًا t:bab@ثم ai_bab@وقُبض ai_rufuf2_b@من p20288@وقُتل p87223@فقام",
"s08":"ai_qayd m:nafy@أكثر ph_jamal@وكان ph_raml3@وقع ph_kutub3@وسألوه ph_khizana@أنا ph_kutub_b@هذه ai_madina_b@فكم",
"s09":"ph_silsila ai_sitar2@فوجده ai_sitar2_b@وقال ai_sitar@فنزل ph_kutub2_b@فسأله ph_qasaba@قال ph_qasr@فردّ ai_sitar_b@سكت",
"s10":"ph_sur ai_qalam@فجلس p126545@وكان ph_atlas@ومات ph_jabal@فخرج p7612@وقرأ p174523@وهي ph_raml4_b@قال",
"s10q":"p130989/11 p56261/11 p285736/11",
"s11":"ph_jamal_b ph_sur_b@خاف m:awda@ودخل ai_tariq_b@وجلس ph_khizana_b@وتعلّم ai_hufra@أو ai_qalam_b@والابن",
"s12":"p154639 ph_misbah@وكان ai_sanadiq_b@فاشترى ph_masjid@وبين ai_sunduq@كان ai_araba@وفي#1 m:bamako@ثم ai_sunduq_b@وفي#2",
"s13":"p69306 ph_qarib@البرّ t:tawzi@ووزّعوا p38378@وفي#1 ph_qarib2@النظر ph_masjid_b@وحين ai_ramad@أشعلوا ai_ramad2@ومئتان ph_qarib_b@وكان ph_makhtut2@واسم",
"s14":"ph_nahr ai_sunduq2@رجعت ph_qafila_b@كما ph_kukh_b@تسعة ph_dhahab2@أخذ p208922@ولا ai_midhana_b@لكن ai_makhzan_b@تحفظ",
}
o=['PLAN = {']
for k,v in P.items():
    L=[]
    for x in v.split():
        n,_,c=x.partition('@');n,_,w=n.partition('/');w=w or '5';c=f', "@{c}"' if c else ''
        L.append(f'("dive", {w}{c})' if n=='dive' else f'("m", {M[n[2:]]}, {w}{c})' if n[:2]=='m:' else f'("tac", "{n[2:]}", {w}{c})' if n[:2]=='t:' else f'("v", "{n}", {w}{c})')
    o.append(f' "{k}": [{", ".join(L)}],')
open('plan.txt','w').write('\n'.join(o)+'\n}\n')
